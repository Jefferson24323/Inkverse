package eu.kanade.tachiyomi.ui.home

import app.inkverse.feature.home.navigation.InkverseDestination
import app.inkverse.feature.home.navigation.InkverseSection
import io.kotest.matchers.shouldBe
import org.junit.jupiter.api.Test

class InkverseLegacySectionMappingTest {

    @Test
    fun `legacy home maps to home`() {
        TopLevelRoute.Inicio.toInkverseSection() shouldBe InkverseSection.HOME
    }

    @Test
    fun `library and history map to read`() {
        TopLevelRoute.Library.toInkverseSection() shouldBe InkverseSection.READ
        TopLevelRoute.History.toInkverseSection() shouldBe InkverseSection.READ
    }

    @Test
    fun `updates and browse map to discover`() {
        TopLevelRoute.Updates.toInkverseSection() shouldBe InkverseSection.DISCOVER
        TopLevelRoute.Browse.toInkverseSection() shouldBe InkverseSection.DISCOVER
    }

    @Test
    fun `more maps to profile`() {
        TopLevelRoute.More.toInkverseSection() shouldBe InkverseSection.PROFILE
    }

    @Test
    fun `home destination resolves to inicio route`() {
        InkverseDestination(InkverseSection.HOME, "home")
            .toTopLevelRoute() shouldBe TopLevelRoute.Inicio
    }

    @Test
    fun `read destinations resolve by key`() {
        InkverseDestination(InkverseSection.READ, "library")
            .toTopLevelRoute() shouldBe TopLevelRoute.Library
        InkverseDestination(InkverseSection.READ, "history")
            .toTopLevelRoute() shouldBe TopLevelRoute.History
        InkverseDestination(InkverseSection.READ, "unknown")
            .toTopLevelRoute() shouldBe null
    }

    @Test
    fun `discover destinations resolve by key`() {
        InkverseDestination(InkverseSection.DISCOVER, "updates")
            .toTopLevelRoute() shouldBe TopLevelRoute.Updates
        InkverseDestination(InkverseSection.DISCOVER, "browse")
            .toTopLevelRoute() shouldBe TopLevelRoute.Browse
        InkverseDestination(InkverseSection.DISCOVER, "unknown")
            .toTopLevelRoute() shouldBe null
    }

    @Test
    fun `profile destination resolves by key`() {
        InkverseDestination(InkverseSection.PROFILE, "more")
            .toTopLevelRoute() shouldBe TopLevelRoute.More
        InkverseDestination(InkverseSection.PROFILE, "unknown")
            .toTopLevelRoute() shouldBe null
    }

    @Test
    fun `watch destinations resolve to anime host routes`() {
        InkverseDestination(InkverseSection.WATCH, "discover")
            .toTopLevelRoute() shouldBe TopLevelRoute.Browse
        InkverseDestination(InkverseSection.WATCH, "library")
            .toTopLevelRoute() shouldBe TopLevelRoute.Library
        InkverseDestination(InkverseSection.WATCH, "history")
            .toTopLevelRoute() shouldBe TopLevelRoute.History
        InkverseDestination(InkverseSection.WATCH, "updates")
            .toTopLevelRoute() shouldBe TopLevelRoute.Updates
        InkverseDestination(InkverseSection.WATCH, "details")
            .toTopLevelRoute() shouldBe null
        InkverseDestination(InkverseSection.WATCH, "unknown")
            .toTopLevelRoute() shouldBe null
    }
}
