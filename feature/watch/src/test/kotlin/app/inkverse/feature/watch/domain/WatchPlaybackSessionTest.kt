package app.inkverse.feature.watch.domain

import io.kotest.matchers.shouldBe
import org.junit.jupiter.api.Test

class WatchPlaybackSessionTest {
    @Test
    fun completionUsesNinetyPercentThreshold() {
        WatchPlaybackPolicy.isCompleted(899, 1_000) shouldBe false
        WatchPlaybackPolicy.isCompleted(900, 1_000) shouldBe true
        WatchPlaybackPolicy.isCompleted(1_000, 0) shouldBe false
    }

    @Test
    fun resumePositionIsBoundedAndNeverNegative() {
        WatchPlaybackPolicy.resumePosition(0, 10_000, 2_000) shouldBe 0L
        WatchPlaybackPolicy.resumePosition(5_000, 10_000, 2_000) shouldBe 3_000L
        WatchPlaybackPolicy.resumePosition(50_000, 10_000, 2_000) shouldBe 8_000L
        WatchPlaybackPolicy.resumePosition(1_000, 10_000, 2_000) shouldBe 0L
    }

    @Test
    fun snapshotConvertsToBoundedRepositoryProgress() {
        val snapshot = WatchPlaybackSnapshot(
            episodeId = WatchEpisodeId(42),
            positionMs = 12_000,
            durationMs = 10_000,
            updatedAtEpochMs = 123,
        )
        snapshot.toProgress().positionMs shouldBe 10_000L
        snapshot.toProgress().episodeId.value shouldBe 42
    }
}
