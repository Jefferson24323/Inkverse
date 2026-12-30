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

    @Test
    fun `adapter qualifies IDs by source and normalizes metadata`() {
        val result = HomeCatalogAdapter.adapt(
            listOf(
                HomeCatalogSourceEntry(
                    sourceKey = " provider-a ",
                    contentId = " 42 ",
                    title = " Solo Leveling ",
                    subtitle = "  Action  ",
                    format = HomeCatalogFormat.MANHWA,
                    genreIds = setOf(" ACTION ", "fantasy"),
                ),
            ),
        )

        assertEquals("provider-a:42", result.single().id)
        assertEquals("Solo Leveling", result.single().title)
        assertEquals("Action", result.single().subtitle)
        assertEquals(setOf("action", "fantasy"), result.single().genreIds)
    }

    @Test
    fun `merge removes duplicate IDs and preserves first occurrence`() {
        val first = HomeCatalogItem("source:1", "First", format = HomeCatalogFormat.MANGA)
        val duplicate = HomeCatalogItem("SOURCE:1", "Duplicate", format = HomeCatalogFormat.MANGA)
        val second = HomeCatalogItem("source:2", "Second", format = HomeCatalogFormat.COMIC)

        val result = HomeCatalogAdapter.merge(listOf(first), listOf(duplicate, second))

        assertEquals(listOf("First", "Second"), result.map { it.title })
    }

    @Test
    fun `adapter rejects all as a content format`() {
        org.junit.jupiter.api.Assertions.assertThrows(IllegalArgumentException::class.java) {
            HomeCatalogSourceEntry("provider", "1", "Title", format = HomeCatalogFormat.ALL)
        }
    }
}
