package eu.kanade.tachiyomi.ui.library.inkverse

import app.inkverse.feature.read.ReadContentType
import app.inkverse.feature.read.domain.ReadContentClassifier
import app.inkverse.feature.read.domain.ReadContentTypeOverride
import app.inkverse.feature.read.domain.ReadLibraryEntry
import tachiyomi.domain.library.model.LibraryManga

/**
 * Adapts the existing Mihon library aggregate to the INKVERSE read-library domain.
 * Page/chapter resume identifiers are intentionally left empty: LibraryManga does not
 * contain that information and it must come from the reader-history repository.
 */
fun LibraryManga.toInkverseReadLibraryEntry(
    manualContentType: ReadContentType? = null,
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
    lastReadAtMillis = lastRead?.toEpochMilliseconds(),
    lastChapterId = null,
    lastPageNumber = 0,
)
