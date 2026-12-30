package app.inkverse.feature.home.discovery

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test

class HomeRecommendationProfileProviderTest {
    private class FakeStore(
        private val values: List<HomePreferenceInteraction>,
    ) : HomePreferenceInteractionStore {
        override fun getAll(): List<HomePreferenceInteraction> = values
        override fun append(interaction: HomePreferenceInteraction): Unit = Unit
        override fun remove(itemId: String): Unit = Unit
        override fun clear(): Unit = Unit
    }

    @Test
    fun profileUsesPersistedInteractionsAndExplicitWeights() {
        val store = FakeStore(
            listOf(
                HomePreferenceInteraction(
                    itemId = "source-a:manga:42",
                    format = HomeCatalogFormat.MANGA,
                    genreIds = setOf("action", "fantasy"),
                    type = HomePreferenceInteractionType.READ_OR_WATCH_PROGRESS,
                    occurredAtEpochMs = 900,
                ),
            ),
        )

        val profile = HomeRecommendationProfileProvider(store).getProfile(
            nowEpochMs = 1_000,
            explicitGenreWeights = mapOf("romance" to 5f),
            excludedItemIds = setOf("source-b:anime:9"),
        )

        assertTrue(profile.genreWeights.getValue("action") > 0f)
        assertEquals(5f, profile.genreWeights.getValue("romance"))
        assertEquals(setOf("source-b:anime:9"), profile.excludedItemIds)
        assertEquals(setOf(HomeCatalogFormat.MANGA), profile.preferredFormats)
    }

    @Test
    fun emptyStoreProducesEmptyInferredProfile() {
        val profile = HomeRecommendationProfileProvider(FakeStore(emptyList())).getProfile(1_000)
        assertTrue(profile.genreWeights.isEmpty())
        assertTrue(profile.preferredFormats.isEmpty())
    }
}
