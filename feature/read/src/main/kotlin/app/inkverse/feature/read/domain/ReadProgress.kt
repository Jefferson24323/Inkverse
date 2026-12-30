package app.inkverse.feature.read.domain

/** Stable reading preferences exposed by the INKVERSE reading feature. */
public enum class ReadLayout {
    PAGED,
    CONTINUOUS,
}

/** Reading direction is independent from the content source and viewer implementation. */
public enum class ReadDirection {
    LEFT_TO_RIGHT,
    RIGHT_TO_LEFT,
    VERTICAL,
}

/** Immutable progress captured by a reader session. Page indexes are zero-based. */
public data class ReadProgressSnapshot(
    val contentId: Long,
    val chapterId: Long,
    val currentPageIndex: Int,
    val totalPages: Int,
    val elapsedReadMillis: Long,
) {
    init {
        require(contentId >= 0L) { "contentId must be non-negative" }
        require(chapterId >= 0L) { "chapterId must be non-negative" }
        require(totalPages >= 0) { "totalPages must be non-negative" }
    }

    public val safePageIndex: Int
        get() = ReadProgressPolicy.normalizePageIndex(currentPageIndex, totalPages)

    public val progress: Float
        get() = ReadProgressPolicy.progress(safePageIndex, totalPages)

    public val safeElapsedReadMillis: Long
        get() = elapsedReadMillis.coerceAtLeast(0L)
}

/** Pure rules shared by reader UI, persistence adapters, and tests. */
public object ReadProgressPolicy {
    /** Returns a valid zero-based page index, or zero when the chapter has no pages. */
    public fun normalizePageIndex(pageIndex: Int, totalPages: Int): Int {
        if (totalPages <= 0) return 0
        return pageIndex.coerceIn(0, totalPages - 1)
    }

    /** Converts a zero-based page index to the one-based value stored by the legacy reader. */
    public fun toStoredPageNumber(pageIndex: Int, totalPages: Int): Int =
        if (totalPages <= 0) 0 else normalizePageIndex(pageIndex, totalPages) + 1

    /** Progress is based on the number of pages reached, in the inclusive range 0f..1f. */
    public fun progress(pageIndex: Int, totalPages: Int): Float {
        if (totalPages <= 0) return 0f
        val reachedPages = normalizePageIndex(pageIndex, totalPages) + 1
        return (reachedPages.toFloat() / totalPages).coerceIn(0f, 1f)
    }

    /** Avoids treating an empty chapter as completed. */
    public fun isChapterComplete(pageIndex: Int, totalPages: Int): Boolean =
        totalPages > 0 && progress(pageIndex, totalPages) >= COMPLETION_THRESHOLD

    public const val COMPLETION_THRESHOLD: Float = 0.9f
}
