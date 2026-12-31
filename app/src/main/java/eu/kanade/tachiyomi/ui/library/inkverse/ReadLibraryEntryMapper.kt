package eu.kanade.tachiyomi.ui.library.inkverse

import app.inkverse.feature.read.ReadContentType
import app.inkverse.feature.read.domain.ReadContentClassifier
import app.inkverse.feature.read.domain.ReadContentTypeOverride
import app.inkverse.feature.read.domain.ReadLibraryEntry
import tachiyomi.domain.history.model.LatestReadChapter
import tachiyomi.domain.library.model.LibraryManga

/**
 * Adapts the existing Mihon library aggregate to the INKVERSE read-library domain.
 * INKVERSE pacote 211: resume identifiers come from the aggregated latest-read
 * chapter query (real history timestamp), never invented.
 */
fun LibraryManga.toInkverseReadLibraryEntry(
    manualContentType: ReadContentType? = null,
    ultimoCapitulo: LatestReadChapter? = null,
): ReadLibraryEntry = ReadLibraryEntry(
    contentId = id.coerceAtLeast(0L),
    title = manga.title.ifBlank { "Sem título" },
    contentType = ReadContentClassifier.classify(
        title = manga.title,
        genres = manga.genre.orEmpty(),
        manualOverride = manualContentType ?: ReadContentTypeOverride.read(manga.notes),
    ),
    totalChapters = totalChapters.coerceAtLeast(0L).coerceAtMost(Int.MAX_VALUE.toLong()).toInt(),
    readChapters = readCount.coerceAtLeast(0L).coerceAtMost(Int.MAX_VALUE.toLong()).toInt(),
    unreadChapters = unreadCount.coerceAtLeast(0L).coerceAtMost(Int.MAX_VALUE.toLong()).toInt(),
    lastReadAtMillis = ultimoCapitulo?.readAt?.toEpochMilliseconds()
        ?: lastRead?.toEpochMilliseconds(),
    lastChapterId = ultimoCapitulo?.chapterId,
    // lastPageRead e indice base 0; exibir soma 1. Sem
    // historico fica 0 (sem pagina salva).
    lastPageNumber = ultimoCapitulo?.let { it.lastPageRead.coerceAtLeast(0) + 1 } ?: 0,
)
