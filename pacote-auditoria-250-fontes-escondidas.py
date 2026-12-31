# Pacote 250 - fonte escondida facil de descobrir e
# mostrar (pedido dele: "E possivel que tenha fonte
# escondido que nao apareca?" / "Pode melhorar").
# Nada volta a esconder por padrao e o aviso/botao de
# extensoes ocultas que ele mandou tirar no pacote 176
# nao volta na forma antiga: todas aparecem direto, e
# o aviso discreto so aparece quando algo esta
# escondido por escolha/configuracao dele, dizendo
# quantas e por que, com botao Mostrar pra cada motivo.
# Mangas e animes iguais (paridade):
# - Extensoes de anime: loja oculta, filtro de idioma
#   e 18+ desligado.
# - Fontes de anime: fonte desativada (o aviso que ja
#   existia ganha o botao Mostrar).
# - Extensoes de manga: filtro de idioma e aviso de
#   conteudo 18+ (o filtro valia sem dizer quantas
#   sumiam; a escolha de conteudo agora vale ao vivo).
# - Fontes de manga: fonte desativada.
# Mostrar desfaz so aquele escondimento, na hora, e
# nada e apagado.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 249" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 249 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


ANIME_BROWSE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt"
ANIME_EXT = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt"
ANIME_FONTES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeFontesTab.kt"
MODELO_EXT = "app/src/main/java/eu/kanade/domain/extension/model/Extensions.kt"
GET_EXT = "app/src/main/java/eu/kanade/domain/extension/interactor/GetExtensionsByType.kt"
VM_EXT = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/ExtensionsViewModel.kt"
TELA_EXT = "app/src/main/java/eu/kanade/presentation/browse/ExtensionsScreen.kt"
ABA_EXT = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/ExtensionsTab.kt"
VM_FONTES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/source/SourcesViewModel.kt"
TELA_FONTES = "app/src/main/java/eu/kanade/presentation/browse/SourcesScreen.kt"
ABA_FONTES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/source/SourcesTab.kt"

# 1) Anime: estado com quantas extensoes de loja
# oculta estao fora da lista (nao instaladas).
editar(
    ANIME_BROWSE,
    """    // INKVERSE pacote 249: lojas que falharam ao ler
    // na ultima atualizacao do catalogo.
    var lojasComFalha by mutableStateOf(0)
""",
    """    // INKVERSE pacote 249: lojas que falharam ao ler
    // na ultima atualizacao do catalogo.
    var lojasComFalha by mutableStateOf(0)

    // INKVERSE pacote 250: extensoes nao instaladas
    // de loja oculta, fora da lista por escolha dele.
    // A tela avisa quantas sao, com botao Mostrar.
    var escondidasLojaOculta by mutableStateOf(0)
""",
)
editar(
    ANIME_BROWSE,
    """            extensoes = (catalogoVisivel + deLojaOculta).sortedWith(
                compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                    .thenBy { it.nome.lowercase() },
            )
""",
    """            extensoes = (catalogoVisivel + deLojaOculta).sortedWith(
                compareBy<ExtensaoAnime> { prioridadeIdioma(it.idioma) }
                    .thenBy { it.nome.lowercase() },
            )
            // INKVERSE pacote 250: quantas extensoes de
            // loja oculta ficaram fora da lista (as ja
            // instaladas entraram acima, pacote 249).
            escondidasLojaOculta = listaOcultas
                .map { it.pacote }
                .distinct()
                .count {
                    it !in instaladasLidas &&
                        it !in pacotesVisiveis
                }
""",
)
editar(
    ANIME_BROWSE,
    """    fun alternarOculto(context: Context, escopo: CoroutineScope, repositorio: RepositorioAnime) {
""",
    """    // INKVERSE pacote 250: botao Mostrar do aviso de
    // loja oculta. Desoculta todas as lojas de uma
    // vez e recarrega o catalogo na hora.
    fun mostrarLojasOcultas(context: Context, escopo: CoroutineScope) {
        ocultos = emptySet()
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putStringSet("repositorios_ocultos", ocultos)
            .apply()
        atualizar(context, escopo)
    }

    fun alternarOculto(context: Context, escopo: CoroutineScope, repositorio: RepositorioAnime) {
""",
)

