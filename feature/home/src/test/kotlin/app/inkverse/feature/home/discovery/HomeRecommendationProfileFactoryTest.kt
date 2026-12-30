package app.inkverse.feature.home.discovery

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertThrows
import org.junit.jupiter.api.Test

class HomeRecommendationProfileFactoryTest {
    private val catalogue = listOf(
        HomeCatalogItem(
            "src:1",
            "Action one",
            format = HomeCatalogFormat.MANHWA,
            genreIds = setOf("Action", "Fantasy"),
        ),
        HomeCatalogItem("src:2", "Action two", format = HomeCatalogFormat.MANHWA, genreIds = setOf("action")),
        HomeCatalogItem("src:3", "Romance", format = HomeCatalogFormat.MANGA, genreIds = setOf("romance")),
        HomeCatalogItem("src:4", "Anime", format = HomeCatalogFormat.ANIME, genreIds = setOf("sci-fi")),
    )

    @Test
    fun `builds genre and format signals from resolved interactions`() {
        val profile = HomeRecommendationProfileFactory.fromInteractions(
            catalogue = catalogue,
            interactedItemIds = listOf(" SRC:1 ", "src:2", "src:1", "unknown:9"),
        )

        assertEquals(mapOf("action" to 1f, "fantasy" to 1f), profile.genreWeights)
        assertEquals(setOf(HomeCatalogFormat.MANHWA), profile.preferredFormats)
    }

    @Test
    fun `explicit genre weights override interaction defaults`() {
        val profile = HomeRecommendationProfileFactory.fromInteractions(
            catalogue = catalogue,
            interactedItemIds = listOf("src:1"),
            explicitlyPreferredGenres = mapOf(" ACTION " to 4f, "" to 3f, "invalid" to Float.NaN),
            excludedItemIds = setOf(" SRC:3 "),
        )

        assertEquals(4f, profile.genreWeights["action"])
        assertEquals(setOf("src:3"), profile.excludedItemIds)
    }

    @Test
    fun `limits inferred formats and rejects negative limit`() {
        val profile = HomeRecommendationProfileFactory.fromInteractions(
            catalogue,
            listOf("src:1", "src:3", "src:4"),
            maxPreferredFormats = 2,
        )
        assertEquals(2, profile.preferredFormats.size)
        assertThrows(IllegalArgumentException::class.java) {
            HomeRecommendationProfileFactory.fromInteractions(catalogue, emptyList(), maxPreferredFormats = -1)
        }
    }
}
