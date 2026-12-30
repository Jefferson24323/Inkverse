package app.inkverse.feature.home.discovery

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Test

class HomeDiscoveryTest {
    private val catalogue = listOf(
        HomeCatalogItem("1", "Solo Leveling", "Ação e fantasia", HomeCatalogFormat.MANHWA, setOf("action", "fantasy")),
        HomeCatalogItem("2", "One Piece", "Aventura", HomeCatalogFormat.MANGA, setOf("adventure")),
        HomeCatalogItem("3", "Batman", "Graphic novel", HomeCatalogFormat.COMIC, setOf("action")),
        HomeCatalogItem("4", "Frieren", "Anime de fantasia", HomeCatalogFormat.ANIME, setOf("fantasy")),
    )

    @Test
    fun `format filter returns only matching content`() {
        val result = HomeDiscoveryPolicy.filter(
            catalogue,
            HomeDiscoveryFilter(format = HomeCatalogFormat.MANHWA),
        )

        assertEquals(listOf("1"), result.map { it.id })
    }

    @Test
    fun `query is trimmed and case insensitive`() {
        val result = HomeDiscoveryPolicy.filter(
            catalogue,
            HomeDiscoveryFilter(query = "  SOLO level  "),
        )

        assertEquals(listOf("1"), result.map { it.id })
    }

    @Test
    fun `all selected genres must match`() {
        val result = HomeDiscoveryPolicy.filter(
            catalogue,
            HomeDiscoveryFilter(genreIds = setOf(" ACTION ", "fantasy")),
        )

        assertEquals(listOf("1"), result.map { it.id })
    }

    @Test
    fun `empty query and all format preserve catalogue order`() {
        val result = HomeDiscoveryPolicy.filter(catalogue, HomeDiscoveryFilter())

        assertEquals(catalogue.map { it.id }, result.map { it.id })
    }

    @Test
    fun `query is capped at maximum length`() {
        val normalized = HomeDiscoveryPolicy.normalize(
            HomeDiscoveryFilter(query = "x".repeat(HomeDiscoveryPolicy.MAX_QUERY_LENGTH + 20)),
        )

        assertEquals(HomeDiscoveryPolicy.MAX_QUERY_LENGTH, normalized.query.length)
    }
}
