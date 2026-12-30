package eu.kanade.tachiyomi.ui.inicio.discovery

import app.inkverse.feature.home.discovery.HomeCatalogAdapter
import app.inkverse.feature.home.discovery.HomeCatalogFormat
import app.inkverse.feature.home.discovery.HomeCatalogItem
import app.inkverse.feature.home.discovery.HomeCatalogSourceEntry
import app.inkverse.feature.read.ReadContentType
import app.inkverse.feature.read.domain.ReadContentClassifier
import app.inkverse.feature.read.domain.ReadContentTypeOverride
import tachiyomi.domain.library.model.LibraryManga

/**
 * Bridges the application's persisted manga library into the unified Home discovery model.
 * It deliberately adapts only records already present in the library; it does not claim to
 * fetch remote catalogue results or anime entries.
 */
object LibraryHomeCatalogAdapter {

    fun adapt(library: Iterable<LibraryManga>): List<HomeCatalogItem> =
        HomeCatalogAdapter.adapt(library.mapNotNull(::toSourceEntry))

    private fun toSourceEntry(item: LibraryManga): HomeCatalogSourceEntry? {
        val manga = item.manga
        if (manga.id <= 0L || manga.title.isBlank() || manga.source <= 0L) return null

        val contentType = ReadContentClassifier.classify(
            title = manga.title,
            genres = manga.genre.orEmpty(),
            manualOverride = ReadContentTypeOverride.read(manga.notes),
        )

        val format = when (contentType) {
            ReadContentType.MANGA -> HomeCatalogFormat.MANGA
            ReadContentType.MANHWA -> HomeCatalogFormat.MANHWA
            ReadContentType.MANHUA -> HomeCatalogFormat.MANHUA
            ReadContentType.COMIC -> HomeCatalogFormat.COMIC
        }

        return HomeCatalogSourceEntry(
            sourceKey = manga.source.toString(),
            contentId = manga.id.toString(),
            title = manga.title,
            subtitle = manga.author ?: manga.artist,
            format = format,
            genreIds = manga.genre.orEmpty().toSet(),
        )
    }
}
