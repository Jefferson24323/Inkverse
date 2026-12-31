package eu.kanade.tachiyomi.ui.inicio.discovery

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import app.cash.sqldelight.async.coroutines.awaitAsList
import app.inkverse.feature.home.discovery.HomeCatalogFormat
import app.inkverse.feature.home.discovery.HomeCatalogItem
import app.inkverse.feature.home.discovery.HomePersonalizedRecommendationEngine
import app.inkverse.feature.home.discovery.HomePreferenceInteraction
import app.inkverse.feature.home.discovery.HomePreferenceInteractionType
import app.inkverse.feature.home.discovery.HomeRecommendationProfileProvider
import app.inkverse.feature.home.discovery.PersistentHomePreferenceInteractionStore
import app.inkverse.feature.read.ReadContentType
import app.inkverse.feature.read.domain.ReadContentClassifier
import app.inkverse.feature.read.domain.ReadContentTypeOverride
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesIntoMap
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.binding
import dev.zacsweers.metrox.viewmodel.ViewModelKey
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import tachiyomi.core.common.preference.PreferenceStore
import tachiyomi.data.Database
import tachiyomi.domain.manga.model.Manga
import tachiyomi.domain.manga.repository.MangaRepository
import java.util.Locale

/** Leitura recente resolvida pela tela: obra e quando foi lida. */
data class LeituraRecenteInicio(
    val mangaId: Long,
    val lidoEmMs: Long,
)

/** Obra das novidades ranqueada pelo perfil real de gêneros. */
data class RecomendacaoInicio(
    val mangaId: Long,
    val generosCombinados: List<String>,
)

/** UI state da seção "Para você" ranqueada do Início. */
data class RecomendacoesInicioUiState(
    val recomendacoes: List<RecomendacaoInicio> = emptyList(),
    val generosTop: List<String> = emptyList(),
)

