package eu.kanade.tachiyomi.data.backup.models

import kotlinx.serialization.Serializable
import kotlinx.serialization.protobuf.ProtoNumber

// INKVERSE: leitura de backup do AniZen/Aniyomi (.tachibk). O anime
// deles fica nos campos 501/503/505 do Backup, espelhando o modelo de
// manga (fonte, url, titulo, episodios no 16, favorito no 100,
// historico no 104). Formato publico AniZen/Aniyomi (Apache 2.0);
// aqui so declaramos o que o INKVERSE importa, incluindo as
// categorias de anime (campo 502 e lista por anime no 17, que
// guarda a posicao da categoria, nao o id). Tracking e
// preferencias do outro app ficam de fora de proposito.

@Serializable
class BackupAniZenAnime(
    @ProtoNumber(1) var source: Long,
    @ProtoNumber(2) var url: String,
    @ProtoNumber(3) var title: String = "",
    @ProtoNumber(4) var artist: String? = null,
    @ProtoNumber(5) var author: String? = null,
    @ProtoNumber(6) var description: String? = null,
    @ProtoNumber(7) var genre: List<String> = emptyList(),
    @ProtoNumber(8) var status: Int = 0,
    @ProtoNumber(9) var thumbnailUrl: String? = null,
    @ProtoNumber(13) var dateAdded: Long = 0,
    @ProtoNumber(16) var episodes: List<BackupAniZenEpisode> = emptyList(),
    @ProtoNumber(17) var categories: List<Long> = emptyList(),
    @ProtoNumber(100) var favorite: Boolean = true,
    @ProtoNumber(104) var history: List<BackupAniZenHistory> = emptyList(),
)

@Serializable
class BackupAniZenCategory(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var order: Long = 0,
    @ProtoNumber(3) var id: Long = 0,
    @ProtoNumber(100) var flags: Long = 0,
)

@Serializable
class BackupAniZenEpisode(
    @ProtoNumber(1) var url: String,
    @ProtoNumber(2) var name: String = "",
    @ProtoNumber(3) var scanlator: String? = null,
    @ProtoNumber(4) var seen: Boolean = false,
    @ProtoNumber(6) var lastSecondSeen: Long = 0,
    @ProtoNumber(8) var dateUpload: Long = 0,
    @ProtoNumber(9) var episodeNumber: Float = 0F,
)

@Serializable
class BackupAniZenHistory(
    @ProtoNumber(1) var url: String,
    @ProtoNumber(2) var lastRead: Long = 0,
)

@Serializable
class BackupAniZenSource(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var sourceId: Long = 0,
)

@Serializable
class BackupAniZenStore(
    @ProtoNumber(1) var indexUrl: String = "",
    @ProtoNumber(2) var name: String = "",
)

fun BackupAniZenAnime.toBackupAnime(
    categoriasPorOrdem: Map<Long, String> = emptyMap(),
): BackupAnime {
    val historico = history.maxByOrNull { it.lastRead }
    val posicaoHistorico = historico?.let { item ->
        episodes.firstOrNull { it.url == item.url }?.lastSecondSeen ?: 0
    } ?: 0
    return BackupAnime(
        source = source,
        url = url,
        title = title,
        thumbnailUrl = thumbnailUrl,
        author = author,
        artist = artist,
        description = description,
        genre = genre.joinToString(", ").ifBlank { null },
        status = status.toLong(),
        favorite = favorite,
        favoriteAt = dateAdded.takeIf { it > 0 },
        initialized = description != null,
        episodes = episodes.map { episodio ->
            BackupAnimeEpisode(
                url = episodio.url,
                name = episodio.name,
                episodeNumber = episodio.episodeNumber.toDouble(),
                scanlator = episodio.scanlator,
                dateUpload = episodio.dateUpload,
                seen = episodio.seen,
                // No AniZen a posicao salva e em segundos.
                lastPositionMs = episodio.lastSecondSeen.coerceAtLeast(0) * 1000,
            )
        },
        categories = categories.mapNotNull { categoriasPorOrdem[it] },
        history = historico?.let { item ->
            BackupAnimeHistory(
                episodeUrl = item.url,
                positionMs = posicaoHistorico.coerceAtLeast(0) * 1000,
                watchedAt = item.lastRead,
            )
        },
    )
}

fun BackupAniZenCategory.toBackupAnimeCategory(): BackupAnimeCategory {
    return BackupAnimeCategory(name = name, order = order, flags = flags)
}

fun BackupAniZenStore.toBackupAnimeRepository(): BackupAnimeRepository {
    return BackupAnimeRepository(name = name, indexUrl = indexUrl)
}
