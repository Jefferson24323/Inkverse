package app.inkverse.domain.watch

/** Stable identifiers are owned by the legacy data layer; feature APIs expose opaque IDs. */
@JvmInline
public value class WatchAnimeId(public val value: Long)

@JvmInline
public value class WatchEpisodeId(public val value: Long)

@JvmInline
public value class WatchSourceId(public val value: Long)

/** Read-only anime summary suitable for catalogue, library and continue-watching UI. */
public data class WatchAnime(
    val id: WatchAnimeId,
    val sourceId: WatchSourceId,
    val title: String,
    val thumbnailUrl: String?,
    val description: String?,
    val genres: List<String>,
    val inLibrary: Boolean,
)

/** Episode metadata and persisted playback progress. */
public data class WatchEpisode(
    val id: WatchEpisodeId,
    val animeId: WatchAnimeId,
    val title: String,
    val number: Double,
    val isWatched: Boolean,
    val positionMs: Long,
    val durationMs: Long,
    val updatedAtEpochMs: Long = 0L,
) {
    public val isInProgress: Boolean
        get() = !isWatched && positionMs > 0L && (durationMs <= 0L || positionMs < durationMs)
}

/** Request passed from Watch UI to the existing playback implementation. */
public data class WatchPlaybackRequest(
    val animeId: WatchAnimeId,
    val episodeId: WatchEpisodeId,
    val startPositionMs: Long = 0L,
) {
    init {
        require(startPositionMs >= 0L) { "Playback position cannot be negative" }
    }
}

/** Progress updates are persisted by the data layer, never by the UI feature. */
public data class WatchPlaybackProgress(
    val episodeId: WatchEpisodeId,
    val positionMs: Long,
    val durationMs: Long,
    val updatedAtEpochMs: Long,
) {
    init {
        require(positionMs >= 0L) { "Playback position cannot be negative" }
        require(durationMs >= 0L) { "Duration cannot be negative" }
        require(updatedAtEpochMs >= 0L) { "Timestamp cannot be negative" }
    }
}

/** Feature-facing repository boundary. Implementations belong in a data integration module. */
public interface WatchRepository {
    public suspend fun getLibrary(): List<WatchAnime>
    public suspend fun getAnime(animeId: WatchAnimeId): WatchAnime?
    public suspend fun getEpisodes(animeId: WatchAnimeId): List<WatchEpisode>
    public suspend fun getContinueWatching(limit: Int): List<Pair<WatchAnime, WatchEpisode>>
    public suspend fun saveProgress(progress: WatchPlaybackProgress)
    public suspend fun setWatched(episodeId: WatchEpisodeId, watched: Boolean)
}
