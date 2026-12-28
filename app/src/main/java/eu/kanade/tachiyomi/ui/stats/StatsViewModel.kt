package eu.kanade.tachiyomi.ui.stats

import android.content.Context
import androidx.compose.ui.util.fastDistinctBy
import androidx.compose.ui.util.fastFilter
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesIntoMap
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.binding
import dev.zacsweers.metrox.viewmodel.ViewModelKey
import eu.kanade.core.util.fastCountNot
import eu.kanade.presentation.more.stats.StatsScreenState
import eu.kanade.presentation.more.stats.data.StatsData
import eu.kanade.tachiyomi.data.download.DownloadManager
import eu.kanade.tachiyomi.data.track.TrackerManager
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import tachiyomi.domain.history.interactor.GetHistory
import tachiyomi.domain.history.interactor.GetTotalReadDuration
import tachiyomi.domain.library.model.LibraryManga
import tachiyomi.domain.library.service.LibraryPreferences
import tachiyomi.domain.library.service.LibraryPreferences.Companion.MANGA_HAS_UNREAD
import tachiyomi.domain.library.service.LibraryPreferences.Companion.MANGA_NON_COMPLETED
import tachiyomi.domain.library.service.LibraryPreferences.Companion.MANGA_NON_READ
import tachiyomi.domain.manga.interactor.GetLibraryManga
import tachiyomi.domain.manga.model.MangaStatus
import tachiyomi.domain.track.interactor.GetTracksPerManga
import tachiyomi.domain.track.model.Track
import tachiyomi.source.local.isLocal

