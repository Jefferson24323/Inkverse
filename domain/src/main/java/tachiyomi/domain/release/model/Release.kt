package tachiyomi.domain.release.model

/**
 * Contains information about the latest release.
 */
data class Release(
    val version: String,
    val info: String,
    val releaseLink: String,
    val downloadLink: String,
    // INKVERSE (Etapa 10): metadados do GitHub Releases para a tela
    // mostrar origem, data, canal, tamanho e checksum antes de baixar.
    val publishedAt: String = "",
    val channel: String = "stable",
    val downloadSize: Long = 0,
    val sha256: String = "",
)
