package app.inkverse.feature.home.domain

import app.inkverse.feature.home.HomeContentItem
import app.inkverse.feature.home.HomeContentSection
import app.inkverse.feature.home.HomeDestination
import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Test

class HomePresentationTest {
    private fun item(id: String, title: String = "Title") = HomeContentItem(
        id = id,
        title = title,
        destination = HomeDestination.DISCOVER,
    )

    @Test
    fun `prepare removes duplicate sections and cards preserving order`() {
        val result = HomePresentationPolicy.prepare(
            listOf(
                HomeContentSection("continue", " Continue ", listOf(item("a"), item("a"), item("b"))),
                HomeContentSection("CONTINUE", "Duplicate", listOf(item("c"))),
                HomeContentSection("discover", " Discover ", listOf(item("c"))),
            ),
        )

        assertEquals(listOf("continue", "discover"), result.sections.map { it.id })
        assertEquals(listOf("a", "b"), result.sections.first().items.map { it.id })
        assertEquals(3, result.visibleItemCount)
        assertEquals(HomeContentState.CONTENT, result.state)
    }

    @Test
    fun `prepare omits empty sections and exposes empty state`() {
        val result = HomePresentationPolicy.prepare(
            listOf(
                HomeContentSection("empty", "Empty", emptyList()),
                HomeContentSection("invalid", "   ", listOf(item("x"))),
            ),
        )

        assertEquals(emptyList<HomeContentSection>(), result.sections)
        assertEquals(0, result.visibleItemCount)
        assertEquals(HomeContentState.EMPTY, result.state)
    }

    @Test
    fun `prepare applies per section limit`() {
        val result = HomePresentationPolicy.prepare(
            listOf(HomeContentSection("popular", "Popular", (1..4).map { item("$it") })),
            itemsPerSection = 2,
        )

        assertEquals(listOf("1", "2"), result.sections.single().items.map { it.id })
    }
}
