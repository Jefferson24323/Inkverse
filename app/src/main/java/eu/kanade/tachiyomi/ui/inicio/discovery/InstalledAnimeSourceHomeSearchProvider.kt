package eu.kanade.tachiyomi.ui.inicio.discovery

import android.content.Context
import app.inkverse.feature.home.discovery.HomeCatalogFormat
import app.inkverse.feature.home.discovery.HomeCatalogSearchProvider
import app.inkverse.feature.home.discovery.HomeCatalogSourceEntry
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
import eu.kanade.tachiyomi.animesource.model.AnimeFilterList
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.FonteAnimeCarregada
import eu.kanade.tachiyomi.ui.browse.anime.chamarFonte
import eu.kanade.tachiyomi.ui.browse.anime.sanitizarAnimes
import eu.kanade.tachiyomi.util.BuscaAnimePreferencias
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import mihon.app.di.appGraph

// INKVERSE pacote 216: adaptadores de anime pro catalogo
// unificado da descoberta. As fontes de anime instaladas
// entram no mesmo catalogo das de manga, com selo Anime e
// toque abrindo a ficha certa (AnimeDetailsRoute). Valem
// as mesmas regras da busca global de anime: fonte
// desativada nao entra, fonte 18+ so com "Incluir fontes
// 18+" ligado, e "Ocultar titulos que ja estao na
// biblioteca" esconde o ja salvo. A busca nao grava
// historico nem ultima fonte, entao o modo anonimo nao
// tem o que pausar aqui; lembrarAnime e so cache em
// memoria pra ficha abrir, igual a busca global.
// No maximo 4 fontes de anime ao mesmo tempo, igual a
// busca global, pra nao travar rede nem as fontes.

private const val RESULTADOS_POR_FONTE_ANIME = 30

class InstalledAnimeSourceHomeSearchProvider(
    private val context: Context,
    private val carregada: FonteAnimeCarregada,
    private val permissoes: Semaphore,
) : HomeCatalogSearchProvider {

    // Prefixo anime: nao colide com o id numerico da
    // fonte de manga no catalogo unificado.
    override val sourceKey: String = "anime:" + carregada.id

    override suspend fun search(
        query: String,
    ): List<HomeCatalogSourceEntry> = permissoes.withPermit {
        if (query.isBlank()) return@withPermit emptyList()
        // INKVERSE pacote 327: prazo de 20s nesta
        // fonte; estourou, a descoberta segue sem
        // ela em vez de esperar os 90s do
        // chamarFonte. A espera na fila das 4
        // vagas nao conta no prazo.
        val pagina = withTimeoutOrNull(20_000) {
            chamarFonte {
                withContext(Dispatchers.IO) {
                    val fonte = carregada.fonte
                    val filtros = try {
                        fonte.getFilterList()
                    } catch (e: Throwable) {
                        AnimeFilterList()
                    }
                    val uteis = AnimeFilterList(
                        filtros.filter {
                            it !is AnimeFilter.Header &&
                                it !is AnimeFilter.Separator
                        },
                    )
                    fonte.getSearchAnime(1, query, uteis)
                }
            }
        } ?: return@withPermit emptyList()
        var animes = sanitizarAnimes(pagina.animes)
            .take(RESULTADOS_POR_FONTE_ANIME)
        val ocultar = runCatching {
            context.applicationContext.appGraph
                .sourcePreferences.hideInLibraryItems.get()
        }.getOrDefault(false)
        if (ocultar && animes.isNotEmpty()) {
            val salvas = runCatching {
                AnimeBanco.urlsNaBiblioteca(
                    context,
                    carregada.id,
                    animes.map { it.url },
                )
            }.getOrDefault(emptySet())
            animes = animes.filter { it.url !in salvas }
        }
        animes.mapNotNull { anime ->
            val title = anime.title.trim()
            val contentId = anime.url.trim()
            if (title.isEmpty() || contentId.isEmpty()) {
                return@mapNotNull null
            }
            AnimeFontes.lembrarAnime(carregada.id, anime)
            HomeCatalogSourceEntry(
                sourceKey = sourceKey,
                contentId = contentId,
                title = title,
                subtitle = carregada.nome +
                    if (carregada.adulta) " \u2022 18+" else "",
                format = HomeCatalogFormat.ANIME,
                genreIds = anime.genre
                    ?.split(',')
                    ?.map { it.trim() }
                    ?.filter { it.isNotEmpty() }
                    ?.toSet()
                    .orEmpty(),
                coverUrl = anime.thumbnail_url,
            )
        }
    }
}

/** Fontes de anime instaladas, nas regras da busca global. */
class InstalledAnimeSourceHomeSearchProviderFactory(
    private val context: Context,
) {
    suspend fun create(): List<HomeCatalogSearchProvider> {
        AnimeFontes.carregar(context)
        val desativadas = context
            .getSharedPreferences(
                AnimeFontes.PREFS_ANIME,
                Context.MODE_PRIVATE,
            )
            .getStringSet("fontes_desativadas", emptySet())
            .orEmpty()
        val incluirAdultas =
            BuscaAnimePreferencias.incluirFontes18(context)
        val permissoes = Semaphore(4)
        return AnimeFontes.fontes.filter { carregada ->
            "fonte:" + carregada.id !in desativadas &&
                carregada.pacote !in desativadas &&
                (incluirAdultas || !carregada.adulta)
        }.sortedBy { it.nome.lowercase() }
            .map { carregada ->
                InstalledAnimeSourceHomeSearchProvider(
                    context = context,
                    carregada = carregada,
                    permissoes = permissoes,
                )
            }
    }
}
