package eu.kanade.tachiyomi.ui.reader.inkverse

import app.inkverse.feature.read.domain.ReadHistoryEntry
import app.inkverse.feature.read.domain.ReadHistoryPolicy
import tachiyomi.domain.chapter.model.Chapter

/** Adapts the existing persisted Chapter state to the INKVERSE history contract. */
fun Chapter.toInkverseReadHistory(lastReadAtMillis: Long? = null): ReadHistoryEntry? {
    if (id < 0L || mangaId < 0L) return null
    return ReadHistoryEntry(
        contentId = mangaId,
        chapterId = id,
        chapterTitle = name.ifBlank { "Capítulo" },
        pageNumber = ReadHistoryPolicy.toVisiblePageNumber(lastPageRead),
        lastReadAtMillis = lastReadAtMillis,
        completed = read,
    )
}
