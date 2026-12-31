package app.inkverse.feature.home.discovery

/**
 * Composes persisted preference learning with the deterministic recommendation policy.
 *
 * Callers must pass catalogue entries returned by real, enabled providers. The engine
 * does not fetch sources, resolve IDs, or manufacture catalogue metadata.
 */
public class HomePersonalizedRecommendationEngine(
    private val profileProvider: HomeRecommendationProfileProvider,
) {
    /**
     * Produces a ranked list using the latest stored interactions and optional explicit
     * preferences. Source-qualified item IDs are preserved end-to-end.
     */
    public fun recommend(
        catalogue: Iterable<HomeCatalogItem>,
        nowEpochMs: Long,
        explicitGenreWeights: Map<String, Float> = emptyMap(),
        excludedItemIds: Set<String> = emptySet(),
        limit: Int = HomeRecommendationPolicy.DEFAULT_LIMIT,
    ): List<HomeRecommendation> {
        require(limit >= 0) { "limit must be non-negative" }

        val profile = profileProvider.getProfile(
            nowEpochMs = nowEpochMs,
            explicitGenreWeights = explicitGenreWeights,
            excludedItemIds = excludedItemIds,
        )

        return HomeRecommendationPolicy.rank(
            catalogue = catalogue,
            profile = profile,
            limit = limit,
        )
    }
}
