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
    fun `search ranks exact and title matches before subtitle matches`() {
        val items = listOf(
            HomeCatalogItem("subtitle", "Aventura", "Solo Leveling", HomeCatalogFormat.MANHWA),
            HomeCatalogItem("contains", "O Solo Leveling: Ragnarok", format = HomeCatalogFormat.MANHWA),
            HomeCatalogItem("exact", "Solo Leveling", format = HomeCatalogFormat.MANHWA),
            HomeCatalogItem("prefix", "Solo Leveling Origins", format = HomeCatalogFormat.MANHWA),
        )
        val result = HomeDiscoveryPolicy.search(items, HomeDiscoveryFilter(query = "solo leveling"))
        assertEquals(listOf("exact", "prefix", "contains", "subtitle"), result.map { it.id })
    }

    @Test
    fun `search with blank query preserves filtered catalogue order`() {
        val result = HomeDiscoveryPolicy.search(catalogue, HomeDiscoveryFilter(format = HomeCatalogFormat.MANGA))
        assertEquals(listOf("2"), result.map { it.id })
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
                    coverUrl = " https://cdn.example/cover.jpg ",
                ),
            ),
        )

        assertEquals("provider-a:42", result.single().id)
        assertEquals("Solo Leveling", result.single().title)
        assertEquals("Action", result.single().subtitle)
        assertEquals(setOf("action", "fantasy"), result.single().genreIds)
        assertEquals("https://cdn.example/cover.jpg", result.single().coverUrl)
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

    @Test
    fun `coordinator keeps successful providers when another provider fails`() = kotlinx.coroutines.runBlocking {
        val providers = listOf(
            object : HomeCatalogSearchProvider {
                override val sourceKey = "working"
                override suspend fun search(query: String) = listOf(
                    HomeCatalogSourceEntry(sourceKey, "1", "Solo Leveling", format = HomeCatalogFormat.MANHWA),
                )
            },
            object : HomeCatalogSearchProvider {
                override val sourceKey = "broken"
                override suspend fun search(query: String): List<HomeCatalogSourceEntry> {
                    error("provider unavailable")
                }
            },
        )

        val result = HomeCatalogSearchCoordinator().search(" Solo Leveling ", providers)

        assertEquals(listOf("working:1"), result.items.map { it.id })
        assertEquals(1, result.successfulSourceCount)
        assertEquals(1, result.failedSourceCount)
        assertEquals("provider unavailable", result.providerResults[1].errorMessage)
    }

    @Test
    fun `coordinator caps and trims query before provider request`() = kotlinx.coroutines.runBlocking {
        var receivedQuery = ""
        val provider = object : HomeCatalogSearchProvider {
            override val sourceKey = "capture"
            override suspend fun search(query: String): List<HomeCatalogSourceEntry> {
                receivedQuery = query
                return emptyList()
            }
        }

        HomeCatalogSearchCoordinator().search("  ${"x".repeat(150)}  ", listOf(provider))

        assertEquals(HomeDiscoveryPolicy.MAX_QUERY_LENGTH, receivedQuery.length)
    }
}