# 2) Anime, aba Extensoes: contagens por motivo e
# aviso discreto no topo da lista, so quando algo
# esta escondido por escolha dele.
editar(
    ANIME_EXT,
    """    val demais = estado.extensoes.filter { extensao ->
        extensao.pacote !in estado.instaladas &&
            (estado.mostrarAdultas || !extensao.adulta) &&
            extensao.idioma in estado.idiomasAtivos &&
            combinaBusca(extensao)
    }.groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }
""",
    """    val demais = estado.extensoes.filter { extensao ->
        extensao.pacote !in estado.instaladas &&
            (estado.mostrarAdultas || !extensao.adulta) &&
            extensao.idioma in estado.idiomasAtivos &&
            combinaBusca(extensao)
    }.groupBy { it.idioma }
        .entries
        .sortedBy { prioridadeIdioma(it.key) }
    // INKVERSE pacote 250: quantas extensoes estao
    // escondidas por escolha dele, por motivo. Nada
    // esconde por padrao (pacote 176); o aviso so
    // aparece quando ele mesmo escondeu algo.
    val escondidasIdioma = estado.extensoes.count { extensao ->
        extensao.pacote !in estado.instaladas &&
            (estado.mostrarAdultas || !extensao.adulta) &&
            extensao.idioma !in estado.idiomasAtivos &&
            combinaBusca(extensao)
    }
    val escondidas18 = if (estado.mostrarAdultas) {
        0
    } else {
        (estado.extensoes + instaladasForaDoCatalogo)
            .count { extensao ->
                extensao.adulta &&
                    combinaBusca(extensao) &&
                    (
                        extensao.pacote in estado.instaladas ||
                            extensao.idioma in estado.idiomasAtivos
                        )
            }
    }
""",
)
editar(
    ANIME_EXT,
    """                        // Lista simples igual as extensoes de manga:
                        // cabecalho de secao e linhas planas, sem
                        // cartao agrupado em volta.
""",
    """                        // Lista simples igual as extensoes de manga:
                        // cabecalho de secao e linhas planas, sem
                        // cartao agrupado em volta.
                        // INKVERSE pacote 250: aviso discreto
                        // do que esta escondido por escolha
                        // dele, com Mostrar pra cada motivo.
                        if (estado.escondidasLojaOculta > 0 ||
                            escondidasIdioma > 0 ||
                            escondidas18 > 0
                        ) {
                            item(key = "escondidas") {
                                Column {
                                    if (estado.escondidasLojaOculta > 0) {
                                        LinhaEscondidaAnime(
                                            texto = stringResource(
                                                MR.strings
                                                    .ink_escondidas_loja_oculta,
                                                estado.escondidasLojaOculta,
                                            ),
                                            onMostrar = {
                                                estado.mostrarLojasOcultas(
                                                    context,
                                                    escopo,
                                                )
                                            },
                                        )
                                    }
                                    if (escondidasIdioma > 0) {
                                        LinhaEscondidaAnime(
                                            texto = stringResource(
                                                MR.strings
                                                    .ink_escondidas_idioma,
                                                escondidasIdioma,
                                            ),
                                            onMostrar = {
                                                estado.definirIdiomasAtivos(
                                                    context,
                                                    estado.idiomasAtivos +
                                                        estado.extensoes
                                                            .map { it.idioma }
                                                            .toSet(),
                                                )
                                            },
                                        )
                                    }
                                    if (escondidas18 > 0) {
                                        LinhaEscondidaAnime(
                                            texto = stringResource(
                                                MR.strings
                                                    .ink_escondidas_18,
                                                escondidas18,
                                            ),
                                            onMostrar = {
                                                estado.mostrarAdultas = true
                                                BuscaAnimePreferencias
                                                    .definirIncluirFontes18(
                                                        context,
                                                        true,
                                                    )
                                            },
                                        )
                                    }
                                }
                            }
                        }
""",
)
editar(
    ANIME_EXT,
    """@Composable
internal fun ItemExtensaoAnime(
""",
    """// INKVERSE pacote 250: linha discreta do aviso de
// extensao escondida, com o botao Mostrar do motivo.
@Composable
internal fun LinhaEscondidaAnime(
    texto: String,
    onMostrar: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.padding(horizontal = 16.dp),
    ) {
        Text(
            text = texto,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.weight(1f),
        )
        TextButton(onClick = onMostrar) {
            Text(stringResource(MR.strings.ink_mostrar))
        }
    }
}

@Composable
internal fun ItemExtensaoAnime(
""",
)

