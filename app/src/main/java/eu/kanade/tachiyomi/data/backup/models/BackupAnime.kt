package eu.kanade.tachiyomi.data.backup.models

import kotlinx.serialization.Serializable
import kotlinx.serialization.protobuf.ProtoNumber

// INKVERSE: anime no backup (biblioteca, episodios, historico,
// repositorios cadastrados e fontes fixadas). Campos novos no
// Backup: backup antigo (so manga) restaura sem erro e versao
// antiga do app ignora estes campos ao restaurar backup novo.

@Serializable
class BackupAnime(
    @ProtoNumber(1) var source: Long,
    @ProtoNumber(2) var url: String,
    @ProtoNumber(3) var title: String = "",
    @ProtoNumber(4) var thumbnailUrl: String? = null,
    @ProtoNumber(5) var author: String? = null,
    @ProtoNumber(6) var artist: String? = null,
    @ProtoNumber(7) var description: String? = null,
    @ProtoNumber(8) var genre: String? = null,
    @ProtoNumber(9) var status: Long = 0,
    @ProtoNumber(10) var favorite: Boolean = false,
    @ProtoNumber(11) var favoriteAt: Long? = null,
    @ProtoNumber(12) var lastUpdate: Long = 0,
    @ProtoNumber(13) var initialized: Boolean = false,
    @ProtoNumber(14) var episodes: List<BackupAnimeEpisode> = emptyList(),
    @ProtoNumber(15) var history: BackupAnimeHistory? = null,
    // INKVERSE pacote 25: nomes das categorias do anime. Nome, e
    // nao id: restaurando em outro aparelho, casa pelo nome.
    @ProtoNumber(16) var categories: List<String> = emptyList(),
    // INKVERSE pacote 71: capa personalizada por link e
    // nomes das pastas. Capa da galeria (arquivo local)
    // nao entra: nao existiria no outro aparelho.
    @ProtoNumber(17) var customThumbnailUrl: String? = null,
    @ProtoNumber(18) var folders: List<String> = emptyList(),
    // INKVERSE pacote 91: marcado pra assistir depois.
    // Campo novo; backup antigo restaura sem a lista.
    @ProtoNumber(19) var watchLater: Boolean = false,
    // INKVERSE pacote 94: anotacao livre do anime.
    // Campo novo; backup antigo restaura sem ela.
    @ProtoNumber(20) var note: String? = null,
)

@Serializable
class BackupAnimeEpisode(
    @ProtoNumber(1) var url: String,
    @ProtoNumber(2) var name: String = "",
    @ProtoNumber(3) var episodeNumber: Double = 0.0,
    @ProtoNumber(4) var scanlator: String? = null,
    @ProtoNumber(5) var summary: String? = null,
    @ProtoNumber(6) var previewUrl: String? = null,
    @ProtoNumber(7) var dateUpload: Long = 0,
    @ProtoNumber(8) var seen: Boolean = false,
    @ProtoNumber(9) var lastPositionMs: Long = 0,
    @ProtoNumber(10) var durationMs: Long = 0,
    @ProtoNumber(11) var lastSeenAt: Long? = null,
)

@Serializable
class BackupAnimeHistory(
    @ProtoNumber(1) var episodeUrl: String,
    @ProtoNumber(2) var positionMs: Long = 0,
    @ProtoNumber(3) var durationMs: Long = 0,
    @ProtoNumber(4) var watchedAt: Long = 0,
)

@Serializable
class BackupAnimeCategory(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var order: Long = 0,
    @ProtoNumber(3) var flags: Long = 0,
)

// INKVERSE pacote 71: pasta de anime no backup.
@Serializable
class BackupAnimeFolder(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var order: Long = 0,
    @ProtoNumber(3) var flags: Long = 0,
)

@Serializable
class BackupAnimeRepository(
    @ProtoNumber(1) var name: String = "",
    @ProtoNumber(2) var indexUrl: String = "",
)

// INKVERSE pacote 197: vinculo de tracker do anime
// (servico + fonte/url + id remoto + titulo). Sem
// token nem senha: login continua sendo do aparelho,
// igual ao vinculo de manga no backup.
@Serializable
class BackupAnimeTracker(
    @ProtoNumber(1) var service: String = "",
    @ProtoNumber(2) var source: Long = 0,
    @ProtoNumber(3) var url: String = "",
    @ProtoNumber(4) var remoteId: Long = 0,
    @ProtoNumber(5) var title: String = "",
)

// INKVERSE pacote 197: preferencias proprias do anime,
// do player e dos downloads, que vivem em arquivos de
// preferencias separados dos do manga e por isso nao
// entravam no backup de configuracoes. So arquivos da
// lista conhecida; cache nao entra.
@Serializable
class BackupAnimeStorePreferences(
    @ProtoNumber(1) var store: String = "",
    @ProtoNumber(2) var prefs: List<BackupPreference> = emptyList(),
)

// INKVERSE pacote 197: fila de downloads de anime
// pendente, so a identidade do episodio. Link do
// video e headers NAO vao no backup (podem ter cookie
// e expiram); ao restaurar, o servidor e resolvido de
// novo na fonte, igual ao baixar proximos.
@Serializable
class BackupAnimeDownload(
    @ProtoNumber(1) var source: Long = 0,
    @ProtoNumber(2) var animeUrl: String = "",
    @ProtoNumber(3) var animeTitle: String = "",
    @ProtoNumber(4) var cover: String? = null,
    @ProtoNumber(5) var episodeUrl: String = "",
    @ProtoNumber(6) var episodeName: String = "",
    @ProtoNumber(7) var episodeNumber: Double = 0.0,
    @ProtoNumber(8) var server: String = "",
    @ProtoNumber(9) var quality: Int? = null,
)

// INKVERSE pacote 208: busca salva do Feed de anime
// (fonte, nome, termo, modo e filtros), igual a busca
// salva do manga entra no backup. Restaurar soma as
// que ja estao no aparelho, sem duplicar pelo id.
@Serializable
class BackupAnimeSavedSearch(
    @ProtoNumber(1) var id: String = "",
    @ProtoNumber(2) var source: Long = 0,
    @ProtoNumber(3) var sourceName: String = "",
    @ProtoNumber(4) var packageName: String = "",
    @ProtoNumber(5) var name: String = "",
    @ProtoNumber(6) var query: String = "",
    @ProtoNumber(7) var mode: String = "",
    @ProtoNumber(8) var filtersJson: String = "",
)
