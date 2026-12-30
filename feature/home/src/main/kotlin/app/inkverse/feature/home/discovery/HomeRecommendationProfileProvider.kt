package app.inkverse.feature.home.discovery

/**
 * Builds the current recommendation profile from persisted, source-qualified interactions.
 *
 * The provider intentionally receives the clock value from its caller so the result is
 * deterministic in tests and does not introduce hidden time dependencies.
 */
public class HomeRecommendationProfileProvider(
    private val interactionStore: HomePreferenceInteractionStore,
) {
    public fun getProfile(
        nowEpochMs: Long,
        explicitGenreWeights: Map<String, Float> = emptyMap(),
        excludedItemIds: Set<String> = emptySet(),
    ): HomeRecommendationProfile = HomePreferenceLearning.learn(
        interactions = interactionStore.getAll(),
        nowEpochMs = nowEpochMs,
        explicitGenreWeights = explicitGenreWeights,
        excludedItemIds = excludedItemIds,
    )
}