# 3) Anime, aba Fontes: o aviso de fonte desativada
# que ja existia ganha o botao Mostrar (reativa
# todas) e vira texto de idioma.
editar(
    ANIME_FONTES,
    """        val ocultasPeloFiltro = fontes.count {
            it.chaveFixada in estado.fontesDesativadas
        }
        if (ocultasPeloFiltro > 0) {
            Text(
                text = ocultasPeloFiltro.toString() +
                    " fonte(s) oculta(s) pelo filtro de fontes. " +
                    "Toque no funil aqui em cima para mostrar.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
        }
""",
    """        val ocultasPeloFiltro = fontes.count {
            it.chaveFixada in estado.fontesDesativadas
        }
        if (ocultasPeloFiltro > 0) {
            // INKVERSE pacote 250: aviso com botao
            // Mostrar, reativando as fontes desativadas
            // na hora (o funil continua valendo).
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier.padding(horizontal = 16.dp),
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_fontes_desativadas_escondidas,
                        ocultasPeloFiltro,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.weight(1f),
                )
                TextButton(
                    onClick = {
                        estado.definirGrupoFontes(
                            context,
                            fontes.filter {
                                it.chaveFixada in
                                    estado.fontesDesativadas
                            }.map { it.chaveFixada },
                            ativar = true,
                        )
                    },
                ) {
                    Text(stringResource(MR.strings.ink_mostrar))
                }
            }
        }
""",
)

# 4) Manga: o dominio passa a contar o que o filtro
# de idioma e o aviso de conteudo escondem, e a
# escolha de conteudo vale ao vivo (antes era lida
# uma vez so, entao mostrar nao refrescava a lista).
editar(
    MODELO_EXT,
    """data class Extensions(
    val updates: List<Extension.Installed>,
    val loaded: List<Extension.Loaded>,
    val available: List<Extension.Available>,
    val notLoaded: List<Extension.NotLoaded>,
)
""",
    """data class Extensions(
    val updates: List<Extension.Installed>,
    val loaded: List<Extension.Loaded>,
    val available: List<Extension.Available>,
    val notLoaded: List<Extension.NotLoaded>,
    // INKVERSE pacote 250: quantas extensoes o filtro
    // de idioma e o aviso de conteudo estao escondendo,
    // pra tela avisar com botao Mostrar.
    val hiddenByLanguage: Int = 0,
    val hiddenLanguages: Set<String> = emptySet(),
    val hiddenByContentWarning: Int = 0,
)
""",
)
editar(
    GET_EXT,
    """    fun subscribe(): Flow<Extensions> {
        val enabledContentWarnings = preferences.enabledContentWarnings.get()

        return combine(
            preferences.enabledLanguages.changes(),
            extensionManager.loadedExtensionsFlow,
            extensionManager.notLoadedExtensionsFlow,
            extensionManager.availableExtensionsFlow,
        ) { enabledLanguages, _loaded, _notLoaded, _available ->
""",
    """    fun subscribe(): Flow<Extensions> {
        return combine(
            preferences.enabledLanguages.changes(),
            preferences.enabledContentWarnings.changes(),
            extensionManager.loadedExtensionsFlow,
            extensionManager.notLoadedExtensionsFlow,
            extensionManager.availableExtensionsFlow,
        ) { enabledLanguages, enabledContentWarnings, _loaded, _notLoaded, _available ->
""",
)
editar(
    GET_EXT,
    """            val installedSignatures = (_loaded + _notLoaded).groupBy({ it.pkgName }, { it.signatures })
            val available = _available
                .filter { extension ->
                    installedSignatures[extension.pkgName].orEmpty().none { extension.store.signingKey in it } &&
                        extension.contentWarning in enabledContentWarnings
                }
""",
    """            val installedSignatures = (_loaded + _notLoaded).groupBy({ it.pkgName }, { it.signatures })
            val notInstalled = _available.filter { extension ->
                installedSignatures[extension.pkgName].orEmpty().none { extension.store.signingKey in it }
            }
            // INKVERSE pacote 250: contar o que esta
            // escondido por escolha dele, por motivo.
            val hiddenByContentWarning = notInstalled.count {
                it.contentWarning !in enabledContentWarnings
            }
            val allowed = notInstalled.filter {
                it.contentWarning in enabledContentWarnings
            }
            val hiddenLanguages = allowed
                .flatMap { it.sources }
                .map { it.lang }
                .filter { it !in enabledLanguages }
                .toSet()
            val hiddenByLanguage = allowed.sumOf { ext ->
                ext.sources.count { it.lang !in enabledLanguages }
            }
            val available = allowed
""",
)
editar(
    GET_EXT,
    """            Extensions(
                updates = updates,
                loaded = loaded.sortedWith(compareBy<Extension.Loaded> { !it.isObsolete }.then(byName)),
                available = available,
                notLoaded = notLoaded.sortedWith(byName),
            )
""",
    """            Extensions(
                updates = updates,
                loaded = loaded.sortedWith(compareBy<Extension.Loaded> { !it.isObsolete }.then(byName)),
                available = available,
                notLoaded = notLoaded.sortedWith(byName),
                hiddenByLanguage = hiddenByLanguage,
                hiddenLanguages = hiddenLanguages,
                hiddenByContentWarning = hiddenByContentWarning,
            )
""",
)

