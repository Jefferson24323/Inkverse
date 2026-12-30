package app.inkverse.feature.read.domain

/** Last known position for a chapter, normalized for INKVERSE presentation. */
public data class ReadHistoryEntry(
    val contentId: Long,
    val chapterId: Long,
    val chapterTitle: String,
    /** One-based page number, matching the legacy reader's persisted lastPageRead + 1. */
    val pageNumber: Int,
    val lastReadAtMillis: Long?,
    val completed: Boolean,
) {
    init {
        require(contentId >= 0L) { "contentId must be non-negative" }
        require(chapterId >= 0L) { "chapterId must be non-negative" }
        require(pageNumber >= 1) { "pageNumber must be one-based" }
    }
}

/** Converts the legacy reader's zero-based stored page index to a safe one-based page number. */
public object ReadHistoryPolicy {
    public fun toVisiblePageNumber(storedPageIndex: Int): Int = storedPageIndex.coerceAtLeast(0) + 1

    /** Attach the latest known reader position without changing chapter-count progress. */
    public fun attachLatestPosition(
        libraryEntry: ReadLibraryEntry,
        history: ReadHistoryEntry?,
    ): ReadLibraryEntry {
        if (history == null || history.contentId != libraryEntry.contentId) return libraryEntry
        return libraryEntry.copy(
            lastReadAtMillis = history.lastReadAtMillis ?: libraryEntry.lastReadAtMillis,
            lastChapterId = history.chapterId,
            lastPageNumber = history.pageNumber,
        )
    }
}
