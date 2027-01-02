package eu.kanade.tachiyomi.ui.stats

import android.content.Context
import androidx.compose.ui.util.fastDistinctBy
import androidx.compose.ui.util.fastFilter
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import app.inkverse.feature.read.domain.ReadContentClassifier
import app.inkverse.feature.read.domain.ReadContentTypeOverride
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
import eu.kanade.tachiyomi.ui.browse.anime.RetrospectivaAnime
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
import tachiyomi.domain.history.model.HistoryWithRelations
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
import kotlin.math.roundToInt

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

            // INKVERSE pacote 352: historico
            // carregado uma vez so, pro perfil
            // e pros habitos de leitura.
            val historico = getHistory.subscribe("")
                .first()
            val profileStatData =
                getProfileStatData(historico)
            val habitosStatData =
                getHabitosManga(historico)
            val notasStatData =
                getNotasManga(scoredMangaTrackerMap)
            // INKVERSE pacote 169 (item 55 do PDF):
            // retrospectiva do ano; a parte de leitura sai da
            // biblioteca ja carregada, a de anime chega em
            // paralelo com as estatisticas de anime.
            val retrospectivaStatData = getRetrospectivaStatData(
                distinctLibraryManga = distinctLibraryManga,
                tempoLeituraMs = overviewStatData.totalReadDuration,
            )
            state.update {
                StatsScreenState.Success(
                    overview = overviewStatData,
                    titles = titlesStatData,
                    chapters = chaptersStatData,
                    trackers = trackersStatData,
                    profile = profileStatData,
                    retrospectiva = retrospectivaStatData,
                    habitos = habitosStatData,
                    notas = notasStatData,
                )
            }
            launch {
                val anime = animeAsync.await()
                val retrospectivaAnime = carregarRetrospectivaAnime()
                state.update { atual ->
                    if (atual is StatsScreenState.Success) {
                        atual.copy(
                            anime = anime,
                            animeCarregando = false,
                            retrospectiva = atual.retrospectiva?.copy(
                                anime = retrospectivaAnime?.let { dados ->
                                    StatsData.Retrospectiva
                                        .AnimeRetrospectiva(
                                            animesBiblioteca =
                                            anime?.biblioteca ?: 0L,
                                            episodiosAssistidos =
                                            anime
                                                ?.episodiosAssistidos
                                                ?: 0L,
                                            tempoAssistidoMs =
                                            dados.tempoAssistidoMs,
                                            duracoesLimitadas =
                                            dados.duracoesLimitadas,
                                            generos =
                                            dados.generosMaisAssistidos
                                                .map {
                                                    StatsData
                                                        .Retrospectiva
                                                        .Genero(
                                                            nome = it.nome,
                                                            total =
                                                            it.total,
                                                        )
                                                },
                                            animeMaisAssistido =
                                            dados.animeMaisAssistido
                                                ?.let {
                                                    StatsData
                                                        .Retrospectiva
                                                        .Destaque(
                                                            titulo =
                                                            it.titulo,
                                                            total =
                                                            it.total,
                                                        )
                                                },
                                        )
                                },
                                animeCarregando = false,
                            ),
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
                duracoesLimitadas = dados.duracoesLimitadas,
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
                diasAssistidos = dados.diasAssistidos,
                animesVinculadosTracker =
                dados.animesVinculadosTracker,
                servicosTracker = dados.servicosTracker,
                atualizacaoAutomaticaLigada =
                dados.atualizacaoAutomaticaLigada,
                atualizacaoAutomaticaIntervaloHoras =
                dados.atualizacaoAutomaticaIntervaloHoras,
                atualizacaoAutomaticaLimite =
                dados.atualizacaoAutomaticaLimite,
                animesNaAtualizacaoAutomatica =
                dados.animesNaAtualizacaoAutomatica,
                habitos = dados.habitos?.let { habitos ->
                    StatsData.Habitos(
                        periodoPreferido =
                        habitos.periodoPreferido,
                        porSemana = habitos.porSemana,
                        destaque24h = habitos.destaque24h,
                        destaque30d = habitos.destaque30d,
                        total = habitos.total,
                    )
                },
                notas = dados.notas?.let { notas ->
                    StatsData.Notas(
                        totalAvaliados =
                        notas.totalAvaliados,
                        distribuicao = notas.distribuicao,
                    )
                },
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }

    // INKVERSE pacote 169 (item 55 do PDF): parte de
    // leitura da retrospectiva. Genero e formato pesam
    // pelos capitulos lidos de cada obra; marcador de
    // formato (manhwa, webtoon...) nao conta como genero.
    // Obra sem capitulo lido nao entra em genero, formato
    // nem destaque: nada e inventado.
    private fun getRetrospectivaStatData(
        distinctLibraryManga: List<LibraryManga>,
        tempoLeituraMs: Long,
    ): StatsData.Retrospectiva {
        val lidas = distinctLibraryManga.filter { it.readCount > 0L }
        val marcadoresFormato = setOf(
            "manhwa",
            "webtoon",
            "manhua",
            "graphic novel",
            "comic book",
            "western comics",
            "banda desenhada",
            "web comic coreano",
            "korean webcomic",
            "webcomic chines",
            "chinese webcomic",
        )
        val generos = mutableMapOf<String, Long>()
        val formatos = mutableMapOf<String, Long>()
        for (item in lidas) {
            item.manga.genre.orEmpty()
                .map { it.trim() }
                .filter {
                    it.isNotBlank() &&
                        it.lowercase() !in marcadoresFormato
                }
                .distinct()
                .forEach { genero ->
                    generos[genero] =
                        (generos[genero] ?: 0L) + item.readCount
                }
            val formato = ReadContentClassifier.classify(
                title = item.manga.title,
                genres = item.manga.genre.orEmpty(),
                manualOverride =
                ReadContentTypeOverride.read(item.manga.notes),
            ).name
            formatos[formato] =
                (formatos[formato] ?: 0L) + item.readCount
        }
        val obraMaisLida = lidas.maxByOrNull { it.readCount }
        return StatsData.Retrospectiva(
            ano = java.util.Calendar.getInstance()
                .get(java.util.Calendar.YEAR),
            capitulosLidos = lidas.sumOf { it.readCount },
            obrasBiblioteca = distinctLibraryManga.size.toLong(),
            tempoLeituraMs = tempoLeituraMs,
            generosLeitura = generos.entries
                .sortedWith(
                    compareByDescending<Map.Entry<String, Long>> {
                        it.value
                    }.thenBy { it.key.lowercase() },
                )
                .take(5)
                .map {
                    StatsData.Retrospectiva.Genero(
                        nome = it.key,
                        total = it.value,
                    )
                },
            formatoMaisLido = formatos.entries
                .maxByOrNull { it.value }
                ?.key,
            obraMaisLida = obraMaisLida?.let {
                StatsData.Retrospectiva.Destaque(
                    titulo = it.manga.title,
                    total = it.readCount,
                )
            },
        )
    }

    // Falha na retrospectiva de anime nao derruba a tela:
    // devolve null e o cartao mostra so a parte de leitura.
    private suspend fun carregarRetrospectivaAnime(): RetrospectivaAnime? {
        return try {
            AnimeBanco.retrospectiva(context)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }

    // INKVERSE pacote 352: habitos de
    // leitura igual ao AniZen (Apache 2.0,
    // credito): periodo preferido pela
    // hora, ritmo por semana nos ultimos
    // 30 dias e destaque de 24h e de 30d,
    // do historico ja carregado.
    private fun getHabitosManga(
        historico: List<HistoryWithRelations>,
    ): StatsData.Habitos {
        val agora = System.currentTimeMillis()
        val diaMs = 86_400_000L
        val tempos = historico.mapNotNull {
            it.readAt?.toEpochMilliseconds()
        }.filter { it > 0L }
        val horaTopo = tempos.map { tempo ->
            java.util.Calendar.getInstance().apply {
                timeInMillis = tempo
            }.get(java.util.Calendar.HOUR_OF_DAY)
        }.groupingBy { it }.eachCount()
            .maxByOrNull { it.value }?.key
        val periodo = when (horaTopo) {
            null -> -1
            in 5..11 -> 0
            in 12..17 -> 1
            in 18..22 -> 2
            else -> 3
        }
        val ultimos30 = tempos.count {
            it > agora - 30 * diaMs
        }
        val primeiro = tempos.minOrNull() ?: 0L
        val dias = if (primeiro > 0L) {
            ((agora - primeiro) / diaMs).coerceIn(7L, 30L)
        } else {
            30L
        }
        fun destaque(desde: Long): String? {
            return historico.filter {
                (it.readAt?.toEpochMilliseconds() ?: 0L) >
                    desde
            }.groupingBy { it.mangaId }.eachCount()
                .maxByOrNull { it.value }
                ?.let { topo ->
                    historico.firstOrNull {
                        it.mangaId == topo.key
                    }?.title
                }
        }
        return StatsData.Habitos(
            periodoPreferido = periodo,
            porSemana = if (ultimos30 > 0) {
                ultimos30.toDouble() /
                    (dias.toDouble() / 7.0)
            } else {
                0.0
            },
            destaque24h = destaque(agora - diaMs),
            destaque30d = destaque(agora - 30 * diaMs),
            total = tempos.size.toLong(),
        )
    }

    // INKVERSE pacote 352: distribuicao de
    // notas do manga pelos trackers
    // vinculados, media por obra arredondada
    // pra 1 a 10, igual ao AniZen.
    private fun getNotasManga(
        scoredMangaTrackerMap: Map<Long, List<Track>>,
    ): StatsData.Notas {
        val notas = scoredMangaTrackerMap.values.map { tracks ->
            tracks.map(::get10PointScore).average()
                .roundToInt().coerceIn(1, 10)
        }
        return StatsData.Notas(
            totalAvaliados = notas.size.toLong(),
            distribuicao = (1..10).map { nota ->
                notas.count { it == nota }.toLong()
            },
        )
    }

    private fun getProfileStatData(
        historico: List<HistoryWithRelations>,
    ): StatsData.Profile {
        val timeZone = java.util.TimeZone.getDefault()
        fun epochDay(millis: Long): Long {
            return (millis + timeZone.getOffset(millis)) / 86_400_000L
        }
        val readingDays = historico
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