# 5) Manga, ViewModel das extensoes: estado com as
# contagens e os Mostrar de cada motivo.
editar(
    VM_EXT,
    """import tachiyomi.i18n.MR
""",
    """import mihon.domain.extension.model.ContentWarning
import tachiyomi.i18n.MR
""",
)
editar(
    VM_EXT,
    """    ) { predicate, downloads, (_updates, _loaded, _available, _notLoaded) ->
        buildMap {
""",
    """    ) { predicate, downloads, extensions ->
        val (_updates, _loaded, _available, _notLoaded) = extensions
        val grupos = buildMap {
""",
)
editar(
    VM_EXT,
    """            if (languagesWithExtensions.isNotEmpty()) {
                putAll(languagesWithExtensions)
            }
        }
    }
""",
    """            if (languagesWithExtensions.isNotEmpty()) {
                putAll(languagesWithExtensions)
            }
        }
        Triple(
            grupos,
            extensions.hiddenByLanguage to extensions.hiddenLanguages,
            extensions.hiddenByContentWarning,
        )
    }
""",
)
editar(
    VM_EXT,
    """        State(
            isLoading = items == null,
            isRefreshing = isRefreshing,
            items = items.orEmpty(),
            updates = updates,
            installer = installer,
            searchQuery = searchQuery,
        )
""",
    """        State(
            isLoading = items == null,
            isRefreshing = isRefreshing,
            items = items?.first.orEmpty(),
            updates = updates,
            installer = installer,
            searchQuery = searchQuery,
            hiddenByLanguage = items?.second?.first ?: 0,
            hiddenLanguages = items?.second?.second.orEmpty(),
            hiddenByContentWarning = items?.third ?: 0,
        )
""",
)
editar(
    VM_EXT,
    """    fun trustExtension(extension: Extension.NotLoaded) {
        extensionManager.trust(extension)
    }
""",
    """    fun trustExtension(extension: Extension.NotLoaded) {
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
""",
)
editar(
    VM_EXT,
    """    data class State(
        val isLoading: Boolean = true,
        val isRefreshing: Boolean = false,
        val items: ItemGroups = mutableMapOf(),
        val updates: Int = 0,
        val installer: BasePreferences.ExtensionInstaller? = null,
        val searchQuery: String? = null,
    ) {
""",
    """    data class State(
        val isLoading: Boolean = true,
        val isRefreshing: Boolean = false,
        val items: ItemGroups = mutableMapOf(),
        val updates: Int = 0,
        val installer: BasePreferences.ExtensionInstaller? = null,
        val searchQuery: String? = null,
        val hiddenByLanguage: Int = 0,
        val hiddenLanguages: Set<String> = emptySet(),
        val hiddenByContentWarning: Int = 0,
    ) {
""",
)