@Inject
@ViewModelKey
@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())
class StatsViewModel(
    private val context: Context,
    private val downloadManager: DownloadManager,
    private val getLibraryManga: GetLibraryManga,
    private val getTotalReadDuration: GetTotalReadDuration,
    private val getHistory: GetHistory,
    private val getTracksPerManga: GetTracksPerManga,
    private val preferences: LibraryPreferences,
    private val trackerManager: TrackerManager,
) : ViewModel() {

    val state: StateFlow<StatsScreenState>
        field = MutableStateFlow<StatsScreenState>(StatsScreenState.Loading)

    private val loggedInTrackers by lazy { trackerManager.loggedInTrackers() }

    init {
        viewModelScope.launch(Dispatchers.IO) {
            // INKVERSE auditoria 36: estatisticas de anime
            // contam em paralelo, agregadas no banco; a tela de
            // manga nao espera por elas.
            val animeAsync = async { carregarEstatisticasAnime() }
            val libraryManga = getLibraryManga.await()

            val distinctLibraryManga = libraryManga.fastDistinctBy { it.id }

            val mangaTrackMap = getMangaTrackMap(distinctLibraryManga)
            val scoredMangaTrackerMap = getScoredMangaTrackMap(mangaTrackMap)

            val meanScore = getTrackMeanScore(scoredMangaTrackerMap)

            val overviewStatData = StatsData.Overview(
                libraryMangaCount = distinctLibraryManga.size,
                completedMangaCount = distinctLibraryManga.count {
                    it.manga.status == MangaStatus.Completed && it.unreadCount == 0L
                },
                totalReadDuration = getTotalReadDuration.await(),
            )

            val titlesStatData = StatsData.Titles(
                globalUpdateItemCount = getGlobalUpdateItemCount(libraryManga),
                startedMangaCount = distinctLibraryManga.count { it.hasStarted },
                localMangaCount = distinctLibraryManga.count { it.manga.isLocal() },
            )

            val chaptersStatData = StatsData.Chapters(
                totalChapterCount = distinctLibraryManga.sumOf { it.totalChapters }.toInt(),
                readChapterCount = distinctLibraryManga.sumOf { it.readCount }.toInt(),
                downloadCount = downloadManager.getDownloadCount(),
            )

            val trackersStatData = StatsData.Trackers(
                trackedTitleCount = mangaTrackMap.count { it.value.isNotEmpty() },
                meanScore = meanScore,
                trackerCount = loggedInTrackers.size,
            )

            val profileStatData = getProfileStatData()
            state.update {
                StatsScreenState.Success(
                    overview = overviewStatData,
                    titles = titlesStatData,
                    chapters = chaptersStatData,
                    trackers = trackersStatData,
                    profile = profileStatData,
                )
            }
            launch {
                val anime = animeAsync.await()
                state.update { atual ->
                    if (atual is StatsScreenState.Success) {
                        atual.copy(
                            anime = anime,
                            animeCarregando = false,
                        )
                    } else {
                        atual
                    }
                }
            }
        }
    }

    // Falha na contagem de anime nao derruba a tela: devolve
    // null e a aba Animes avisa com honestidade.
    private suspend fun carregarEstatisticasAnime(): StatsData.Anime? {
        return try {
            val dados = AnimeBanco.estatisticas(context)
            StatsData.Anime(
                biblioteca = dados.biblioteca,
                episodiosAssistidos = dados.episodiosAssistidos,
                tempoAssistidoMs = dados.tempoAssistidoMs,
                assistidosSemDuracao = dados.assistidosSemDuracao,
                episodiosBiblioteca = dados.episodiosBiblioteca,
                emAndamento = dados.emAndamento,
                concluidos = dados.concluidos,
                historico = dados.historico,
                categorias = dados.categorias,
                downloadsConcluidos = dados.downloadsConcluidos,
                downloadsNaFila = dados.downloadsNaFila,
                downloadsBytes = dados.downloadsBytes,
                fontesMaisAssistidas = dados.fontesMaisAssistidas.map {
                    StatsData.Anime.Fonte(
                        nome = it.nome,
                        assistidos = it.assistidos,
                    )
                },
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }

    private suspend fun getProfileStatData(): StatsData.Profile {
        val timeZone = java.util.TimeZone.getDefault()
        fun epochDay(millis: Long): Long {
            return (millis + timeZone.getOffset(millis)) / 86_400_000L
        }
        val readingDays = getHistory.subscribe("")
            .first()
            .mapNotNull { it.readAt?.toEpochMilliseconds() }
            .map(::epochDay)
            .distinct()
            .sorted()
        val today = epochDay(System.currentTimeMillis())
        val daySet = readingDays.toHashSet()
        var currentStreak = 0
        var day = if (today in daySet) today else today - 1
        while (day in daySet) {
            currentStreak++
            day--
        }
        var bestStreak = 0
        var running = 0
        var previous: Long? = null
        for (readingDay in readingDays) {
            running = if (previous != null && readingDay == previous + 1) running + 1 else 1
            if (running > bestStreak) bestStreak = running
            previous = readingDay
        }
        return StatsData.Profile(
            currentStreak = currentStreak,
            bestStreak = bestStreak,
            readingDays = readingDays,
        )
    }
    private fun getGlobalUpdateItemCount(libraryManga: List<LibraryManga>): Int {
        val includedCategories = preferences.updateCategories.get().map { it.toLong() }
        val excludedCategories = preferences.updateCategoriesExclude.get().map { it.toLong() }
        val updateRestrictions = preferences.autoUpdateMangaRestrictions.get()

        return libraryManga.filter {
            val included = includedCategories.isEmpty() || it.categories.intersect(includedCategories).isNotEmpty()
            val excluded = it.categories.intersect(excludedCategories).isNotEmpty()
            included && !excluded
        }
            .fastCountNot {
                (MANGA_NON_COMPLETED in updateRestrictions && it.manga.status == MangaStatus.Completed) ||
                    (MANGA_HAS_UNREAD in updateRestrictions && it.unreadCount != 0L) ||
                    (MANGA_NON_READ in updateRestrictions && it.totalChapters > 0 && !it.hasStarted)
            }
    }

    private suspend fun getMangaTrackMap(libraryManga: List<LibraryManga>): Map<Long, List<Track>> {
        val loggedInTrackerIds = loggedInTrackers.map { it.id }.toHashSet()
        if (loggedInTrackerIds.isEmpty()) return emptyMap()

        val tracksPerManga = getTracksPerManga.await()
        return libraryManga.associate { manga ->
            val tracks = tracksPerManga[manga.id].orEmpty()
                .fastFilter { it.trackerId in loggedInTrackerIds }

            manga.id to tracks
        }
    }

    private fun getScoredMangaTrackMap(mangaTrackMap: Map<Long, List<Track>>): Map<Long, List<Track>> {
        return mangaTrackMap.mapNotNull { (mangaId, tracks) ->
            val trackList = tracks.mapNotNull { track ->
                track.takeIf { it.score > 0.0 }
            }
            if (trackList.isEmpty()) return@mapNotNull null
            mangaId to trackList
        }.toMap()
    }

    private fun getTrackMeanScore(scoredMangaTrackMap: Map<Long, List<Track>>): Double {
        return scoredMangaTrackMap
            .map { (_, tracks) ->
                tracks.map(::get10PointScore).average()
            }
            .fastFilter { !it.isNaN() }
            .average()
    }

    private fun get10PointScore(track: Track): Double {
        val service = trackerManager.get(track.trackerId)!!
        return service.get10PointScore(track)
    }
}
