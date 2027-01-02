package eu.kanade.tachiyomi.ui.browse.extension

import android.content.Context
import androidx.compose.runtime.Immutable
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dev.icerock.moko.resources.StringResource
import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesIntoMap
import dev.zacsweers.metro.Inject
import dev.zacsweers.metro.binding
import dev.zacsweers.metrox.viewmodel.ViewModelKey
import eu.kanade.domain.base.BasePreferences
import eu.kanade.domain.extension.interactor.GetExtensionsByType
import eu.kanade.domain.source.service.SourcePreferences
import eu.kanade.tachiyomi.extension.ExtensionManager
import eu.kanade.tachiyomi.extension.model.Extension
import eu.kanade.tachiyomi.extension.model.InstallStep
import eu.kanade.tachiyomi.extension.util.ExtensionInstallFailure
import eu.kanade.tachiyomi.source.online.HttpSource
import eu.kanade.tachiyomi.util.system.LocaleHelper
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.WhileSubscribed
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.debounce
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onCompletion
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.takeWhile
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import mihon.domain.extension.model.ContentWarning
import tachiyomi.i18n.MR
import java.text.Normalizer
import kotlin.time.Duration
import kotlin.time.Duration.Companion.seconds

@Inject
@ViewModelKey
@ContributesIntoMap(AppScope::class, binding = binding<ViewModel>())
class ExtensionsViewModel(
    private val preferences: SourcePreferences,
    basePreferences: BasePreferences,
    private val extensionManager: ExtensionManager,
    private val getExtensions: GetExtensionsByType,
    private val context: Context,
) : ViewModel() {

    private val currentDownloads = MutableStateFlow<Map<String, InstallStep>>(hashMapOf())

    // Public so BrowseTab's search bar can observe it without subscribing to the whole state.
    val searchQuery: StateFlow<String?>
        field = MutableStateFlow(null)

    // Public so the tab badge can observe it without subscribing to the whole state.
    val updatesCount = preferences.extensionUpdatesCount.changes()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5.seconds), 0)

    private val isRefreshing = MutableStateFlow(false)

    // INKVERSE pacote 349: estado por loja + pacote,
    // pra copia de outra loja nao mostrar Pendente
    // junto. A instalada acha a atualizacao dela pelo
    // pacote, qualquer que seja a loja escolhida.
    private fun chaveDownload(extension: Extension): String {
        return when (extension) {
            is Extension.Available ->
                extension.store.indexUrl + "|" + extension.pkgName
            is Extension.Installed ->
                (extension.store?.indexUrl ?: "") + "|" + extension.pkgName
        }
    }

    private fun extensionMapper(map: Map<String, InstallStep>): (Extension) -> ExtensionUiModel.Item = {
        val passo = map[chaveDownload(it)] ?: if (it is Extension.Installed) {
            map.entries.firstOrNull { entrada ->
                entrada.key.endsWith("|" + it.pkgName)
            }?.value
        } else {
            null
        }
        ExtensionUiModel.Item(it, passo ?: InstallStep.Idle)
    }

    @Suppress("LocalVariableName")
    private val items = combine(
        searchQuery
            // No query is the common case on every open, so don't delay it
            .debounce { if (it.isNullOrEmpty()) Duration.ZERO else 0.25.seconds }
            .map { (it ?: "") to searchQueryPredicate(it ?: "") },
        currentDownloads,
        getExtensions.subscribe(),
    ) { consultaEPredicado, downloads, extensions ->
        val (consulta, predicate) = consultaEPredicado
        // INKVERSE pacote 263: buscando, o catalogo
        // inteiro entra, inclusive o escondido por
        // idioma/18+; sem busca, lista como antes.
        val buscando = consulta.isNotBlank()
        val (_updates, _loaded, _available, _notLoaded) = extensions
        val grupos = buildMap {
            val updates = _updates.filter(predicate).map(extensionMapper(downloads))
            if (updates.isNotEmpty()) {
                put(ExtensionUiModel.Header.Resource(MR.strings.ext_updates_pending), updates)
            }

            val notLoaded = _notLoaded.filter(predicate).map(extensionMapper(downloads))
            if (notLoaded.isNotEmpty()) {
                put(ExtensionUiModel.Header.Resource(MR.strings.ext_not_loaded), notLoaded)
            }

            val loaded = _loaded.filter(predicate).map(extensionMapper(downloads))
            if (loaded.isNotEmpty()) {
                put(ExtensionUiModel.Header.Resource(MR.strings.ext_installed), loaded)
            }

            val catalogo = if (buscando) {
                (_available + extensions.hiddenAvailable)
                    .distinctBy { it.store.indexUrl + "|" + it.pkgName }
            } else {
                _available
            }
            val languagesWithExtensions = catalogo
                .filter(predicate)
                .groupBy { it.lang }
                .toSortedMap(LocaleHelper.comparator)
                .map { (lang, exts) ->
                    ExtensionUiModel.Header.Text(lang, LocaleHelper.getSourceDisplayName(lang, context)) to
                        exts.map(extensionMapper(downloads))
                }
            if (languagesWithExtensions.isNotEmpty()) {
                putAll(languagesWithExtensions)
            }
        }
        Triple(
            grupos,
            // Buscando, o escondido aparece no resultado;
            // o aviso do pacote 250 so sem busca.
            (if (buscando) 0 else extensions.hiddenByLanguage) to
                extensions.hiddenLanguages,
            if (buscando) 0 else extensions.hiddenByContentWarning,
        ) to (extensions.catalogoTotal == 0)
    }
        .flowOn(Dispatchers.Default)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5.seconds), null)

    val state: StateFlow<State> = combine(
        items,
        searchQuery,
        isRefreshing,
        preferences.extensionUpdatesCount.changes(),
        combine(
            basePreferences.extensionInstaller.changes(),
            extensionManager.installFailure,
            ::Pair,
        ),
    ) { items, searchQuery, isRefreshing, updates, instaladorEErro ->
        State(
            isLoading = items == null,
            isRefreshing = isRefreshing,
            items = items?.first?.first.orEmpty(),
            updates = updates,
            installer = instaladorEErro.first,
            searchQuery = searchQuery,
            hiddenByLanguage = items?.first?.second?.first ?: 0,
            hiddenLanguages = items?.first?.second?.second.orEmpty(),
            hiddenByContentWarning = items?.first?.third ?: 0,
            semCatalogo = items?.second ?: false,
            erroInstalacao = instaladorEErro.second,
        )
    }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5.seconds), State())

    init {

        viewModelScope.launch(Dispatchers.IO) { findAvailableExtensions() }
    }

    // INKVERSE pacote 263: sem acento nem caixa, e
    // espaco nao importa ("manga livre" acha
    // "MangaLivre"). Casa nome, pacote, idioma, loja
    // e fonte, instalada e catalogo.
    private fun normalizarBuscaExtensao(texto: String): String {
        val semAcento = Normalizer.normalize(texto, Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
        return semAcento.lowercase()
    }

    private fun combinaBuscaExtensao(
        campo: String,
        consulta: String,
    ): Boolean {
        val campoNormal = normalizarBuscaExtensao(campo)
        if (campoNormal.contains(consulta)) return true
        val campoJunto = campoNormal.replace(Regex("[^a-z0-9]"), "")
        val consultaJunta = consulta.replace(Regex("[^a-z0-9]"), "")
        return consultaJunta.isNotEmpty() &&
            campoJunto.contains(consultaJunta)
    }

    fun searchQueryPredicate(query: String): (Extension) -> Boolean {
        val subqueries = query.split(",")
            .map { normalizarBuscaExtensao(it.trim()) }
            .filterNot { it.isBlank() }

        if (subqueries.isEmpty()) return { true }

        return { extension ->
            subqueries.any { subquery ->
                if (combinaBuscaExtensao(extension.name, subquery)) {
                    return@any true
                }
                if (combinaBuscaExtensao(extension.pkgName, subquery)) {
                    return@any true
                }
                if (combinaBuscaExtensao(extension.lang.orEmpty(), subquery)) {
                    return@any true
                }
                val loja = when (extension) {
                    is Extension.Available -> extension.store
                    is Extension.Installed -> extension.store
                }
                if (loja != null &&
                    (
                        combinaBuscaExtensao(loja.name, subquery) ||
                            combinaBuscaExtensao(loja.badgeLabel, subquery)
                        )
                ) {
                    return@any true
                }

                when (extension) {
                    is Extension.Loaded -> extension.sources.any { source ->
                        combinaBuscaExtensao(source.name, subquery) ||
                            (source as? HttpSource)?.getHomeUrl()?.let {
                                combinaBuscaExtensao(it, subquery)
                            } == true ||
                            source.id == subquery.toLongOrNull()
                    }

                    is Extension.Available -> extension.sources.any {
                        combinaBuscaExtensao(it.name, subquery) ||
                            combinaBuscaExtensao(it.baseUrl, subquery) ||
                            it.id == subquery.toLongOrNull()
                    }

                    else -> false
                }
            }
        }
    }

    fun search(query: String?) {
        searchQuery.update { query }
    }

    fun updateAllExtensions() {
        viewModelScope.launch(Dispatchers.IO) {
            state.value.items.values.flatten()
                .map { it.extension }
                .filterIsInstance<Extension.Installed>()
                .filter { it.hasUpdate }
                .forEach(::updateExtension)
        }
    }

    fun installExtension(extension: Extension.Available) {
        viewModelScope.launch(Dispatchers.IO) {
            extensionManager.installExtension(extension).collectToInstallUpdate(extension)
        }
    }

    fun updateExtension(extension: Extension.Installed) {
        viewModelScope.launch(Dispatchers.IO) {
            extensionManager.updateExtension(extension).collectToInstallUpdate(extension)
        }
    }

    fun cancelInstallUpdateExtension(extension: Extension) {
        extensionManager.cancelInstallUpdateExtension(extension)
        removeDownloadState(extension)
    }

    private fun addDownloadState(extension: Extension, installStep: InstallStep) {
        currentDownloads.update { it + Pair(chaveDownload(extension), installStep) }
    }

    private fun removeDownloadState(extension: Extension) {
        currentDownloads.update { it - chaveDownload(extension) }
    }

    // INKVERSE pacote 349: tentar de novo do dialogo
    // de erro repete a mesma listagem, da mesma loja.
    fun retryInstallError() {
        val falha = state.value.erroInstalacao ?: return
        extensionManager.clearInstallFailure()
        viewModelScope.launch(Dispatchers.IO) {
            extensionManager.retryInstall(falha)
                .collectToInstallUpdate(falha.extension)
        }
    }

    fun dismissInstallError() {
        extensionManager.clearInstallFailure()
    }

    private suspend fun Flow<InstallStep>.collectToInstallUpdate(extension: Extension) =
        this
            .onEach { installStep -> addDownloadState(extension, installStep) }
            .takeWhile { installStep -> installStep != InstallStep.Installed }
            .onCompletion { removeDownloadState(extension) }
            .collect()

    fun uninstallExtension(extension: Extension.Installed) {
        extensionManager.uninstallExtension(extension)
    }

    fun findAvailableExtensions() {
        viewModelScope.launch(Dispatchers.IO) {
            isRefreshing.update { true }

            extensionManager.findAvailableExtensions()

            // Fake slower refresh so it doesn't seem like it's not doing anything
            delay(1.seconds)

            isRefreshing.update { false }
        }
    }

    fun trustExtension(extension: Extension.NotLoaded) {
        extensionManager.trust(extension)
    }

    // INKVERSE pacote 250: botao Mostrar do aviso de
    // extensao escondida pelo filtro de idioma.
    fun showHiddenByLanguage() {
        preferences.enabledLanguages.set(
            preferences.enabledLanguages.get() +
                state.value.hiddenLanguages,
        )
    }

    // INKVERSE pacote 250: botao Mostrar do aviso de
    // extensao escondida pelo aviso de conteudo 18+.
    fun showHiddenByContentWarning() {
        preferences.enabledContentWarnings.set(
            ContentWarning.entries.toSet(),
        )
    }

    @Immutable
    data class State(
        val isLoading: Boolean = true,
        val isRefreshing: Boolean = false,
        val items: ItemGroups = mutableMapOf(),
        val updates: Int = 0,
        val installer: BasePreferences.ExtensionInstaller? = null,
        val searchQuery: String? = null,
        val hiddenByLanguage: Int = 0,
        val hiddenLanguages: Set<String> = emptySet(),
        val hiddenByContentWarning: Int = 0,
        // INKVERSE pacote 296: catalogo das lojas
        // nao carregou; a tela avisa com tentar
        // de novo em vez de so mostrar instalada.
        val semCatalogo: Boolean = false,
        // INKVERSE pacote 349: falha ao instalar com
        // motivo inteiro, pro dialogo com tentar de
        // novo em vez do toast cortado.
        val erroInstalacao: ExtensionInstallFailure? = null,
    ) {
        val isEmpty = items.isEmpty()
    }
}

typealias ItemGroups = Map<ExtensionUiModel.Header, List<ExtensionUiModel.Item>>

object ExtensionUiModel {
    sealed interface Header {
        val key: String

        data class Resource(val textRes: StringResource) : Header {
            override val key: String get() = "extensionHeader-${textRes.resourceId}"
        }

        data class Text(val lang: String, val text: String) : Header {
            override val key: String get() = "extensionHeader-$lang"
        }
    }

    data class Item(
        val extension: Extension,
        val installStep: InstallStep,
    ) {
        val key: String
            get() = when (extension) {
                is Extension.NotLoaded -> "extension-not-loaded-${extension.pkgName}"
                is Extension.Loaded -> "extension-loaded-${extension.pkgName}"
                is Extension.Available -> "extension-available-${extension.store.indexUrl}-${extension.pkgName}"
            }
    }
}
