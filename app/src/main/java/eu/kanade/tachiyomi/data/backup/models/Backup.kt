package eu.kanade.tachiyomi.data.backup.models

import kotlinx.serialization.Serializable
import kotlinx.serialization.protobuf.ProtoNumber

@Serializable
data class Backup(
    @ProtoNumber(1) val backupManga: List<BackupManga>,
    @ProtoNumber(2) var backupCategories: List<BackupCategory> = emptyList(),
    // @ProtoNumber(100) var backupBrokenSources, legacy source model with non-compliant proto number,
    @ProtoNumber(101) var backupSources: List<BackupSource> = emptyList(),
    @ProtoNumber(104) var backupPreferences: List<BackupPreference> = emptyList(),
    @ProtoNumber(105) var backupSourcePreferences: List<BackupSourcePreferences> = emptyList(),
    @ProtoNumber(106) var backupExtensionStores: List<BackupExtensionStore> = emptyList(),
    // INKVERSE: anime (campos novos; versao antiga ignora ao restaurar)
    @ProtoNumber(107) var backupAnime: List<BackupAnime> = emptyList(),
    @ProtoNumber(108) var backupAnimeRepositories: List<BackupAnimeRepository> = emptyList(),
    @ProtoNumber(109) var backupAnimePinnedSources: List<String> = emptyList(),
    @ProtoNumber(110) var backupAnimeLastUsedSource: Long? = null,
    // INKVERSE pacote 25: categorias de anime (campo novo; backup
    // antigo restaura sem categorias e versao antiga ignora).
    @ProtoNumber(111) var backupAnimeCategories: List<BackupAnimeCategory> = emptyList(),
    // INKVERSE pacote 71: pastas de anime (campo novo;
    // backup antigo restaura sem pastas).
    @ProtoNumber(112) var backupAnimeFolders: List<BackupAnimeFolder> = emptyList(),
    // INKVERSE pacote 197 (paridade manga x anime): backup
    // de anime completo. Campos novos; backup antigo
    // restaura sem eles e versao antiga ignora. Segredo
    // (token/chave) so em backupAnimePrivatePreferences,
    // que so e escrito com "configuracoes privadas"
    // ligado, igual ao manga.
    @ProtoNumber(113) var backupAnimeTrackers: List<BackupAnimeTracker> = emptyList(),
    @ProtoNumber(114) var backupAnimePreferences: List<BackupAnimeStorePreferences> = emptyList(),
    @ProtoNumber(115) var backupAnimePrivatePreferences: List<BackupAnimeStorePreferences> = emptyList(),
    @ProtoNumber(116) var backupAnimeDownloadQueue: List<BackupAnimeDownload> = emptyList(),
    // INKVERSE pacote 208 (paridade manga x anime):
    // backup do Navegar anime. Campos novos; backup
    // antigo restaura sem eles e versao antiga ignora.
    // Preferencia de fonte sensivel so no campo 120,
    // escrito com "configuracoes privadas" ligado.
    @ProtoNumber(117) var backupAnimeDisabledSources: List<String> = emptyList(),
    @ProtoNumber(118) var backupAnimeSavedSearches: List<BackupAnimeSavedSearch> = emptyList(),
    @ProtoNumber(119) var backupAnimeSourcePreferences: List<BackupAnimeStorePreferences> = emptyList(),
    @ProtoNumber(120) var backupAnimeSourcePrivatePreferences: List<BackupAnimeStorePreferences> = emptyList(),
    // INKVERSE: backup do AniZen/Aniyomi (so leitura; nunca escrevemos
    // nestes campos). Backup proprio nao os tem e restaura como antes.
    @ProtoNumber(501) var backupAniZenAnime: List<BackupAniZenAnime> = emptyList(),
    // Categorias de anime do AniZen/Aniyomi (campo 502 deles).
    @ProtoNumber(502) var backupAniZenCategories: List<BackupAniZenCategory> = emptyList(),
    @ProtoNumber(503) var backupAniZenSources: List<BackupAniZenSource> = emptyList(),
    @ProtoNumber(505) var backupAniZenStores: List<BackupAniZenStore> = emptyList(),
)
