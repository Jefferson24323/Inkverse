package tachiyomi.data.progress

import app.inkverse.domain.progress.ProgressMediaType
import app.inkverse.domain.progress.UnifiedProgressEntry
import app.inkverse.domain.progress.UnifiedProgressFeed
import app.inkverse.domain.progress.UnifiedProgressRepository
import app.inkverse.domain.watch.WatchRepository
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesBinding
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.SingleIn
import kotlinx.coroutines.flow.first
import tachiyomi.domain.history.repository.HistoryRepository

/** Adapts the established manga history and anime playback repositories to the unified feed. */
@Inject
@SingleIn(AppScope::class)
@ContributesBinding(AppScope::class)
class UnifiedProgressRepositoryImpl(
    private val historyRepository: HistoryRepository,
    private val watchRepository: WatchRepository,
) : UnifiedProgressRepository {

    override suspend fun getContinueFeed(limit: Int): List<UnifiedProgressEntry> {
        if (limit <= 0) return emptyList()

        val mangaEntries = historyRepository.getHistory("").first()
            .filter { it.title.isNotBlank() }
            .map { history ->
                UnifiedProgressEntry(
                    mediaType = ProgressMediaType.MANGA,
                    mediaId = history.mangaId.toString(),
                    itemId = history.chapterId.toString(),
                    title = history.title,
                    itemTitle = if (history.chapterNumber > 0.0) {
                        "Capítulo ${history.chapterNumber.toString().removeSuffix(".0")}"
                    } else {
                        "Capítulo"
                    },
                    thumbnailUrl = history.coverData.url,
                    sourceId = history.coverData.sourceId,
                    position = (history.lastPageRead.coerceAtLeast(0) + 1).toLong(),
                    total = 0L,
                    updatedAtEpochMs = history.readAt?.toEpochMilliseconds()?.coerceAtLeast(0L) ?: 0L,
                )
            }

        val animeEntries = watchRepository.getContinueWatching(limit)
            .filter { (anime, _) -> anime.title.isNotBlank() }
            .map { (anime, episode) ->
                UnifiedProgressEntry(
                    mediaType = ProgressMediaType.ANIME,
                    mediaId = anime.id.value.toString(),
                    itemId = episode.id.value.toString(),
                    title = anime.title,
                    itemTitle = episode.title.ifBlank {
                        "Episódio ${episode.number.toString().removeSuffix(".0")}"
                    },
                    thumbnailUrl = anime.thumbnailUrl,
                    sourceId = anime.sourceId.value,
                    position = episode.positionMs.coerceAtLeast(0L),
                    total = episode.durationMs.coerceAtLeast(0L),
                    updatedAtEpochMs = episode.updatedAtEpochMs.coerceAtLeast(0L),
                )
            }

        return UnifiedProgressFeed.merge(mangaEntries, animeEntries, limit)
    }
}
