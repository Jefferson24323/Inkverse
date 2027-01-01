package tachiyomi.data.source

import androidx.paging.PagingState
import eu.kanade.tachiyomi.source.Source
import eu.kanade.tachiyomi.source.model.FilterList
import eu.kanade.tachiyomi.source.model.MangasPage
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
import mihon.domain.manga.model.toDomainManga
import tachiyomi.domain.manga.interactor.NetworkToLocalManga
import tachiyomi.domain.manga.model.Manga
import tachiyomi.domain.source.repository.SourcePagingSource

class SourceSearchPagingSource(
    source: suspend () -> Source,
    private val query: String,
    private val filters: FilterList,
    networkToLocalManga: NetworkToLocalManga,
    hideInLibraryItems: Boolean = false,
) : BaseSourcePagingSource(
    source,
    networkToLocalManga,
    hideInLibraryItems,
) {
    override suspend fun requestNextPage(source: Source, currentPage: Int): MangasPage {
        return source.getSearchManga(currentPage, query, filters)
    }
}

class SourcePopularPagingSource(
    source: suspend () -> Source,
    networkToLocalManga: NetworkToLocalManga,
    hideInLibraryItems: Boolean = false,
) : BaseSourcePagingSource(
    source,
    networkToLocalManga,
    hideInLibraryItems,
) {
    override suspend fun requestNextPage(source: Source, currentPage: Int): MangasPage {
        return source.getPopularManga(currentPage)
    }
}

class SourceLatestPagingSource(
    source: suspend () -> Source,
    networkToLocalManga: NetworkToLocalManga,
    hideInLibraryItems: Boolean = false,
) : BaseSourcePagingSource(
    source,
    networkToLocalManga,
    hideInLibraryItems,
) {
    override suspend fun requestNextPage(source: Source, currentPage: Int): MangasPage {
        return source.getLatestUpdates(currentPage)
    }
}

abstract class BaseSourcePagingSource(
    private val source: suspend () -> Source,
    private val networkToLocalManga: NetworkToLocalManga,
    private val hideInLibraryItems: Boolean = false,
) : SourcePagingSource() {

    private val seenManga = hashSetOf<String>()

    abstract suspend fun requestNextPage(source: Source, currentPage: Int): MangasPage

    override suspend fun load(params: LoadParams<Long>): LoadResult<Long, Manga> {
        val page = params.key ?: 1

        return try {
            val source = source()
            // INKVERSE pacote 265: com ocultar ligado,
            // pagina inteira ja favorita nao vira tela
            // vazia: busca as proximas paginas dentro
            // deste carregamento ate achar titulo fora
            // da biblioteca, com teto de paginas
            // seguidas e respeitando o fim da fonte.
            val visiveis = mutableListOf<Manga>()
            var paginaAtual = page
            var temProxima = true
            var primeira = true
            while (temProxima &&
                paginaAtual - page < MAX_PAGINAS_OCULTAS
            ) {
                // INKVERSE pacote 269: prazo por pagina,
                // igual ao chamarFonte do anime. Fonte
                // travada fora da rede vira erro com
                // tentar de novo, nao carregando eterno.
                val mangasPage = try {
                    withTimeout(TIMEOUT_FONTE_MS) {
                        withContext(Dispatchers.IO) {
                            requestNextPage(source, paginaAtual.toInt())
                        }
                    }
                } catch (e: TimeoutCancellationException) {
                    throw java.util.concurrent.TimeoutException(
                        "A fonte demorou demais pra responder. " +
                            "Tente de novo.",
                    )
                }
                if (mangasPage.mangas.isEmpty()) {
                    if (primeira) throw NoResultsException()
                    temProxima = false
                    break
                }
                primeira = false
                val manga = mangasPage.mangas
                    .map { it.toDomainManga(source.id) }
                    .filter { seenManga.add(it.url) }
                    .let { networkToLocalManga(it) }
                // INKVERSE pacote 269: pagina sem titulo
                // novo e fonte repetindo a mesma pagina
                // com hasNextPage verdadeiro; sem parar
                // aqui, o Paging pede pagina vazia sem
                // fim e a tela fica carregando.
                if (manga.isEmpty()) {
                    temProxima = false
                    break
                }
                visiveis += if (hideInLibraryItems) {
                    manga.filter { !it.favorite }
                } else {
                    manga
                }
                temProxima = mangasPage.hasNextPage
                if (visiveis.isNotEmpty() || !temProxima ||
                    paginaAtual - page + 1 >= MAX_PAGINAS_OCULTAS
                ) {
                    break
                }
                paginaAtual++
            }

            LoadResult.Page(
                data = visiveis,
                prevKey = null,
                nextKey = if (temProxima) paginaAtual + 1 else null,
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            LoadResult.Error(e)
        }
    }

    override fun getRefreshKey(state: PagingState<Long, Manga>): Long? {
        return state.anchorPosition?.let { anchorPosition ->
            val anchorPage = state.closestPageToPosition(anchorPosition)
            anchorPage?.prevKey ?: anchorPage?.nextKey
        }
    }
}

class NoResultsException : Exception()

// INKVERSE pacote 265: teto de paginas seguidas
// atras de titulo fora da biblioteca por
// carregamento, igual ao lado anime.
private const val MAX_PAGINAS_OCULTAS = 10L

// INKVERSE pacote 269: prazo de uma pagina da
// fonte, igual aos 90s do chamarFonte do anime.
private const val TIMEOUT_FONTE_MS = 90_000L
