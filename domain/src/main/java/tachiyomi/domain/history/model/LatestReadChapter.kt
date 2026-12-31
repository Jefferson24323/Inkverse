package tachiyomi.domain.history.model

import kotlin.time.Instant

/**
 * INKVERSE pacote 211: ultimo capitulo lido de uma obra da
 * biblioteca, vindo da consulta agregada do historico.
 * [readAt] e o horario real da ultima leitura (read_at);
 * [lastPageRead] e o indice base 0 salvo pelo leitor.
 */
data class LatestReadChapter(
    val mangaId: Long,
    val chapterId: Long,
    val chapterName: String,
    val chapterNumber: String?,
    val lastPageRead: Int,
    val read: Boolean,
    val readAt: Instant,
)
