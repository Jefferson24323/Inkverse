package app.inkverse.feature.home.discovery

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.async
import kotlinx.coroutines.supervisorScope
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.sync.withPermit
import java.util.Locale

/** Content families supported by the unified INKVERSE discovery experience. */
public enum class HomeCatalogFormat {
    ALL,
    MANGA,
    MANHWA,
    MANHUA,
    COMIC,
    ANIME,
}

/** Searchable catalogue metadata supplied by a feature-specific repository adapter. */
public data class HomeCatalogItem(
    val id: String,
    val title: String,
    val subtitle: String? = null,
    val format: HomeCatalogFormat,
    val genreIds: Set<String> = emptySet(),
    val coverUrl: String? = null,
) {
    init {
        require(id.isNotBlank()) { "id must not be blank" }
        require(title.isNotBlank()) { "title must not be blank" }
    }
}

/** User-selected discovery constraints. Genre IDs are provider-neutral identifiers. */
public data class HomeDiscoveryFilter(
    val query: String = "",
    val format: HomeCatalogFormat = HomeCatalogFormat.ALL,
    val genreIds: Set<String> = emptySet(),
)

/** Pure filtering policy; it never guesses a content format or creates catalogue entries. */
public object HomeDiscoveryPolicy {
    public const val MAX_QUERY_LENGTH: Int = 120

    public fun normalize(filter: HomeDiscoveryFilter): HomeDiscoveryFilter = HomeDiscoveryFilter(
        query = filter.query.trim().take(MAX_QUERY_LENGTH),
        format = filter.format,
        genreIds = filter.genreIds
            .asSequence()
            .map(String::trim)
            .filter(String::isNotEmpty)
            .map { it.lowercase(Locale.ROOT) }
            .toSet(),
    )

    public fun filter(
        items: Iterable<HomeCatalogItem>,
        filter: HomeDiscoveryFilter,
    ): List<HomeCatalogItem> {
        val normalized = normalize(filter)
        val query = normalized.query.lowercase(Locale.ROOT)

        return items.filter { item ->
            val matchesFormat = normalized.format == HomeCatalogFormat.ALL ||
                item.format == normalized.format
            val itemGenres = item.genreIds.mapTo(mutableSetOf()) { it.lowercase(Locale.ROOT) }
            val matchesGenres = normalized.genreIds.isEmpty() || normalized.genreIds.all(itemGenres::contains)
            val searchableText = listOfNotNull(item.title, item.subtitle)
                .joinToString(" ")
                .lowercase(Locale.ROOT)
            val matchesQuery = query.isEmpty() || query in searchableText

            matchesFormat && matchesGenres && matchesQuery
        }
    }

    /**
     * Filters and ranks catalogue entries for a user-facing search.
     * Exact title matches come first, followed by title prefixes, title contains,
     * and subtitle contains. Equal scores retain the original catalogue order.
     */
    public fun search(
        items: Iterable<HomeCatalogItem>,
        filter: HomeDiscoveryFilter,
    ): List<HomeCatalogItem> {
        val normalized = normalize(filter)
        val query = normalized.query.lowercase(Locale.ROOT)
        val filtered = filter(items, normalized)
        if (query.isEmpty()) return filtered

        fun score(item: HomeCatalogItem): Int {
            val title = item.title.lowercase(Locale.ROOT)
            val subtitle = item.subtitle.orEmpty().lowercase(Locale.ROOT)
            return when {
                title == query -> 0
                title.startsWith(query) -> 1
                query in title -> 2
                query in subtitle -> 3
                else -> 4
            }
        }

        return filtered.withIndex()
            .sortedWith(compareBy<IndexedValue<HomeCatalogItem>> { score(it.value) }.thenBy { it.index })
            .map { it.value }
    }
}

/** Explicit source record used at repository boundaries before entering unified discovery. */
public data class HomeCatalogSourceEntry(
    val sourceKey: String,
    val contentId: String,
    val title: String,
    val subtitle: String? = null,
    val format: HomeCatalogFormat,
    val genreIds: Set<String> = emptySet(),
    val coverUrl: String? = null,
) {
    init {
        require(sourceKey.isNotBlank()) { "sourceKey must not be blank" }
        require(contentId.isNotBlank()) { "contentId must not be blank" }
        require(title.isNotBlank()) { "title must not be blank" }
        require(format != HomeCatalogFormat.ALL) { "ALL is a filter, not a content format" }
    }
}

