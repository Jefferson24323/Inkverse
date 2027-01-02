package eu.kanade.tachiyomi.ui.inicio.discovery

import app.inkverse.feature.home.discovery.HomeCatalogFormat
import app.inkverse.feature.home.discovery.HomeCatalogSearchProvider
import app.inkverse.feature.home.discovery.HomeCatalogSourceEntry
import app.inkverse.feature.read.ReadContentType
import app.inkverse.feature.read.domain.ReadContentClassifier
import eu.kanade.tachiyomi.source.online.HttpSource
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import tachiyomi.domain.source.service.SourceManager

/** Searches one installed online catalogue source and adapts its results to Home discovery. */
class InstalledSourceHomeSearchProvider(
    private val source: HttpSource,
) : HomeCatalogSearchProvider {

    override val sourceKey: String = source.id.toString()

    override suspend fun search(query: String): List<HomeCatalogSourceEntry> = withContext(Dispatchers.IO) {
        if (query.isBlank()) return@withContext emptyList()

        // INKVERSE pacote 269: prazo na fonte da
        // descoberta; estourou, a secao segue sem
        // esta fonte em vez de ficar carregando.
        // Pacote 327: 20s nesta busca rapida do
        // Inicio; a busca global segue achando a
        // fonte lenta com o prazo maior dela.
        val pagina = withTimeoutOrNull(20_000) {
            source.getSearchManga(1, query, source.getFilterList())
        } ?: return@withContext emptyList()
        pagina.mangas.take(30).mapNotNull { manga ->
            val title = manga.title.trim()
            val contentId = manga.url.trim()
            if (title.isEmpty() || contentId.isEmpty()) return@mapNotNull null

            val genres = manga.genres.ifEmpty { manga.genre?.split(',').orEmpty() }
            val contentType = ReadContentClassifier.classify(
                title = title,
                genres = genres,
            )
            val format = when (contentType) {
                ReadContentType.MANGA -> HomeCatalogFormat.MANGA
                ReadContentType.MANHWA -> HomeCatalogFormat.MANHWA
                ReadContentType.MANHUA -> HomeCatalogFormat.MANHUA
                ReadContentType.COMIC -> HomeCatalogFormat.COMIC
            }

            HomeCatalogSourceEntry(
                sourceKey = sourceKey,
                contentId = contentId,
                title = title,
                subtitle = manga.author ?: manga.artist,
                format = format,
                genreIds = genres.toSet(),
                coverUrl = manga.thumbnail_url,
            )
        }
    }
}

/** Builds providers only from online sources currently loaded by the application's SourceManager. */
class InstalledSourceHomeSearchProviderFactory(
    private val sourceManager: SourceManager,
) {
    suspend fun create(): List<HomeCatalogSearchProvider> = sourceManager.getOnlineSources()
        .sortedBy { it.name.lowercase() }
        .map(::InstalledSourceHomeSearchProvider)
}
