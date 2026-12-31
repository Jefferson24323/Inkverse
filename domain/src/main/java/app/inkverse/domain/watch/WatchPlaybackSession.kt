package app.inkverse.domain.watch

/**
 * Pure playback-session rules shared by Watch UI and the player adapter.
 *
 * This type deliberately does not depend on Android, MPV, SQLDelight or Compose.
 * The app/player layer can translate MPV readings into snapshots and persist the
 * resulting progress through WatchRepository.
 */
public data class WatchPlaybackSnapshot(
    val episodeId: WatchEpisodeId,
    val positionMs: Long,
    val durationMs: Long,
    val updatedAtEpochMs: Long,
) {
    init {
        require(positionMs >= 0L) { "Position cannot be negative" }
        require(durationMs >= 0L) { "Duration cannot be negative" }
        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }
    }

    public fun toProgress(
        completionPercent: Int = WatchPlaybackPolicy.COMPLETION_PERCENT,
    ): WatchPlaybackProgress =
        WatchPlaybackProgress(
            episodeId = episodeId,
            positionMs = positionMs.coerceAtMost(durationMs.takeIf { it > 0L } ?: Long.MAX_VALUE),
            durationMs = durationMs,
            updatedAtEpochMs = updatedAtEpochMs,
            completionPercent = completionPercent.coerceIn(50, 100),
        )
}

/** Playback resume and completion rules, independent of any player engine. */
public object WatchPlaybackPolicy {
    /** Consider an episode complete at 90%, matching the Watch data query. */
    public const val COMPLETION_PERCENT: Int = 90

    public fun isCompleted(positionMs: Long, durationMs: Long): Boolean {
        if (durationMs <= 0L) return false
        return positionMs >= (durationMs * COMPLETION_PERCENT / 100L)
    }

    /**
     * Returns a safe resume point. Optional rewind helps avoid resuming exactly
     * at a scene transition; it never returns a negative value.
     */
    public fun resumePosition(
        savedPositionMs: Long,
        durationMs: Long,
        rewindMs: Long = 0L,
    ): Long {
        if (savedPositionMs <= 0L || durationMs <= 0L) return 0L
        require(rewindMs >= 0L) { "Rewind cannot be negative" }
        val bounded = savedPositionMs.coerceAtMost(durationMs)
        return (bounded - rewindMs).coerceAtLeast(0L)
    }
}
