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
        require(totalChapters >= 0 && readChapters >= 0 && unreadChapters >= 0)
        require(lastChapterId == null || lastChapterId >= 0L)
    }

    public val safeReadChapters: Int get() = readChapters.coerceIn(0, totalChapters)
    public val safeUnreadChapters: Int get() = unreadChapters.coerceIn(0, totalChapters)
    public val chapterProgress: Float
        get() = if (totalChapters == 0) 0f else (safeReadChapters.toFloat() / totalChapters).coerceIn(0f, 1f)
    public val canContinue: Boolean get() = lastChapterId != null && lastPageNumber > 0
}

public enum class ReadLibraryFilter { ALL, IN_PROGRESS, UNREAD, COMPLETED }
public enum class ReadLibrarySort { RECENTLY_READ, TITLE, MOST_UNREAD, MOST_PROGRESS }

/** Deterministic library filtering and ordering; data access remains in the repository layer. */
public object ReadLibraryPolicy {
    public fun filter(entries: List<ReadLibraryEntry>, filter: ReadLibraryFilter): List<ReadLibraryEntry> =
        entries.filter { entry ->
            when (filter) {
                ReadLibraryFilter.ALL -> true
                ReadLibraryFilter.IN_PROGRESS ->
                    entry.safeReadChapters > 0 && entry.safeReadChapters < entry.totalChapters
                ReadLibraryFilter.UNREAD -> entry.safeUnreadChapters > 0 || entry.safeReadChapters == 0
                ReadLibraryFilter.COMPLETED -> entry.totalChapters > 0 && entry.safeReadChapters >= entry.totalChapters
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
