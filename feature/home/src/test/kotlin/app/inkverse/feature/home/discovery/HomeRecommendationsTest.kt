package app.inkverse.feature.home.discovery

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertThrows
import org.junit.jupiter.api.Test

class HomeRecommendationsTest {
    private val catalogue = listOf(
        HomeCatalogItem(
            "a",
            "Action fantasy",
            format = HomeCatalogFormat.MANHWA,
            genreIds = setOf("action", "fantasy"),
        ),
        HomeCatalogItem("b", "Action comic", format = HomeCatalogFormat.COMIC, genreIds = setOf("action")),
        HomeCatalogItem("c", "Romance manga", format = HomeCatalogFormat.MANGA, genreIds = setOf("romance")),
        HomeCatalogItem("d", "Unrelated", format = HomeCatalogFormat.ANIME),
    )

    @Test
    fun `ranks using genre weights and format preference`() {
        val result = HomeRecommendationPolicy.rank(
            catalogue,
            HomeRecommendationProfile(
                genreWeights = mapOf("action" to 2f, "fantasy" to 1f),
                preferredFormats = setOf(HomeCatalogFormat.COMIC),
            ),
        )

        assertEquals(listOf("a", "b"), result.map { it.item.id })
        assertEquals(3f, result.first().score)
        assertEquals(setOf("action", "fantasy"), result.first().matchedGenres)
        assertEquals(true, result.last().formatMatched)
    }

    @Test
    fun `excludes consumed items and respects limit`() {
        val result = HomeRecommendationPolicy.rank(
            catalogue,
            HomeRecommendationProfile(
                genreWeights = mapOf("action" to 1f, "fantasy" to 1f),
                excludedItemIds = setOf("A"),
            ),
            limit = 1,
        )

        assertEquals(listOf("b"), result.map { it.item.id })
    }

    @Test
    fun `does not invent recommendations without matching signals`() {
        assertEquals(
            emptyList<HomeRecommendation>(),
            HomeRecommendationPolicy.rank(catalogue, HomeRecommendationProfile()),
        )
    }

    @Test
    fun `rejects all as preferred format`() {
        assertThrows(IllegalArgumentException::class.java) {
            HomeRecommendationProfile(preferredFormats = setOf(HomeCatalogFormat.ALL))
        }
    }

    @Test
    fun `rejects negative genre weights`() {
        assertThrows(IllegalArgumentException::class.java) {
            HomeRecommendationProfile(genreWeights = mapOf("action" to -1f))
        }
    }
}