// INKVERSE pacote 187 (v54): recomendacoes inteligentes de
// verdade na Home, usando o motor que ja existe no codigo
// (v47-v52). A coleta automatica grava as interacoes reais
// ja resolvidas (historico de leitura de manga e historico
// de anime, com generos e formato) no armazenamento
// persistente limitado; o perfil aprendido (peso por genero
// com decaimento de 30 dias + formato preferido) ranqueia
// as novidades da biblioteca. O que ja esta no Continuar
// fica de fora. Tudo limitado (candidatos e recentes da
// tela, 200 animes do historico) e fora da thread da tela:
// nada varre a biblioteca inteira. Em modo anonimo nada e
// coletado nem recomendado, e a secao volta a ordem normal.
@Inject
@ViewModelKey
@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())
class RecomendacoesInicioViewModel(
    private val mangaRepository: MangaRepository,
    private val database: Database,
    private val preferenceStore: PreferenceStore,
) : ViewModel() {

    private val interactionStore =
        PersistentHomePreferenceInteractionStore(preferenceStore)
    private val profileProvider =
        HomeRecommendationProfileProvider(interactionStore)

    // INKVERSE pacote 212 (arquitetura v53): entrada unica
    // do fluxo perfil aprendido -> ranking, sem duplicar a
    // composicao que o pacote 187 fazia na mao.
    private val recommendationEngine =
        HomePersonalizedRecommendationEngine(profileProvider)
    private val _state = MutableStateFlow(RecomendacoesInicioUiState())
    val state: StateFlow<RecomendacoesInicioUiState> = _state.asStateFlow()
    private var job: Job? = null
    private var ultimaChave: String? = null

    fun atualizar(
        candidatosIds: List<Long>,
        recentes: List<LeituraRecenteInicio>,
        anonimo: Boolean,
    ) {
        val chave = candidatosIds.joinToString(",") + "|" +
            recentes.joinToString(",") { it.mangaId.toString() } +
            "|" + anonimo + "|" + preferenciasConteudo() +
            "|" + controleRecomendacoes()
        if (chave == ultimaChave) return
        ultimaChave = chave
        job?.cancel()
        // INKVERSE pacote 235 (Etapa 7): personalizacao
        // desligada nao coleta nem ranqueia, igual ao
        // modo anonimo; a secao volta a ordem normal.
        if (anonimo || candidatosIds.isEmpty() ||
            !personalizacaoAtiva()
        ) {
            _state.update { RecomendacoesInicioUiState() }
            return
        }
        job = viewModelScope.launch(Dispatchers.IO) {
            try {
                val estado = calcular(candidatosIds, recentes)
                _state.update { estado }
            } catch (error: CancellationException) {
                throw error
            } catch (_: Exception) {
                // Falha suave: sem ranking, a secao mostra as
                // novidades na ordem normal.
                _state.update { RecomendacoesInicioUiState() }
            }
        }
    }

    private suspend fun calcular(
        candidatosIds: List<Long>,
        recentes: List<LeituraRecenteInicio>,
    ): RecomendacoesInicioUiState {
        val candidatos = candidatosIds.take(MAX_CANDIDATOS)
            .mapNotNull { id ->
                runCatching { mangaRepository.getMangaById(id) }
                    .getOrNull()
            }
        if (candidatos.isEmpty()) return RecomendacoesInicioUiState()

        val generosOriginais = mutableMapOf<String, String>()
        fun registrarGeneros(generos: List<String>) {
            generos.forEach { genero ->
                val chave = genero.trim().lowercase(Locale.ROOT)
                if (chave.isNotEmpty() && chave !in generosOriginais) {
                    generosOriginais[chave] = genero.trim()
                }
            }
        }
        candidatos.forEach { registrarGeneros(generosDe(it)) }

        // Coleta automatica: leitura recente de manga vira
        // interacao resolvida (fonte + obra, generos, formato
        // e quando leu). Gravar de novo a mesma leitura nao
        // duplica: o armazenamento descarta duplicata exata.
        val interacoes = mutableListOf<HomePreferenceInteraction>()
        val idsContinuar = mutableSetOf<String>()
        recentes.take(MAX_RECENTES).forEach { recente ->
            val manga = runCatching {
                mangaRepository.getMangaById(recente.mangaId)
            }.getOrNull() ?: return@forEach
            registrarGeneros(generosDe(manga))
            val itemId = manga.source.toString() + ":" + manga.id
            idsContinuar += itemId
            interacoes += HomePreferenceInteraction(
                itemId = itemId,
                format = formatoDe(manga),
                genreIds = generosDe(manga).toSet(),
                type = HomePreferenceInteractionType
                    .READ_OR_WATCH_PROGRESS,
                occurredAtEpochMs = recente.lidoEmMs.coerceAtLeast(0L),
            )
        }

        // Historico de anime entra no mesmo perfil: generos
        // do que ele assistiu pesam junto com os de manga.
        val animes = database.animeQueries
            .getAnimeGenerosRecomendacao { id, fonteId, genero, vistoEm ->
                AnimeGeneroLinha(id, fonteId, genero, vistoEm)
            }
            .awaitAsList()
        animes.forEach { linha ->
            val generos = linha.genero.orEmpty()
                .split(',')
                .map { it.trim() }
                .filter { it.isNotBlank() }
                .distinct()
            if (generos.isEmpty()) return@forEach
            registrarGeneros(generos)
            interacoes += HomePreferenceInteraction(
                itemId = "anime:" + linha.fonteId + ":" + linha.id,
                format = HomeCatalogFormat.ANIME,
                genreIds = generos.toSet(),
                type = HomePreferenceInteractionType
                    .READ_OR_WATCH_PROGRESS,
                occurredAtEpochMs = linha.vistoEm.coerceAtLeast(0L),
            )
        }
        // INKVERSE pacote 235 (Etapa 7): depois de
        // limpar os dados, o historico antigo nao e
        // recoletado; so interacao nova entra.
        val limpoEm = preferenceStore.getLong(
            "pref_recommendations_cleared_at",
            0L,
        ).get()
        interacoes
            .filter { it.occurredAtEpochMs > limpoEm }
            .forEach(interactionStore::append)

        val perfil = profileProvider.getProfile(
            nowEpochMs = System.currentTimeMillis(),
            excludedItemIds = idsContinuar,
        )
        // INKVERSE pacote 233 (Etapa 7): preferencia
        // declarada ranqueia mesmo sem perfil aprendido.
        if (perfil.genreWeights.isEmpty() &&
            preferenciasConteudo().isBlank()
        ) {
            return RecomendacoesInicioUiState()
        }

        val catalogo = candidatos.map { manga ->
            HomeCatalogItem(
                id = manga.source.toString() + ":" + manga.id,
                title = manga.title,
                format = formatoDe(manga),
                genreIds = generosDe(manga).toSet(),
            )
        }
        val ranqueadas = recommendationEngine.recommend(
            catalogue = catalogo,
            nowEpochMs = System.currentTimeMillis(),
            excludedItemIds = idsContinuar,
            limit = MAX_CANDIDATOS,
        )
        // INKVERSE pacote 233 (Etapa 7): generos,
        // categorias e tipos preferidos sobem na ordem
        // do Para voce, sem esconder o resto.
        val prefGeneros = conjuntoPreferencia(
            "pref_content_genres",
        )
        val prefCategorias = conjuntoPreferencia(
            "pref_content_categories",
        )
        val prefTipos = conjuntoPreferencia(
            "pref_content_types",
        )
        // INKVERSE pacote 237: o mapper vai na
        // consulta, nao no awaitAsList (correcao
        // da compilacao do Montar, pacote 233).
        val categoriasPorManga: Map<Long, List<String>> =
            if (prefCategorias.isEmpty()) {
                emptyMap()
            } else {
                database.categoryQueries
                    .getCategoriesByMangaIds(
                        candidatos.map { it.id },
                    ) { mangaId, _, nome, _, _ ->
                        mangaId to nome
                    }
                    .awaitAsList()
                    .groupBy({ it.first }, { it.second })
            }
        val candidatosPorId = candidatos.associateBy { it.id }
        val ranqueadasOrdenadas = ranqueadas
            .sortedByDescending { recomendacao ->
                val mangaId = recomendacao.item.id
                    .substringAfterLast(':')
                    .toLongOrNull()
                val manga = mangaId?.let { candidatosPorId[it] }
                if (manga == null) {
                    0
                } else {
                    val generosManga = generosDe(manga)
                        .map { it.lowercase(Locale.ROOT) }
                        .toSet()
                    val categoriasManga = categoriasPorManga
                        .getOrDefault(manga.id, emptyList())
                        .map { it.lowercase(Locale.ROOT) }
                        .toSet()
                    generosManga.intersect(prefGeneros).size * 3 +
                        categoriasManga
                            .intersect(prefCategorias).size * 2 +
                        if (formatoDe(manga).name
                                .lowercase(Locale.ROOT) in prefTipos
                        ) {
                            2
                        } else {
                            0
                        }
                }
            }
        val generosTop = perfil.genreWeights.entries
            .sortedByDescending { it.value }
            .take(3)
            .map { generosOriginais[it.key] ?: it.key }
        return RecomendacoesInicioUiState(
            recomendacoes = ranqueadasOrdenadas
                .mapNotNull { recomendacao ->
                    val mangaId = recomendacao.item.id
                        .substringAfterLast(':')
                        .toLongOrNull()
                        ?: return@mapNotNull null
                    RecomendacaoInicio(
                        mangaId = mangaId,
                        generosCombinados = recomendacao.matchedGenres
                            .map { generosOriginais[it] ?: it }
                            .sorted(),
                    )
                },
            generosTop = generosTop,
        )
    }

    // INKVERSE pacote 235 (Etapa 7): controle da
    // personalizacao guardado so neste aparelho.
    private fun personalizacaoAtiva(): Boolean =
        preferenceStore.getBoolean(
            "pref_recommendations_personalization",
            true,
        ).get()

    private fun controleRecomendacoes(): String =
        personalizacaoAtiva().toString() + "|" +
            preferenceStore.getLong(
                "pref_recommendations_cleared_at",
                0L,
            ).get()

    // INKVERSE pacote 233 (Etapa 7): preferencias de
    // conteudo guardadas so neste aparelho.
    private fun preferenciasConteudo(): String =
        listOf(
            "pref_content_genres",
            "pref_content_categories",
            "pref_content_types",
        ).joinToString("|") { chave ->
            preferenceStore.getString(chave, "").get()
        }

    private fun conjuntoPreferencia(chave: String): Set<String> =
        preferenceStore.getString(chave, "").get()
            .split(',')
            .map { it.trim().lowercase(Locale.ROOT) }
            .filter { it.isNotEmpty() }
            .toSet()

    private fun generosDe(manga: Manga): List<String> =
        manga.genre.orEmpty()
            .map { it.trim() }
            .filter { it.isNotBlank() && !it.startsWith("[[") }
            .distinct()

    private fun formatoDe(manga: Manga): HomeCatalogFormat =
        when (
            ReadContentClassifier.classify(
                title = manga.title,
                genres = manga.genre.orEmpty(),
                manualOverride = ReadContentTypeOverride
                    .read(manga.notes),
            )
        ) {
            ReadContentType.MANGA -> HomeCatalogFormat.MANGA
            ReadContentType.MANHWA -> HomeCatalogFormat.MANHWA
            ReadContentType.MANHUA -> HomeCatalogFormat.MANHUA
            ReadContentType.COMIC -> HomeCatalogFormat.COMIC
        }

    private companion object {
        const val MAX_CANDIDATOS = 12
        const val MAX_RECENTES = 30
    }
}

private data class AnimeGeneroLinha(
    val id: Long,
    val fonteId: Long,
    val genero: String?,
    val vistoEm: Long,
)