/** Converts provider records into stable, provider-qualified discovery entries. */
public object HomeCatalogAdapter {
    public fun adapt(entries: Iterable<HomeCatalogSourceEntry>): List<HomeCatalogItem> =
        entries.map { entry ->
            HomeCatalogItem(
                id = "${entry.sourceKey.trim()}:${entry.contentId.trim()}",
                title = entry.title.trim(),
                subtitle = entry.subtitle?.trim()?.takeIf(String::isNotEmpty),
                format = entry.format,
                genreIds = entry.genreIds
                    .asSequence()
                    .map(String::trim)
                    .filter(String::isNotEmpty)
                    .map { it.lowercase(Locale.ROOT) }
                    .toSet(),
                coverUrl = entry.coverUrl?.trim()?.takeIf(String::isNotEmpty),
            )
        }

    /** Keeps the first occurrence of each source-qualified ID and preserves source order. */
    public fun merge(vararg catalogues: Iterable<HomeCatalogItem>): List<HomeCatalogItem> {
        val seen = mutableSetOf<String>()
        return catalogues.asSequence()
            .flatten()
            .filter { seen.add(it.id.trim().lowercase(Locale.ROOT)) }
            .toList()
    }
}

/** A catalogue provider that can execute one independent search request. */
public interface HomeCatalogSearchProvider {
    public val sourceKey: String

    public suspend fun search(query: String): List<HomeCatalogSourceEntry>
}

/** Result of one provider request; failures are isolated from other providers. */
public data class HomeCatalogProviderResult(
    val sourceKey: String,
    val items: List<HomeCatalogItem>,
    val errorMessage: String? = null,
) {
    public val succeeded: Boolean get() = errorMessage == null
}

/** Aggregated result for a multi-provider discovery request. */
public data class HomeCatalogSearchResult(
    val items: List<HomeCatalogItem>,
    val providerResults: List<HomeCatalogProviderResult>,
) {
    public val successfulSourceCount: Int get() = providerResults.count(HomeCatalogProviderResult::succeeded)
    public val failedSourceCount: Int get() = providerResults.size - successfulSourceCount
}

/**
 * Runs enabled providers concurrently. A failing provider does not cancel other searches;
 * results are merged in provider order and source-qualified IDs prevent cross-source collisions.
 */
public class HomeCatalogSearchCoordinator {
    // INKVERSE pacote 327: onProgress recebe o
    // resultado parcial a cada fonte que responde,
    // pra tela mostrar sem esperar todas; no
    // maximo 8 fontes ao mesmo tempo no total,
    // em vez de disparar todas de uma vez.
    public suspend fun search(
        query: String,
        providers: List<HomeCatalogSearchProvider>,
        onProgress: (HomeCatalogSearchResult, Int) -> Unit = { _, _ -> },
    ): HomeCatalogSearchResult = supervisorScope {
        val normalizedQuery = query.trim().take(HomeDiscoveryPolicy.MAX_QUERY_LENGTH)
        val permissoes = Semaphore(MAX_FONTES_AO_MESMO_TEMPO)
        val concluidos = mutableListOf<HomeCatalogProviderResult>()
        val trava = Mutex()
        val requests = providers.map { provider ->
            async {
                val resultado = permissoes.withPermit {
                    try {
                        val items = HomeCatalogAdapter.adapt(provider.search(normalizedQuery))
                        HomeCatalogProviderResult(provider.sourceKey, items)
                    } catch (exception: CancellationException) {
                        throw exception
                    } catch (exception: Exception) {
                        HomeCatalogProviderResult(
                            sourceKey = provider.sourceKey,
                            items = emptyList(),
                            errorMessage = exception.message?.takeIf(String::isNotBlank)
                                ?: "Falha ao consultar a fonte",
                        )
                    }
                }
                trava.withLock {
                    concluidos += resultado
                    onProgress(
                        HomeCatalogSearchResult(
                            items = HomeCatalogAdapter.merge(
                                *concluidos.map(HomeCatalogProviderResult::items).toTypedArray(),
                            ),
                            providerResults = concluidos.toList(),
                        ),
                        providers.size,
                    )
                }
                resultado
            }
        }
        val providerResults = requests.map { it.await() }
        HomeCatalogSearchResult(
            items = HomeCatalogAdapter.merge(*providerResults.map(HomeCatalogProviderResult::items).toTypedArray()),
            providerResults = providerResults,
        )
    }

    private companion object {
        const val MAX_FONTES_AO_MESMO_TEMPO = 8
    }
}
