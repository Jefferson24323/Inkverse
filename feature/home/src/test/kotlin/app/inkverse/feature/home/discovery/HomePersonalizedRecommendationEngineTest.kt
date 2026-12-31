package app.inkverse.feature.home.discovery

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.Test

class HomePersonalizedRecommendationEngineTest {
    private class FakeStore(
        private val interactions: List<HomePreferenceInteraction>,
    ) : HomePreferenceInteractionStore {
        override fun getAll(): List<HomePreferenceInteraction> = interactions
        override fun append(interaction: HomePreferenceInteraction) = Unit
        override fun remove(itemId: String) = Unit
        override fun clear() = Unit
    }

    @Test
    fun combines_persisted_learning_with_real_source_qualified_catalogue() {
        val store = FakeStore(
            listOf(
                HomePreferenceInteraction(
                    itemId = "manga-source:42",
                    format = HomeCatalogFormat.MANGA,
                    genreIds = setOf("action", "fantasy"),
                    type = HomePreferenceInteractionType.READ_OR_WATCH_PROGRESS,
                    occurredAtEpochMs = 1_000,
                ),
            ),
        )
        val engine = HomePersonalizedRecommendationEngine(HomeRecommendationProfileProvider(store))
        val catalogue = HomeCatalogAdapter.adapt(
            listOf(
                HomeCatalogSourceEntry(
                    sourceKey = "manga-source",
                    contentId = "42",
                    title = "Already read",
                    format = HomeCatalogFormat.MANGA,
                    genreIds = setOf("action", "fantasy"),
                ),
                HomeCatalogSourceEntry(
                    sourceKey = "other-source",
                    contentId = "42",
                    title = "Action fantasy story",
                    format = HomeCatalogFormat.MANHWA,
                    genreIds = setOf("action", "fantasy"),
                ),
                HomeCatalogSourceEntry(
                    sourceKey = "other-source",
                    contentId = "43",
                    title = "Romance story",
                    format = HomeCatalogFormat.MANHWA,
                    genreIds = setOf("romance"),
                ),
            ),
        )

        val result = engine.recommend(
            catalogue = catalogue,
            nowEpochMs = 1_000,
            excludedItemIds = setOf("manga-source:42"),
        )

        assertEquals(listOf("other-source:42"), result.map { it.item.id })
        assertTrue(result.single().score > 0f)
    }

    @Test
    fun explicit_preferences_are_applied_and_limit_is_respected() {
        val engine = HomePersonalizedRecommendationEngine(
            HomeRecommendationProfileProvider(FakeStore(emptyList())),
        )
        val catalogue = listOf(
            HomeCatalogItem("a:1", "Anime action", format = HomeCatalogFormat.ANIME, genreIds = setOf("action")),
            HomeCatalogItem("m:2", "Manga action", format = HomeCatalogFormat.MANGA, genreIds = setOf("action")),
        )

        val result = engine.recommend(
            catalogue = catalogue,
            nowEpochMs = 10,
            explicitGenreWeights = mapOf("action" to 2f),
            limit = 1,
        )

        assertEquals(1, result.size)
        assertEquals("a:1", result.single().item.id)
    }

    @Test
    fun empty_catalogue_or_profile_returns_no_invented_results() {
        val engine = HomePersonalizedRecommendationEngine(
            HomeRecommendationProfileProvider(FakeStore(emptyList())),
        )

        assertEquals(emptyList(), engine.recommend(emptyList(), nowEpochMs = 0))
        assertEquals(
            emptyList(),
            engine.recommend(
                listOf(HomeCatalogItem("a:1", "No signal", format = HomeCatalogFormat.ANIME)),
                nowEpochMs = 0,
            ),
        )
    }
}
