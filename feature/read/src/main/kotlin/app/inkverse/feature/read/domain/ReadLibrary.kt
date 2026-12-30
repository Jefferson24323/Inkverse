package app.inkverse.feature.read.domain

import app.inkverse.feature.read.ReadContentType

/** A presentation-independent snapshot of one item saved in the reading library. */
public data class ReadLibraryEntry(
    val contentId: Long,
    val title: String,
    val contentType: ReadContentType,
    val totalChapters: Int,
    val readChapters: Int,
    val unreadChapters: Int,
    val lastReadAtMillis: Long?,
    val lastChapterId: Long?,
    val lastPageNumber: Int,
) {
    init {
        require(contentId >= 0L) { "contentId must be non-negative" }
        require(title.isNotBlank()) { "title must not be blank" }
        // Read/unread counters may arrive out of range from persisted data;
        // safeReadChapters/safeUnreadChapters clamp them instead of failing.
        require(totalChapters >= 0)
        require(lastChapterId == null || lastChapterId >= 0L)
    }

    public val safeReadChapters: Int get() = readChapters.coerceIn(0, totalChapters)
    public val safeUnreadChapters: Int get() = unreadChapters.coerceIn(0, totalChapters)
    public val chapterProgress: Float
        get() = if (totalChapters == 0) 0f else (safeReadChapters.toFloat() / totalChapters).coerceIn(0f, 1f)

    /** Percentage rounded for compact UI labels; zero when chapter totals are unavailable. */
    public val progressPercent: Int get() = (chapterProgress * 100f).toInt()

    /** A saved page is evidence of an active reading session even before a chapter is marked read. */
    public val hasSavedPage: Boolean get() = lastPageNumber > 0

    public val canContinue: Boolean get() = lastChapterId != null && hasSavedPage

    public val status: ReadLibraryStatus
        get() = when {
            totalChapters <= 0 ->
                if (hasSavedPage) ReadLibraryStatus.IN_PROGRESS else ReadLibraryStatus.UNKNOWN
            safeReadChapters >= totalChapters -> ReadLibraryStatus.COMPLETED
            safeReadChapters > 0 || hasSavedPage -> ReadLibraryStatus.IN_PROGRESS
            else -> ReadLibraryStatus.NOT_STARTED
        }
}

/** Reading state derived only from persisted counters and a known saved page. */
public enum class ReadLibraryStatus { NOT_STARTED, IN_PROGRESS, COMPLETED, UNKNOWN }

public enum class ReadLibraryFilter { ALL, IN_PROGRESS, UNREAD, COMPLETED }
public enum class ReadLibrarySort { RECENTLY_READ, TITLE, MOST_UNREAD, MOST_PROGRESS }

/** Deterministic library filtering and ordering; data access remains in the repository layer. */
public object ReadLibraryPolicy {
    public fun filter(entries: List<ReadLibraryEntry>, filter: ReadLibraryFilter): List<ReadLibraryEntry> =
        entries.filter { entry ->
            when (filter) {
                ReadLibraryFilter.ALL -> true
                ReadLibraryFilter.IN_PROGRESS -> entry.status == ReadLibraryStatus.IN_PROGRESS
                ReadLibraryFilter.UNREAD ->
                    entry.status == ReadLibraryStatus.NOT_STARTED || entry.safeUnreadChapters > 0
                ReadLibraryFilter.COMPLETED -> entry.status == ReadLibraryStatus.COMPLETED
            }
        }

    public fun sort(entries: List<ReadLibraryEntry>, sort: ReadLibrarySort): List<ReadLibraryEntry> =
        when (sort) {
            ReadLibrarySort.RECENTLY_READ -> entries.sortedWith(
                compareByDescending<ReadLibraryEntry> { it.lastReadAtMillis ?: Long.MIN_VALUE }
                    .thenBy { it.title.lowercase() },
            )
            ReadLibrarySort.TITLE -> entries.sortedBy { it.title.lowercase() }
            ReadLibrarySort.MOST_UNREAD -> entries.sortedWith(
                compareByDescending<ReadLibraryEntry> { it.safeUnreadChapters }.thenBy { it.title.lowercase() },
            )
            ReadLibrarySort.MOST_PROGRESS -> entries.sortedWith(
                compareByDescending<ReadLibraryEntry> { it.chapterProgress }.thenBy { it.title.lowercase() },
            )
        }
}

/** Aggregate counters for the current library scope; unavailable chapter totals stay explicit. */
public data class ReadLibraryOverview(
    val workCount: Int,
    val inProgressCount: Int,
    val completedCount: Int,
    val readChapterCount: Int,
    val totalChapterCount: Int,
) {
    public val progressPercent: Int?
        get() = if (totalChapterCount <= 0) {
            null
        } else {
            ((readChapterCount.toFloat() / totalChapterCount.toFloat()) * 100f).toInt().coerceIn(0, 100)
        }
}

public object ReadLibraryOverviewPolicy {
    public fun summarize(entries: List<ReadLibraryEntry>): ReadLibraryOverview = ReadLibraryOverview(
        workCount = entries.size,
        inProgressCount = entries.count { it.status == ReadLibraryStatus.IN_PROGRESS },
        completedCount = entries.count { it.status == ReadLibraryStatus.COMPLETED },
        readChapterCount = entries.sumOf { it.safeReadChapters },
        totalChapterCount = entries.sumOf { it.totalChapters },
    )
}
