package app.inkverse.domain.progress

/** Reads the existing manga and anime progress sources into one resumable feed. */
public interface UnifiedProgressRepository {
    public suspend fun getContinueFeed(limit: Int = UnifiedProgressFeed.DEFAULT_LIMIT): List<UnifiedProgressEntry>
}
