package app.inkverse.feature.home.navigation

import io.kotest.matchers.shouldBe
import org.junit.jupiter.api.Test

class InkverseNavigationTest {

    @Test
    fun `selecting a section changes the selected section`() {
        val initial = InkverseNavigationState()

        val result = reduceInkverseNavigation(
            initial,
            InkverseNavigationEvent.SelectSection(InkverseSection.READ),
        )

        result.selectedSection shouldBe InkverseSection.READ
        result.backStack shouldBe emptyList()
    }

    @Test
    fun `opening a destination selects its section and appends it to the stack`() {
        val destination = InkverseDestination(
            section = InkverseSection.WATCH,
            key = "anime-details",
            contentId = "anime-42",
        )

        val result = reduceInkverseNavigation(
            InkverseNavigationState(),
            InkverseNavigationEvent.Open(destination),
        )

        result.selectedSection shouldBe InkverseSection.WATCH
        result.currentDestination shouldBe destination
    }

    @Test
    fun `back returns to the previous destination`() {
        val first = InkverseDestination(InkverseSection.READ, "library")
        val second = InkverseDestination(InkverseSection.READ, "reader", "chapter-7")
        val state = InkverseNavigationState(
            selectedSection = InkverseSection.READ,
            backStack = listOf(first, second),
        )

        val result = reduceInkverseNavigation(state, InkverseNavigationEvent.Back)

        result.backStack shouldBe listOf(first)
        result.currentDestination shouldBe first
        result.selectedSection shouldBe InkverseSection.READ
    }

    @Test
    fun `back from a root destination returns to home`() {
        val state = InkverseNavigationState(
            selectedSection = InkverseSection.WATCH,
            backStack = listOf(InkverseDestination(InkverseSection.WATCH, "catalogue")),
        )

        val result = reduceInkverseNavigation(state, InkverseNavigationEvent.Back)

        result.backStack shouldBe emptyList()
        result.selectedSection shouldBe InkverseSection.HOME
    }
}
