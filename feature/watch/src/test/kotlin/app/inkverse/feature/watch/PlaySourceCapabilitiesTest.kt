package app.inkverse.feature.watch

import io.kotest.matchers.shouldBe
import org.junit.jupiter.api.Test

class PlaySourceCapabilitiesTest {

    @Test
    fun `legacy anime extension keeps anime capabilities only`() {
        val legacy = PlaySourceCapabilities.LEGACY_ANIME

        legacy.supports(
            WatchContentType.ANIME,
            PlayCapability.PLAYBACK,
        ) shouldBe true
        legacy.supports(
            WatchContentType.MOVIE,
            PlayCapability.PLAYBACK,
        ) shouldBe false
        legacy.supports(
            WatchContentType.SERIES,
            PlayCapability.SEARCH,
        ) shouldBe false
        legacy.supports(
            WatchContentType.DRAMA,
            PlayCapability.EPISODES,
        ) shouldBe false
    }

    @Test
    fun `declared types and capabilities are both required`() {
        val declared = PlaySourceCapabilities(
            contentTypes = setOf(
                WatchContentType.MOVIE,
                WatchContentType.DRAMA,
            ),
            capabilities = setOf(
                PlayCapability.CATALOG,
                PlayCapability.DETAILS,
            ),
        )

        declared.supports(
            WatchContentType.MOVIE,
            PlayCapability.DETAILS,
        ) shouldBe true
        declared.supports(
            WatchContentType.MOVIE,
            PlayCapability.PLAYBACK,
        ) shouldBe false
        declared.supports(
            WatchContentType.ANIME,
            PlayCapability.CATALOG,
        ) shouldBe false
    }
}