# 6) Manga, tela de extensoes: aviso discreto no
# topo da lista, inclusive quando tudo esta
# escondido (antes caia na tela vazia sem explicar).
editar(
    TELA_EXT,
    """    onClickUpdateAll: () -> Unit,
    onRefresh: () -> Unit,
) {
""",
    """    onClickUpdateAll: () -> Unit,
    onRefresh: () -> Unit,
    onShowHiddenByLanguage: () -> Unit,
    onShowHiddenByContentWarning: () -> Unit,
) {
""",
)
editar(
    TELA_EXT,
    """            state.isLoading -> LoadingScreen(Modifier.padding(contentPadding))
            state.isEmpty -> {
""",
    """            state.isLoading -> LoadingScreen(Modifier.padding(contentPadding))
            state.isEmpty &&
                state.hiddenByLanguage == 0 &&
                state.hiddenByContentWarning == 0 -> {
""",
)
editar(
    TELA_EXT,
    """                    onTrustExtension = onTrustExtension,
                    onOpenExtension = onOpenExtension,
                    onClickUpdateAll = onClickUpdateAll,
                )
""",
    """                    onTrustExtension = onTrustExtension,
                    onOpenExtension = onOpenExtension,
                    onClickUpdateAll = onClickUpdateAll,
                    onShowHiddenByLanguage = onShowHiddenByLanguage,
                    onShowHiddenByContentWarning = onShowHiddenByContentWarning,
                )
""",
)
editar(
    TELA_EXT,
    """    onTrustExtension: (Extension.NotLoaded) -> Unit,
    onOpenExtension: (Extension.Loaded) -> Unit,
    onClickUpdateAll: () -> Unit,
) {
""",
    """    onTrustExtension: (Extension.NotLoaded) -> Unit,
    onOpenExtension: (Extension.Loaded) -> Unit,
    onClickUpdateAll: () -> Unit,
    onShowHiddenByLanguage: () -> Unit,
    onShowHiddenByContentWarning: () -> Unit,
) {
""",
)
editar(
    TELA_EXT,
    """        if (!installGranted && state.installer?.requiresSystemPermission == true) {
""",
    """        // INKVERSE pacote 250: aviso discreto do que
        // esta escondido por escolha dele, com Mostrar
        // pra cada motivo. Nada esconde por padrao.
        if (state.hiddenByLanguage > 0) {
            item(key = "escondidas-idioma") {
                LinhaEscondida(
                    texto = stringResource(
                        MR.strings.ink_escondidas_idioma,
                        state.hiddenByLanguage,
                    ),
                    onMostrar = onShowHiddenByLanguage,
                )
            }
        }
        if (state.hiddenByContentWarning > 0) {
            item(key = "escondidas-18") {
                LinhaEscondida(
                    texto = stringResource(
                        MR.strings.ink_escondidas_18,
                        state.hiddenByContentWarning,
                    ),
                    onMostrar = onShowHiddenByContentWarning,
                )
            }
        }

        if (!installGranted && state.installer?.requiresSystemPermission == true) {
""",
)
editar(
    TELA_EXT,
    """@Composable
private fun ExtensionItem(
""",
    """// INKVERSE pacote 250: linha discreta do aviso de
// extensao escondida, com o botao Mostrar do motivo.
@Composable
private fun LinhaEscondida(
    texto: String,
    onMostrar: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.padding(horizontal = 16.dp),
    ) {
        Text(
            text = texto,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            modifier = Modifier.weight(1f),
        )
        TextButton(onClick = onMostrar) {
            Text(stringResource(MR.strings.ink_mostrar))
        }
    }
}

@Composable
private fun ExtensionItem(
""",
)
editar(
    ABA_EXT,
    """                onUpdateExtension = extensionsViewModel::updateExtension,
                onRefresh = extensionsViewModel::findAvailableExtensions,
            )
""",
    """                onUpdateExtension = extensionsViewModel::updateExtension,
                onRefresh = extensionsViewModel::findAvailableExtensions,
                onShowHiddenByLanguage = extensionsViewModel::showHiddenByLanguage,
                onShowHiddenByContentWarning = extensionsViewModel::showHiddenByContentWarning,
            )
""",
)

