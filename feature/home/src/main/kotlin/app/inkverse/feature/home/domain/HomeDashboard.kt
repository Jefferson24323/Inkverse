package app.inkverse.feature.home.domain

/** Minimal, source-backed counters used by the INKVERSE home screen. */
public data class HomeDashboardSummary(
    val recentlyReadWorkCount: Int,
    val newChapterCount: Int,
) {
    init {
        require(recentlyReadWorkCount >= 0) { "recentlyReadWorkCount must be non-negative" }
        require(newChapterCount >= 0) { "newChapterCount must be non-negative" }
    }

    public val hasRecentReading: Boolean get() = recentlyReadWorkCount > 0
    public val hasNewChapters: Boolean get() = newChapterCount > 0
}

/** Counts unique works and unique chapter updates without creating catalogue data. */
public object HomeDashboardPolicy {
    public fun summarize(
        recentWorkIds: Iterable<Long>,
        newChapterIds: Iterable<Long>,
    ): HomeDashboardSummary = HomeDashboardSummary(
        recentlyReadWorkCount = recentWorkIds.asSequence().filter { it >= 0L }.distinct().count(),
        newChapterCount = newChapterIds.asSequence().filter { it >= 0L }.distinct().count(),
    )
}
