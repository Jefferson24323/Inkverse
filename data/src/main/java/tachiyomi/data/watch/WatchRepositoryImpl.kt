package tachiyomi.data.watch

import app.cash.sqldelight.async.coroutines.awaitAsList
import app.cash.sqldelight.async.coroutines.awaitAsOneOrNull
import app.inkverse.feature.watch.domain.WatchAnime
import app.inkverse.feature.watch.domain.WatchAnimeId
import app.inkverse.feature.watch.domain.WatchEpisode
import app.inkverse.feature.watch.domain.WatchEpisodeId
import app.inkverse.feature.watch.domain.WatchPlaybackProgress
import app.inkverse.feature.watch.domain.WatchRepository
import app.inkverse.feature.watch.domain.WatchSourceId
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesBinding
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.SingleIn
import tachiyomi.data.Database

/** Bridges the Watch feature contract to the existing anime SQLDelight tables. */
@Inject
@SingleIn(AppScope::class)
@ContributesBinding(AppScope::class)
class WatchRepositoryImpl(
    private val database: Database,
) : WatchRepository {

    override suspend fun getLibrary(): List<WatchAnime> =
        database.animeQueries.getWatchLibrary { id, sourceId, title, thumbnail, description, genre ->
            WatchAnime(
                id = WatchAnimeId(id),
                sourceId = WatchSourceId(sourceId),
                title = title,
                thumbnailUrl = thumbnail,
                description = description,
                genres = genre.toGenres(),
                inLibrary = true,
            )
        }.awaitAsList()

    override suspend fun getAnime(animeId: WatchAnimeId): WatchAnime? =
        database.animeQueries.getWatchAnimeById(animeId.value) {
                id,
                sourceId,
                title,
                thumbnail,
                description,
                genre,
                favorite,
            ->
            WatchAnime(
                id = WatchAnimeId(id),
                sourceId = WatchSourceId(sourceId),
                title = title,
                thumbnailUrl = thumbnail,
                description = description,
                genres = genre.toGenres(),
                inLibrary = favorite == 1L,
            )
        }.awaitAsOneOrNull()

    override suspend fun getEpisodes(animeId: WatchAnimeId): List<WatchEpisode> =
        database.animeQueries.getWatchEpisodes(animeId.value) {
                id,
                parentAnimeId,
                title,
                number,
                seen,
                position,
                duration,
            ->
            WatchEpisode(
                id = WatchEpisodeId(id),
                animeId = WatchAnimeId(parentAnimeId),
                title = title,
                number = number,
                isWatched = seen == 1L,
                positionMs = position,
                durationMs = duration,
            )
        }.awaitAsList()

    override suspend fun getContinueWatching(limit: Int): List<Pair<WatchAnime, WatchEpisode>> {
        if (limit <= 0) return emptyList()
        return database.animeQueries.getAnimeContinueWatching(limit.toLong()) {
                animeId,
                sourceId,
                animeUrl,
                animeTitle,
                thumbnail,
                episodeId,
                episodeUrl,
                episodeTitle,
                episodeNumber,
                episodeThumbnail,
                position,
                duration,
                watchedAt,
            ->
            WatchAnime(
                id = WatchAnimeId(animeId),
                sourceId = WatchSourceId(sourceId),
                title = animeTitle,
                thumbnailUrl = thumbnail,
                description = null,
                genres = emptyList(),
                inLibrary = true,
            ) to WatchEpisode(
                id = WatchEpisodeId(episodeId),
                animeId = WatchAnimeId(animeId),
                title = episodeTitle,
                number = episodeNumber,
                isWatched = false,
                positionMs = position,
                durationMs = duration,
            )
        }.awaitAsList()
    }

    override suspend fun saveProgress(progress: WatchPlaybackProgress) {
        val animeId = database.animeQueries
            .getAnimeIdByEpisode(progress.episodeId.value) { it }
            .awaitAsOneOrNull() ?: return
        val completed = progress.durationMs > 0L &&
            progress.positionMs >= progress.durationMs * 9 / 10
        database.animeQueries.updateAnimeEpisodeProgress(
            id = progress.episodeId.value,
            positionMs = progress.positionMs,
            durationMs = progress.durationMs,
            seen = if (completed) 1L else 0L,
            watchedAt = progress.updatedAtEpochMs,
        )
        database.animeQueries.upsertAnimeHistory(
            animeId = animeId,
            episodeId = progress.episodeId.value,
            positionMs = progress.positionMs,
            durationMs = progress.durationMs,
            watchedAt = progress.updatedAtEpochMs,
        )
    }

    override suspend fun setWatched(episodeId: WatchEpisodeId, watched: Boolean) {
        if (watched) {
            database.animeQueries.markAnimeEpisodeSeen(episodeId.value)
        } else {
            database.animeQueries.markAnimeEpisodeUnseen(episodeId.value)
        }
    }

    private fun String?.toGenres(): List<String> =
        this.orEmpty().split(',').map(String::trim).filter(String::isNotEmpty)
}
