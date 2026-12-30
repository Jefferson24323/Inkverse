package eu.kanade.tachiyomi.ui.home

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
}