# 7) Manga, fontes desativadas: contagem no estado,
# aviso com Mostrar na tela (paridade com o anime).
editar(
    VM_FONTES,
    """import eu.kanade.domain.source.interactor.GetEnabledSources
import eu.kanade.domain.source.interactor.ToggleSource
import eu.kanade.domain.source.interactor.ToggleSourcePin
""",
    """import eu.kanade.domain.source.interactor.GetEnabledSources
import eu.kanade.domain.source.interactor.ToggleSource
import eu.kanade.domain.source.interactor.ToggleSourcePin
import eu.kanade.domain.source.service.SourcePreferences
""",
)
editar(
    VM_FONTES,
    """class SourcesViewModel(
    private val getEnabledSources: GetEnabledSources,
    private val toggleSource: ToggleSource,
    private val toggleSourcePin: ToggleSourcePin,
) : ViewModel() {
""",
    """class SourcesViewModel(
    private val getEnabledSources: GetEnabledSources,
    private val toggleSource: ToggleSource,
    private val toggleSourcePin: ToggleSourcePin,
    private val preferences: SourcePreferences,
) : ViewModel() {
""",
)
editar(
    VM_FONTES,
    """    val state: StateFlow<State> = combine(
        enabledSources,
        dialog,
    ) { items, dialog ->
        State(dialog = dialog, isLoading = false, items = items)
    }
""",
    """    val state: StateFlow<State> = combine(
        enabledSources,
        dialog,
        preferences.disabledSources.changes(),
    ) { items, dialog, disabledSources ->
        State(
            dialog = dialog,
            isLoading = false,
            items = items,
            disabledCount = disabledSources.size,
        )
    }
""",
)
editar(
    VM_FONTES,
    """    fun togglePin(source: Source) {
        toggleSourcePin.await(source)
    }
""",
    """    fun togglePin(source: Source) {
        toggleSourcePin.await(source)
    }

    // INKVERSE pacote 250: botao Mostrar do aviso de
    // fonte desativada, reativando todas na hora.
    fun showDisabledSources() {
        preferences.disabledSources.set(emptySet())
    }
""",
)
editar(
    VM_FONTES,
    """    data class State(
        val dialog: Dialog? = null,
        val isLoading: Boolean = true,
        val items: List<SourceUiModel> = listOf(),
    ) {
""",
    """    data class State(
        val dialog: Dialog? = null,
        val isLoading: Boolean = true,
        val items: List<SourceUiModel> = listOf(),
        val disabledCount: Int = 0,
    ) {
""",
)
editar(
    TELA_FONTES,
    """fun SourcesScreen(
    state: SourcesViewModel.State,
    contentPadding: PaddingValues,
    onClickItem: (Source, Listing) -> Unit,
    onClickPin: (Source) -> Unit,
    onLongClickItem: (Source) -> Unit,
) {
    when {
        state.isLoading -> LoadingScreen(Modifier.padding(contentPadding))
        state.isEmpty -> EmptyScreen(
""",
    """fun SourcesScreen(
    state: SourcesViewModel.State,
    contentPadding: PaddingValues,
    onClickItem: (Source, Listing) -> Unit,
    onClickPin: (Source) -> Unit,
    onLongClickItem: (Source) -> Unit,
    onShowDisabled: () -> Unit,
) {
    when {
        state.isLoading -> LoadingScreen(Modifier.padding(contentPadding))
        state.isEmpty && state.disabledCount == 0 -> EmptyScreen(
""",
)
editar(
    TELA_FONTES,
    """            ) {
                if (principal) {
""",
    """            ) {
                // INKVERSE pacote 250: aviso discreto de
                // fonte desativada, com Mostrar, igual
                // ao lado anime.
                if (state.disabledCount > 0) {
                    item(key = "fontes-desativadas") {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier.padding(horizontal = 16.dp),
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_fontes_desativadas_escondidas,
                                    state.disabledCount,
                                ),
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                                modifier = Modifier.weight(1f),
                            )
                            TextButton(onClick = onShowDisabled) {
                                Text(
                                    stringResource(
                                        MR.strings.ink_mostrar,
                                    ),
                                )
                            }
                        }
                    }
                }
                if (principal) {
""",
)
editar(
    ABA_FONTES,
    """                onClickPin = viewModel::togglePin,
                onLongClickItem = viewModel::showSourceDialog,
            )
""",
    """                onClickPin = viewModel::togglePin,
                onLongClickItem = viewModel::showSourceDialog,
                onShowDisabled = viewModel::showDisabledSources,
            )
""",
)

