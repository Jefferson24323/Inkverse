package eu.kanade.tachiyomi.ui.library

import tachiyomi.domain.history.model.LatestReadChapter
import tachiyomi.domain.library.model.LibraryManga

data class LibraryItem(
    val libraryManga: LibraryManga,
    val downloadCount: Int,
    val unreadCount: Long,
    val isLocal: Boolean,
    val sourceName: String,
    val sourceLanguage: String,
    val badges: Badges,
    // INKVERSE pacote 211: ultimo capitulo lido (nome,
    // pagina e horario real) pra biblioteca mostrar e
    // retomar de onde parou. Null sem historico.
    val ultimoCapitulo: LatestReadChapter? = null,
) {
    val id: Long = libraryManga.id

    data class Badges(
        val downloadCount: Int,
        val unreadCount: Long,
        val isLocal: Boolean,
        val sourceLanguage: String,
    )
}
