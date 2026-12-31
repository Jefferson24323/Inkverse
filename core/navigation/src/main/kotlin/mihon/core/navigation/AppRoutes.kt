package mihon.core.navigation

import androidx.navigation3.runtime.NavKey
import kotlinx.serialization.Serializable

@Serializable
data object HomeRoute : NavKey

@Serializable
data class DeepLinkRoute(val query: String) : NavKey

@Serializable
data class WebViewRoute(
    val url: String,
    val initialTitle: String? = null,
    val sourceId: Long? = null,
    // INKVERSE pacote 200: fonte de anime separada da de
    // manga, pra WebView usar os cabecalhos/UA da fonte
    // de anime sem confundir com id de manga igual.
    val animeSourceId: Long? = null,
) : NavKey

@Serializable
data class MangaNotesRoute(val mangaId: Long) : NavKey

@Serializable
data class MangaRoute(
    val mangaId: Long,
    val fromSource: Boolean = false,
) : NavKey

@Serializable
data class TrackInfoDialogRoute(
    val mangaId: Long,
    val mangaTitle: String,
    val sourceId: Long,
) : NavKey

@Serializable
data class GlobalSearchRoute(
    val searchQuery: String = "",
    val extensionFilter: String? = null,
) : NavKey

@Serializable
data object UpcomingRoute : NavKey

@Serializable
data class BrowseSourceRoute(
    val sourceId: Long,
    val listingQuery: String?,
) : NavKey

// INKVERSE etapa 37: detalhes individuais da descoberta.
@Serializable
data class DiscoveryMangaDetailsRoute(
    val sourceId: Long,
    val mangaUrl: String,
    val title: String,
) : NavKey

// INKVERSE fase 2b: fonte de anime aberta e detalhes do anime.
// Pacote 201: buscaInicial abre a fonte ja buscando o termo
// (Abrir fonte da busca global/unificada, igual ao
// listingQuery do manga); generoInicial marca que o termo
// e um genero tocado nos detalhes, pra fonte aplicar o
// filtro de genero dela quando tiver um, igual ao manga.
@Serializable
data class AnimeSourceRoute(
    val sourceId: Long,
    val recentes: Boolean = false,
    val buscaInicial: String? = null,
    val generoInicial: Boolean = false,
) : NavKey

// INKVERSE pacote 163: busca global de anime em tela propria,
// igual a busca global de manga (GlobalSearchRoute). Antes ela
// abria embutida na aba Fontes, embaixo do cabecalho do Navegar,
// e tocar num anime da temporada empilhava essa segunda lupa.
@Serializable
data class AnimeGlobalSearchRoute(
    val searchQuery: String = "",
) : NavKey

// INKVERSE pacote 171 (item 59 do PDF): busca unica
// manga+anime, a mesma lupa ampliada. midia: -1 todos,
// 0 so mangas, 1 so animes (filtro inicial da tela).
@Serializable
data class BuscaUnificadaRoute(
    val searchQuery: String = "",
    val midia: Int = -1,
) : NavKey

@Serializable
data class AnimeDetailsRoute(
    val sourceId: Long,
    val animeUrl: String,
) : NavKey

// INKVERSE: fila e episodios baixados de anime (offline).
@Serializable
data object AnimeDownloadsRoute : NavKey

// INKVERSE pacote 230 (Etapa 5): Minhas listas do Play,
// listas e acompanhamento locais por tipo.
@Serializable
data object MinhasListasPlayRoute : NavKey

// INKVERSE: configurações de uma fonte de anime (engrenagem em
// Fontes e Extensões). Pacote, nome e site acompanham pra tela
// funcionar mesmo quando a extensão não oferece configurações
// próprias ou nem carregou (auditoria 54).
@Serializable
data class AnimeSourcePreferencesRoute(
    val sourceId: Long,
    val pacote: String? = null,
    val nome: String? = null,
    val siteUrl: String? = null,
) : NavKey

@Serializable
data class ExtensionDetailsRoute(val pkgName: String) : NavKey

// INKVERSE pacote 200: detalhes da extensao de anime,
// igual aos detalhes da extensao de manga. Os dados do
// catalogo acompanham pra tela funcionar mesmo quando a
// extensao nao esta em nenhuma loja cadastrada.
@Serializable
data class AnimeExtensionDetailsRoute(
    val pacote: String,
    val nome: String? = null,
    val siteUrl: String? = null,
    val repositorio: String? = null,
    val idioma: String? = null,
    val versaoCatalogo: String? = null,
    val iconeUrl: String? = null,
    val adulta: Boolean = false,
) : NavKey

@Serializable
data object ExtensionFilterRoute : NavKey

@Serializable
data class MigrateMangaRoute(val sourceId: Long) : NavKey

@Serializable
data class MigrateSearchRoute(val mangaId: Long) : NavKey

@Serializable
data class MigrateSourceSearchRoute(
    val currentMangaId: Long,
    val sourceId: Long,
    val query: String?,
) : NavKey

@Serializable
data class MigrationConfigRoute(val mangaIds: List<Long>) : NavKey {
    constructor(mangaId: Long) : this(listOf(mangaId))
}

@Serializable
data class MigrationListRoute(
    val mangaIds: List<Long>,
    val extraSearchQuery: String?,
) : NavKey

@Serializable
data object SourcesFilterRoute : NavKey

@Serializable
data class SourcePreferencesRoute(val sourceId: Long) : NavKey

@Serializable
data object CategoryRoute : NavKey

@Serializable
data object DownloadQueueRoute : NavKey

@Serializable
data class NewUpdateRoute(
    val versionName: String,
    val changelogInfo: String,
    val releaseLink: String,
    val downloadLink: String,
    val publishedAt: String = "",
    val channel: String = "stable",
    val downloadSize: Long = 0,
    val sha256: String = "",
) : NavKey

@Serializable
data object OnboardingRoute : NavKey

@Serializable
data object StatsRoute : NavKey

@Serializable
data object SupportUsRoute : NavKey

@Serializable
data object AboutRoute : NavKey

// INKVERSE pacote 242 (Etapa 10): historico de versoes
// dentro do app, com notas, sem sair pro navegador.
@Serializable
data object HistoricoVersoesRoute : NavKey

@Serializable
data object AppLanguageRoute : NavKey

@Serializable
data object BackupSchemaRoute : NavKey {
    const val TITLE = "Backup file schema"
}

@Serializable
data object ClearDatabaseRoute : NavKey

@Serializable
data object CreateBackupRoute : NavKey

@Serializable
data object DebugInfoRoute : NavKey

// INKVERSE pacote 81: tela de diagnostico (item 43 do PDF
// de sugestoes), em Configuracoes -> Avancado.
@Serializable
data object DiagnosticoRoute : NavKey

@Serializable
data object ExtensionStoresRoute : NavKey

// INKVERSE pacote 199: lojas de extensoes de anime
// nas Configuracoes, igual as do manga.
@Serializable
data object AnimeExtensionStoresRoute : NavKey

@Serializable
data object OpenSourceLicensesRoute : NavKey

@Serializable
data class RestoreBackupRoute(val uri: String) : NavKey

@Serializable
data object SettingsSearchRoute : NavKey

@Serializable
data object WorkerInfoRoute : NavKey {
    const val TITLE = "Worker info"
}