# 8) Textos novos nos tres idiomas.
editar(
    "i18n/src/commonMain/moko-resources/base/strings.xml",
    '    <string name="ink_sem_repositorio">No repository</string>\n',
    '    <string name="ink_sem_repositorio">No repository</string>\n'
    '    <string name="ink_mostrar">Show</string>\n'
    '    <string name="ink_escondidas_loja_oculta">%1$d extension(s) hidden because their store is hidden.</string>\n'
    '    <string name="ink_escondidas_idioma">%1$d extension(s) hidden by the language filter.</string>\n'
    '    <string name="ink_escondidas_18">%1$d 18+ extension(s) hidden by your settings.</string>\n'
    '    <string name="ink_fontes_desativadas_escondidas">%1$d source(s) hidden because they are disabled.</string>\n',
)
for idioma in ("pt", "pt-rBR"):
    editar(
        f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml",
        '    <string name="ink_sem_repositorio">Sem repositório</string>\n',
        '    <string name="ink_sem_repositorio">Sem repositório</string>\n'
        '    <string name="ink_mostrar">Mostrar</string>\n'
        '    <string name="ink_escondidas_loja_oculta">%1$d extensão(ões) escondida(s) porque a loja dela está oculta.</string>\n'
        '    <string name="ink_escondidas_idioma">%1$d extensão(ões) escondida(s) pelo filtro de idioma.</string>\n'
        '    <string name="ink_escondidas_18">%1$d extensão(ões) 18+ escondida(s) pela sua configuração.</string>\n'
        '    <string name="ink_fontes_desativadas_escondidas">%1$d fonte(s) escondida(s) porque está(ão) desativada(s).</string>\n',
    )

# 9) Documento da fatia.
novo_arquivo(
    "docs/architecture/INKVERSE-FONTES-ESCONDIDAS-250.md",
    """# Fonte escondida facil de descobrir (pacote 250)

Pedido do proprietario: "E possivel que tenha fonte
escondido que nao apareca?" / "Pode melhorar".

## Regra que nao volta atras

Nada esconde por padrao e o aviso/botao de extensoes
ocultas retirado no pacote 176 nao volta na forma
antiga: todas as extensoes aparecem direto. O aviso
novo e discreto e so aparece quando algo esta
escondido por escolha/configuracao dele, dizendo
quantas e por que, com botao Mostrar pra cada motivo.
Mostrar desfaz so aquele escondimento, na hora.

## O que entrou (mangas e animes iguais)

- Extensoes de anime: loja oculta (extensao nao
  instalada fora da lista), filtro de idioma e 18+
  desligado, cada um com contagem e Mostrar.
- Fontes de anime: o aviso de fonte desativada que
  ja existia ganhou o botao Mostrar, reativando
  todas, e virou texto de idioma.
- Extensoes de manga: o dominio conta o que o filtro
  de idioma e o aviso de conteudo escondem; a tela
  avisa com Mostrar, inclusive quando tudo esta
  escondido (antes caia na tela vazia sem explicar).
  A escolha de conteudo agora vale ao vivo.
- Fontes de manga: fonte desativada com contagem e
  Mostrar, igual ao lado anime.
- Nenhuma extensao, loja ou fonte e apagada.
""",
)

# 10) Changelog e novidades (mudanca visivel).
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 249\n",
    """## INKVERSE pacote 250

Fonte escondida facil de descobrir e mostrar (pedido
dele). Aviso discreto so quando algo esta escondido
por escolha dele, com quantas, o motivo e botao
Mostrar por motivo, mangas e animes iguais: loja
oculta, filtro de idioma e 18+ nas extensoes de
anime; fonte desativada nas fontes de anime (aviso
que ja existia ganhou o Mostrar); filtro de idioma e
aviso de conteudo nas extensoes de manga (dominio
contando, escolha de conteudo ao vivo, aviso mesmo
com a lista vazia); fonte desativada nas fontes de
manga. Nada esconde por padrao e o botao antigo do
pacote 176 nao volta. Textos novos nos tres idiomas.
NOVIDADES anotado pt+en.

## INKVERSE pacote 249
""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- Fonte escondida ficou fácil de achar: quando alguma extensão ou fonte está fora da lista por sua escolha (loja oculta, filtro de idioma, 18+ desligado ou fonte desativada), a tela avisa quantas são e o motivo, com botão Mostrar pra trazer de volta na hora. Vale pra mangás e animes.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- Hidden sources are now easy to find: when an extension or source is out of the list by your choice (hidden store, language filter, 18+ turned off or a disabled source), the screen says how many and why, with a Show button to bring them back right away. Works for manga and anime.
""",
)

print("Pacote 250 aplicado: fonte escondida com aviso e Mostrar.")
