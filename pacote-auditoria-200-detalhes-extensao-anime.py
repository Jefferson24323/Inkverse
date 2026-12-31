#!/usr/bin/env python3
# INKVERSE pacote 200 - paridade manga x anime (leva 8):
# detalhes da extensao de anime igual aos do manga
# (cabecalho com debug ao tocar, versao/idioma/loja,
# anonimo por extensao reusando incognitoExtensions,
# fontes com ativar/desativar e engrenagem, ativar/
# desativar todas, limpar cookies, site, informacoes
# do app e desinstalar com confirmacao), itens do
# INKVERSE tambem embaixo das configuracoes da fonte
# configuravel e WebView com cabecalhos/UA da fonte de
# anime (campo proprio na rota, sem confundir com id
# de manga e sem vazar pra outro host).
# Exige a secao do pacote 199 no CHANGELOG; antes dele
# aborta sem escrever nada. Idempotente e convergente
# de estado parcial. Sem migracao, sem apagar dado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()

EDICOES = [
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAnonimo.kt',
     'import android.content.Context\nimport mihon.app.di.appGraph\n',
     'import android.content.Context\nimport mihon.app.di.appGraph\nimport tachiyomi.core.common.preference.getAndSet\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeAnonimo.kt',
     'fun modoAnonimoAtivo(context: Context): Boolean {\n    return runCatching {\n        context.applicationContext.appGraph.basePreferences.incognitoMode.get()\n    }.getOrDefault(false)\n}\n',
     'fun modoAnonimoAtivo(context: Context): Boolean {\n    return runCatching {\n        context.applicationContext.appGraph.basePreferences.incognitoMode.get()\n    }.getOrDefault(false)\n}\n\n// INKVERSE pacote 200: anonimo por extensao de anime,\n// reusando a mesma preferencia do manga\n// (incognitoExtensions, chave = pacote da extensao).\n// Ligado nos detalhes da extensao, vale pra gravar\n// progresso/historico e ultima fonte dessa extensao,\n// igual ao manga pausar o historico da extensao.\nfun modoAnonimoExtensaoAtivo(\n    context: Context,\n    pacote: String?,\n): Boolean {\n    if (modoAnonimoAtivo(context)) return true\n    if (pacote.isNullOrBlank()) return false\n    return runCatching {\n        pacote in context.applicationContext.appGraph\n            .sourcePreferences.incognitoExtensions.get()\n    }.getOrDefault(false)\n}\n\nfun definirAnonimoExtensao(\n    context: Context,\n    pacote: String,\n    ligado: Boolean,\n) {\n    runCatching {\n        context.applicationContext.appGraph.sourcePreferences\n            .incognitoExtensions.getAndSet { atuais ->\n                if (ligado) atuais + pacote else atuais - pacote\n            }\n    }\n}\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensionLoader.kt',
     '        // Pacote 35: em modo anonimo nao registra a ultima\n        // fonte utilizada, igual ao manga.\n        if (modoAnonimoAtivo(context)) return\n',
     '        // Pacote 35: em modo anonimo nao registra a ultima\n        // fonte utilizada, igual ao manga. Pacote 200: o\n        // anonimo por extensao tambem nao registra.\n        if (modoAnonimoExtensaoAtivo(\n                context,\n                fonte(fonteId)?.pacote,\n            )\n        ) {\n            return\n        }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt',
     '        val posicaoSalva = if (terminou) 0L else posicaoMs\n        val agora = System.currentTimeMillis()\n        val queries = banco(context).animeQueries\n        queries.updateAnimeEpisodeProgress(\n',
     '        val posicaoSalva = if (terminou) 0L else posicaoMs\n        val agora = System.currentTimeMillis()\n        val queries = banco(context).animeQueries\n        // INKVERSE pacote 200: anonimo por extensao nao\n        // grava historico, assistido nem posicao dos\n        // animes dessa extensao, igual ao manga.\n        val fonteId = runCatching {\n            queries.getAnimeById(animeId) { id, _ -> id }\n                .awaitAsOneOrNull()\n        }.getOrNull()\n        if (modoAnonimoExtensaoAtivo(\n                context,\n                fonteId?.let { AnimeFontes.fonte(it)?.pacote },\n            )\n        ) {\n            return\n        }\n        queries.updateAnimeEpisodeProgress(\n'),
    ('core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt',
     'data class WebViewRoute(\n    val url: String,\n    val initialTitle: String? = null,\n    val sourceId: Long? = null,\n) : NavKey\n',
     'data class WebViewRoute(\n    val url: String,\n    val initialTitle: String? = null,\n    val sourceId: Long? = null,\n    // INKVERSE pacote 200: fonte de anime separada da de\n    // manga, pra WebView usar os cabecalhos/UA da fonte\n    // de anime sem confundir com id de manga igual.\n    val animeSourceId: Long? = null,\n) : NavKey\n'),
    ('core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt',
     'data class ExtensionDetailsRoute(val pkgName: String) : NavKey\n',
     'data class ExtensionDetailsRoute(val pkgName: String) : NavKey\n\n// INKVERSE pacote 200: detalhes da extensao de anime,\n// igual aos detalhes da extensao de manga. Os dados do\n// catalogo acompanham pra tela funcionar mesmo quando a\n// extensao nao esta em nenhuma loja cadastrada.\n@Serializable\ndata class AnimeExtensionDetailsRoute(\n    val pacote: String,\n    val nome: String? = null,\n    val siteUrl: String? = null,\n    val repositorio: String? = null,\n    val idioma: String? = null,\n    val versaoCatalogo: String? = null,\n    val iconeUrl: String? = null,\n    val adulta: Boolean = false,\n) : NavKey\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeRepositorios.kt',
     '        WebViewRoute(\n            url = url,\n            initialTitle = nome,\n            sourceId = sourceId,\n        ),\n',
     '        WebViewRoute(\n            url = url,\n            initialTitle = nome,\n            // INKVERSE pacote 200: id de anime vai no campo\n            // proprio, pra WebView pegar os cabecalhos da\n            // fonte de anime (e nao de um manga com o\n            // mesmo id).\n            animeSourceId = sourceId,\n        ),\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt',
     '                                                        sourceId = fonteId,\n',
     '                                                        animeSourceId = fonteId,\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/webview/WebViewViewModel.kt',
     'import eu.kanade.tachiyomi.network.NetworkHelper\nimport eu.kanade.tachiyomi.source.online.HttpSource\n',
     'import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\nimport eu.kanade.tachiyomi.network.NetworkHelper\nimport eu.kanade.tachiyomi.source.online.HttpSource\nimport eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/webview/WebViewViewModel.kt',
     'class WebViewViewModel(\n    @Assisted val sourceId: Long?,\n    private val sourceManager: SourceManager,\n    private val network: NetworkHelper,\n) : ViewModel() {\n\n    @AssistedFactory\n    @ManualViewModelAssistedFactoryKey\n    @ContributesIntoMap(AppScope::class)\n    interface Factory : ManualViewModelAssistedFactory {\n        fun create(sourceId: Long?): WebViewViewModel\n    }\n',
     'class WebViewViewModel(\n    @Assisted val sourceId: Long?,\n    @Assisted val animeSourceId: Long?,\n    private val context: Context,\n    private val sourceManager: SourceManager,\n    private val network: NetworkHelper,\n) : ViewModel() {\n\n    @AssistedFactory\n    @ManualViewModelAssistedFactoryKey\n    @ContributesIntoMap(AppScope::class)\n    interface Factory : ManualViewModelAssistedFactory {\n        fun create(\n            sourceId: Long?,\n            animeSourceId: Long?,\n        ): WebViewViewModel\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/webview/WebViewViewModel.kt',
     '        viewModelScope.launch(Dispatchers.IO) {\n            val source = sourceId?.let { sourceManager.get(it) as? HttpSource }\n            headers.value = try {\n                source?.headers?.toWebViewHeaders().orEmpty()\n            } catch (e: Exception) {\n                logcat(LogPriority.ERROR, e) { "Failed to build headers" }\n                emptyMap()\n            }\n        }\n',
     '        viewModelScope.launch(Dispatchers.IO) {\n            headers.value = try {\n                // INKVERSE pacote 200: fonte de anime manda\n                // os cabecalhos/UA dela, igual a de manga.\n                // A tela so envia pro host da pagina aberta,\n                // entao nao vaza pra outro site.\n                val animeHeaders = animeSourceId?.let { id ->\n                    if (AnimeFontes.fonte(id) == null) {\n                        AnimeFontes.carregar(context)\n                    }\n                    (AnimeFontes.fonte(id)?.fonte as? AnimeHttpSource)\n                        ?.headers\n                }\n                val source = sourceId?.let {\n                    sourceManager.get(it) as? HttpSource\n                }\n                (animeHeaders ?: source?.headers)\n                    ?.toWebViewHeaders().orEmpty()\n            } catch (e: Exception) {\n                logcat(LogPriority.ERROR, e) { "Failed to build headers" }\n                emptyMap()\n            }\n        }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/webview/WebViewScreen.kt',
     '        assistedMetroViewModel<WebViewViewModel, WebViewViewModel.Factory> { create(sourceId = route.sourceId) }\n',
     '        assistedMetroViewModel<WebViewViewModel, WebViewViewModel.Factory> {\n            create(\n                sourceId = route.sourceId,\n                animeSourceId = route.animeSourceId,\n            )\n        }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt',
     'import mihon.core.navigation.AnimeSourcePreferencesRoute\n',
     'import mihon.core.navigation.AnimeExtensionDetailsRoute\nimport mihon.core.navigation.AnimeSourcePreferencesRoute\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensoesTab.kt',
     '            .combinedClickable(\n                onClick = {},\n',
     '            .combinedClickable(\n                onClick = {\n                    // INKVERSE pacote 200: tocar na extensao\n                    // instalada abre os detalhes dela, igual\n                    // ao manga (anonimo, fontes, cookies,\n                    // desinstalar e debug). Disponivel segue\n                    // no botao de baixar/segurar.\n                    if (versaoInstalada != null) {\n                        navigator.push(\n                            AnimeExtensionDetailsRoute(\n                                pacote = extensao.pacote,\n                                nome = extensao.nome,\n                                siteUrl = extensao.siteUrl,\n                                repositorio = extensao.repositorio,\n                                idioma = extensao.idioma,\n                                versaoCatalogo = extensao.versao,\n                                iconeUrl = extensao.iconeUrl,\n                                adulta = extensao.adulta,\n                            ),\n                        )\n                    }\n                },\n'),
    ('app/src/main/java/mihon/core/navigation/AppNavGraph.kt',
     '    entry<ExtensionDetailsRoute> { route ->\n        ExtensionDetailsScreen(route.pkgName)\n    }\n',
     '    entry<ExtensionDetailsRoute> { route ->\n        ExtensionDetailsScreen(route.pkgName)\n    }\n    // INKVERSE pacote 200: detalhes da extensao de anime.\n    entry<AnimeExtensionDetailsRoute> { route ->\n        AnimeExtensaoDetalhesScreen(\n            pacote = route.pacote,\n            nome = route.nome,\n            siteUrl = route.siteUrl,\n            repositorio = route.repositorio,\n            idioma = route.idioma,\n            versaoCatalogo = route.versaoCatalogo,\n            iconeUrl = route.iconeUrl,\n            adulta = route.adulta,\n        )\n    }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/details/SourcePreferencesScreen.kt',
     "    ExtensionPreferencesContent { savedDialogKey ->\n        // Reading a value loads the file, which shouldn't happen on the main thread\n        val sourcePreferences = withContext(Dispatchers.IO) {\n            fonte.getSourcePreferences().apply { all }\n        }\n        ExtensionPreferenceScreen(\n            context = context,\n            title = atual.nome,\n            sourcePreferences = sourcePreferences,\n            dialogKey = savedDialogKey,\n            setup = { screen -> fonte.setupPreferenceScreen(screen) },\n            // Dominio/site e qualquer outra preferencia: a\n            // instancia em cache leu o valor antigo ao nascer,\n            // entao ela e recriada na proxima abertura da fonte.\n            aoMudarPreferencia = { AnimeFontes.invalidar() },\n        )\n    }\n",
     "    ExtensionPreferencesContent(\n        // INKVERSE pacote 200: os itens do INKVERSE\n        // (qualidade desta fonte, site, cookies e\n        // desinstalar) aparecem tambem quando a fonte\n        // tem configuracoes proprias, embaixo delas.\n        itensExtras = {\n            AnimeItensInkverseFonte(\n                titulo = atual.nome,\n                pacote = atual.pacote,\n                sourceId = atual.id,\n                fonteHttp = atual.fonte as? AnimeHttpSource,\n                siteUrl = siteUrl,\n                mostrarIntro = false,\n            )\n        },\n    ) { savedDialogKey ->\n        // Reading a value loads the file, which shouldn't happen on the main thread\n        val sourcePreferences = withContext(Dispatchers.IO) {\n            fonte.getSourcePreferences().apply { all }\n        }\n        ExtensionPreferenceScreen(\n            context = context,\n            title = atual.nome,\n            sourcePreferences = sourcePreferences,\n            dialogKey = savedDialogKey,\n            setup = { screen -> fonte.setupPreferenceScreen(screen) },\n            // Dominio/site e qualquer outra preferencia: a\n            // instancia em cache leu o valor antigo ao nascer,\n            // entao ela e recriada na proxima abertura da fonte.\n            aoMudarPreferencia = { AnimeFontes.invalidar() },\n        )\n    }\n"),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/details/SourcePreferencesScreen.kt',
     '// INKVERSE (auditoria 54): ajustes do app pra fonte que nao\n// oferece tela propria. So acao real: qualidade preferida\n// desta fonte, site da fonte, cookies dela e desinstalar.\n@Composable\nprivate fun AnimeSourcePreferencesInkverse(\n    titulo: String,\n    pacote: String?,\n    sourceId: Long?,\n    fonteHttp: AnimeHttpSource?,\n    siteUrl: String?,\n) {\n    val context = LocalContext.current\n    val navigator = LocalNavigator.current\n',
     '// INKVERSE (auditoria 54): ajustes do app pra fonte que nao\n// oferece tela propria. So acao real: qualidade preferida\n// desta fonte, site da fonte, cookies dela e desinstalar.\n// Pacote 200: o conteudo virou composable proprio pra\n// aparecer tambem embaixo das configuracoes da fonte\n// configuravel, sem duplicar os itens.\n@Composable\nprivate fun AnimeSourcePreferencesInkverse(\n    titulo: String,\n    pacote: String?,\n    sourceId: Long?,\n    fonteHttp: AnimeHttpSource?,\n    siteUrl: String?,\n) {\n    val navigator = LocalNavigator.current\n    Scaffold(\n        topBar = {\n            AppBar(\n                title = titulo,\n                navigateUp = navigator::pop,\n                scrollBehavior = it,\n            )\n        },\n    ) { contentPadding ->\n        Column(\n            modifier = Modifier\n                .fillMaxSize()\n                .padding(contentPadding)\n                .verticalScroll(rememberScrollState()),\n        ) {\n            AnimeItensInkverseFonte(\n                titulo = titulo,\n                pacote = pacote,\n                sourceId = sourceId,\n                fonteHttp = fonteHttp,\n                siteUrl = siteUrl,\n                mostrarIntro = true,\n            )\n        }\n    }\n}\n\n@Composable\ninternal fun AnimeItensInkverseFonte(\n    titulo: String,\n    pacote: String?,\n    sourceId: Long?,\n    fonteHttp: AnimeHttpSource?,\n    siteUrl: String?,\n    mostrarIntro: Boolean,\n) {\n    val context = LocalContext.current\n    val navigator = LocalNavigator.current\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/details/SourcePreferencesScreen.kt',
     '    Scaffold(\n        topBar = {\n            AppBar(\n                title = titulo,\n                navigateUp = navigator::pop,\n                scrollBehavior = it,\n            )\n        },\n    ) { contentPadding ->\n        Column(\n            modifier = Modifier\n                .fillMaxSize()\n                .padding(contentPadding)\n                .verticalScroll(rememberScrollState()),\n        ) {\n            Text(\n                text = "Esta fonte não tem configurações próprias. " +\n                    "Aqui ficam os ajustes do INKVERSE pra ela.",\n                style = MaterialTheme.typography.bodyMedium,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),\n            )\n',
     '    Column(modifier = Modifier.fillMaxWidth()) {\n        if (mostrarIntro) {\n            Text(\n                text = "Esta fonte não tem configurações próprias. " +\n                    "Aqui ficam os ajustes do INKVERSE pra ela.",\n                style = MaterialTheme.typography.bodyMedium,\n                color = MaterialTheme.colorScheme.onSurfaceVariant,\n                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),\n            )\n        } else {\n            PreferenceGroupHeader(title = "INKVERSE")\n        }\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/details/SourcePreferencesScreen.kt',
     '            Spacer(Modifier.height(16.dp))\n        }\n    }\n\n    if (confirmarDesinstalar && pacote != null) {\n',
     '        Spacer(Modifier.height(16.dp))\n    }\n\n    if (confirmarDesinstalar && pacote != null) {\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/details/SourcePreferencesScreen.kt',
     '@Composable\nprivate fun ExtensionPreferencesContent(\n    load: suspend (savedDialogKey: String?) -> ExtensionPreferenceScreen,\n) {\n',
     '@Composable\nprivate fun ExtensionPreferencesContent(\n    itensExtras: (@Composable () -> Unit)? = null,\n    load: suspend (savedDialogKey: String?) -> ExtensionPreferenceScreen,\n) {\n'),
    ('app/src/main/java/eu/kanade/tachiyomi/ui/browse/extension/details/SourcePreferencesScreen.kt',
     '        val items = remember(preferenceScreen.version) { preferenceScreen.items() }\n        ScrollbarLazyColumn(contentPadding = contentPadding) {\n            items(items) { PreferenceRow(it) }\n        }\n',
     '        val items = remember(preferenceScreen.version) { preferenceScreen.items() }\n        ScrollbarLazyColumn(contentPadding = contentPadding) {\n            items(items) { PreferenceRow(it) }\n            // INKVERSE pacote 200: itens do app embaixo das\n            // configuracoes da fonte configuravel.\n            if (itensExtras != null) {\n                item(key = "inkverse-itens-fonte") {\n                    itensExtras()\n                }\n            }\n        }\n'),
    ('i18n/src/commonMain/moko-resources/base/strings.xml',
     '</resources>\n',
     '    <string name="ink_extensao_anime_anonimo_resumo">Pause watch history for this extension</string>\n    <string name="ink_extensao_anime_loja">Store</string>\n    <string name="ink_extensao_anime_versao_catalogo">Catalog version</string>\n    <string name="ink_extensao_anime_cookies_limpos">Cookies cleared.</string>\n    <string name="ink_extensao_anime_debug_copiado">Extension debug info copied.</string>\n    <string name="ink_extensao_anime_sem_fontes">No source from this extension loaded. It may have failed to load; check the extension and try again.</string>\n</resources>\n'),
    ('i18n/src/commonMain/moko-resources/pt-rBR/strings.xml',
     '</resources>\n',
     '    <string name="ink_extensao_anime_anonimo_resumo">Pausa o histórico de anime desta extensão</string>\n    <string name="ink_extensao_anime_loja">Loja</string>\n    <string name="ink_extensao_anime_versao_catalogo">Versão do catálogo</string>\n    <string name="ink_extensao_anime_cookies_limpos">Cookies limpos.</string>\n    <string name="ink_extensao_anime_debug_copiado">Informações de debug da extensão copiadas.</string>\n    <string name="ink_extensao_anime_sem_fontes">Nenhuma fonte desta extensão carregou. Ela pode ter dado erro ao carregar; confira a extensão e tente de novo.</string>\n</resources>\n'),
    ('i18n/src/commonMain/moko-resources/pt/strings.xml',
     '</resources>\n',
     '    <string name="ink_extensao_anime_anonimo_resumo">Pausa o histórico de anime desta extensão</string>\n    <string name="ink_extensao_anime_loja">Loja</string>\n    <string name="ink_extensao_anime_versao_catalogo">Versão do catálogo</string>\n    <string name="ink_extensao_anime_cookies_limpos">Cookies limpos.</string>\n    <string name="ink_extensao_anime_debug_copiado">Informações de debug da extensão copiadas.</string>\n    <string name="ink_extensao_anime_sem_fontes">Nenhuma fonte desta extensão carregou. Ela pode ter dado erro ao carregar; confira a extensão e tente de novo.</string>\n</resources>\n'),
    ('app/src/main/java/mihon/core/navigation/AppNavGraph.kt',
     'import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloadsScreen\n',
     'import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloadsScreen\nimport eu.kanade.tachiyomi.ui.browse.anime.AnimeExtensaoDetalhesScreen\n'),
]

NOVO_ARQUIVO = 'app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeExtensaoDetalhesScreen.kt'
CONTEUDO_NOVO = 'package eu.kanade.tachiyomi.ui.browse.anime\n\nimport android.content.Context\nimport android.content.Intent\nimport android.net.Uri\nimport android.provider.Settings\nimport android.widget.Toast\nimport androidx.compose.foundation.clickable\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.Row\nimport androidx.compose.foundation.layout.Spacer\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.lazy.LazyColumn\nimport androidx.compose.foundation.lazy.items\nimport androidx.compose.material3.AlertDialog\nimport androidx.compose.material3.HorizontalDivider\nimport androidx.compose.material3.Icon\nimport androidx.compose.material3.IconButton\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.OutlinedButton\nimport androidx.compose.material3.Text\nimport androidx.compose.material3.TextButton\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.platform.LocalContext\nimport androidx.compose.ui.text.style.TextAlign\nimport androidx.compose.ui.unit.dp\nimport eu.kanade.presentation.components.AppBar\nimport eu.kanade.presentation.components.AppBarActions\nimport eu.kanade.presentation.more.settings.widget.PreferenceGroupHeader\nimport eu.kanade.presentation.more.settings.widget.SwitchPreferenceWidget\nimport eu.kanade.presentation.more.settings.widget.TextPreferenceWidget\nimport eu.kanade.tachiyomi.animesource.online.AnimeHttpSource\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\nimport mihon.app.di.appGraph\nimport mihon.core.navigation.AnimeSourcePreferencesRoute\nimport mihon.core.navigation.LocalNavigator\nimport mihon.icons.materialsymbols.MaterialSymbols\nimport mihon.icons.materialsymbols.rounded.Eyeglasses2\nimport mihon.icons.materialsymbols.rounded.Public\nimport mihon.icons.materialsymbols.rounded.Settings\nimport okhttp3.HttpUrl.Companion.toHttpUrlOrNull\nimport tachiyomi.i18n.MR\nimport tachiyomi.presentation.core.components.material.Scaffold\nimport tachiyomi.presentation.core.i18n.stringResource\nimport tachiyomi.presentation.core.screens.LoadingScreen\n\n// INKVERSE pacote 200: detalhes da extensao de anime,\n// igual aos detalhes da extensao de manga: cabecalho com\n// icone/nome/pacote (toque copia o debug), versao, idioma\n// e loja, anonimo por extensao, fontes com\n// ativar/desativar e engrenagem, ativar/desativar todas,\n// limpar cookies, site, informacoes do app e\n// desinstalar com confirmacao.\n@Composable\nfun AnimeExtensaoDetalhesScreen(\n    pacote: String,\n    nome: String?,\n    siteUrl: String?,\n    repositorio: String?,\n    idioma: String?,\n    versaoCatalogo: String?,\n    iconeUrl: String?,\n    adulta: Boolean,\n) {\n    val context = LocalContext.current\n    val navigator = LocalNavigator.current\n    var carregou by remember { mutableStateOf(false) }\n    var fontes by remember {\n        mutableStateOf<List<FonteAnimeCarregada>>(emptyList())\n    }\n    var versaoInstalada by remember { mutableStateOf<String?>(null) }\n    var desativadas by remember { mutableStateOf<Set<String>>(emptySet()) }\n    var anonimo by remember { mutableStateOf(false) }\n    var confirmarDesinstalar by remember { mutableStateOf(false) }\n    val mensagemSemEndereco = stringResource(\n        MR.strings.ink_fonte_sem_endereco_webview,\n    )\n    val mensagemCookies = stringResource(\n        MR.strings.ink_extensao_anime_cookies_limpos,\n    )\n    val mensagemDebug = stringResource(\n        MR.strings.ink_extensao_anime_debug_copiado,\n    )\n    val titulo = nome ?: pacote\n\n    fun gravarDesativadas(novas: Set<String>) {\n        desativadas = novas\n        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)\n            .edit()\n            .putStringSet("fontes_desativadas", novas)\n            .apply()\n    }\n\n    fun alternarFonte(fonte: FonteAnimeCarregada, ativar: Boolean) {\n        val chave = "fonte:" + fonte.id\n        gravarDesativadas(\n            if (ativar) desativadas - chave else desativadas + chave,\n        )\n    }\n\n    LaunchedEffect(pacote) {\n        val lido = withContext(Dispatchers.IO) {\n            if (AnimeFontes.fontes.none { it.pacote == pacote }) {\n                AnimeFontes.carregar(context)\n            }\n            val versao = runCatching {\n                context.packageManager\n                    .getPackageInfo(pacote, 0).versionName\n            }.getOrNull()\n            Triple(\n                AnimeFontes.fontes.filter { it.pacote == pacote },\n                versao,\n                context.getSharedPreferences(\n                    PREFS_ANIME,\n                    Context.MODE_PRIVATE,\n                ).getStringSet("fontes_desativadas", emptySet())\n                    .orEmpty().toSet(),\n            )\n        }\n        fontes = lido.first\n        versaoInstalada = lido.second\n        desativadas = lido.third\n        anonimo = modoAnonimoExtensaoAtivo(context, pacote) &&\n            !modoAnonimoAtivo(context)\n        carregou = true\n    }\n\n    if (!carregou) {\n        LoadingScreen()\n        return\n    }\n\n    Scaffold(\n        topBar = { scrollBehavior ->\n            AppBar(\n                title = stringResource(MR.strings.label_extension_info),\n                navigateUp = navigator::pop,\n                actions = {\n                    AppBarActions(\n                        actions = listOf(\n                            AppBar.OverflowAction(\n                                title = stringResource(\n                                    MR.strings.action_enable_all,\n                                ),\n                                onClick = {\n                                    gravarDesativadas(\n                                        desativadas - fontes.map {\n                                            "fonte:" + it.id\n                                        }.toSet(),\n                                    )\n                                },\n                            ),\n                            AppBar.OverflowAction(\n                                title = stringResource(\n                                    MR.strings.action_disable_all,\n                                ),\n                                onClick = {\n                                    gravarDesativadas(\n                                        desativadas + fontes.map {\n                                            "fonte:" + it.id\n                                        },\n                                    )\n                                },\n                            ),\n                            AppBar.OverflowAction(\n                                title = stringResource(\n                                    MR.strings.pref_clear_cookies,\n                                ),\n                                onClick = {\n                                    limparCookiesExtensaoAnime(\n                                        context,\n                                        fontes,\n                                        siteUrl,\n                                    )\n                                    Toast.makeText(\n                                        context,\n                                        mensagemCookies,\n                                        Toast.LENGTH_SHORT,\n                                    ).show()\n                                },\n                            ),\n                        ),\n                    )\n                },\n                scrollBehavior = scrollBehavior,\n            )\n        },\n    ) { contentPadding ->\n        LazyColumn(\n            modifier = Modifier.fillMaxSize(),\n            contentPadding = contentPadding,\n        ) {\n            item(key = "cabecalho") {\n                Column(\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .clickable {\n                            copiarTexto(\n                                context,\n                                debugExtensaoAnime(\n                                    titulo = titulo,\n                                    pacote = pacote,\n                                    idioma = idioma,\n                                    versaoInstalada = versaoInstalada,\n                                    versaoCatalogo = versaoCatalogo,\n                                    repositorio = repositorio,\n                                    adulta = adulta,\n                                    fontes = fontes,\n                                ),\n                            )\n                            Toast.makeText(\n                                context,\n                                mensagemDebug,\n                                Toast.LENGTH_SHORT,\n                            ).show()\n                        }\n                        .padding(horizontal = 16.dp, vertical = 12.dp),\n                    horizontalAlignment = Alignment.CenterHorizontally,\n                ) {\n                    IconeExtensao(\n                        nome = titulo,\n                        iconeUrl = iconeUrl,\n                        pacoteInstalado = pacote,\n                    )\n                    Spacer(Modifier.height(8.dp))\n                    Text(\n                        text = titulo,\n                        style = MaterialTheme.typography.headlineSmall,\n                        textAlign = TextAlign.Center,\n                    )\n                    Text(\n                        text = pacote,\n                        style = MaterialTheme.typography.bodySmall,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                        textAlign = TextAlign.Center,\n                    )\n                    if (adulta) {\n                        Spacer(Modifier.height(6.dp))\n                        SeloAdultoAnime()\n                    }\n                }\n                Row(\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .padding(horizontal = 16.dp, vertical = 8.dp),\n                    horizontalArrangement = Arrangement.SpaceEvenly,\n                ) {\n                    InfoExtensaoAnime(\n                        rotulo = stringResource(\n                            MR.strings.ext_info_version,\n                        ),\n                        valor = versaoInstalada ?: "-",\n                    )\n                    InfoExtensaoAnime(\n                        rotulo = stringResource(\n                            MR.strings.ext_info_language,\n                        ),\n                        valor = rotuloIdioma(idioma.orEmpty()),\n                    )\n                    if (!versaoCatalogo.isNullOrBlank() &&\n                        versaoCatalogo != versaoInstalada\n                    ) {\n                        InfoExtensaoAnime(\n                            rotulo = stringResource(\n                                MR.strings\n                                    .ink_extensao_anime_versao_catalogo,\n                            ),\n                            valor = versaoCatalogo,\n                        )\n                    }\n                }\n                if (!repositorio.isNullOrBlank()) {\n                    TextPreferenceWidget(\n                        title = stringResource(\n                            MR.strings.ink_extensao_anime_loja,\n                        ),\n                        subtitle = repositorio,\n                    )\n                }\n                SwitchPreferenceWidget(\n                    title = stringResource(MR.strings.pref_incognito_mode),\n                    subtitle = stringResource(\n                        MR.strings.ink_extensao_anime_anonimo_resumo,\n                    ),\n                    icon = MaterialSymbols.Rounded.Eyeglasses2,\n                    checked = anonimo,\n                    onCheckedChanged = { ligado ->\n                        anonimo = ligado\n                        definirAnonimoExtensao(context, pacote, ligado)\n                    },\n                )\n                Row(\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .padding(horizontal = 16.dp, vertical = 8.dp),\n                    horizontalArrangement = Arrangement.spacedBy(12.dp),\n                ) {\n                    OutlinedButton(\n                        modifier = Modifier.weight(1f),\n                        onClick = { confirmarDesinstalar = true },\n                    ) {\n                        Text(stringResource(MR.strings.ext_uninstall))\n                    }\n                    OutlinedButton(\n                        modifier = Modifier.weight(1f),\n                        onClick = {\n                            runCatching {\n                                context.startActivity(\n                                    Intent(\n                                        Settings\n                                            .ACTION_APPLICATION_DETAILS_SETTINGS,\n                                    ).apply {\n                                        data = Uri.fromParts(\n                                            "package",\n                                            pacote,\n                                            null,\n                                        )\n                                    },\n                                )\n                            }\n                        },\n                    ) {\n                        Text(stringResource(MR.strings.ext_app_info))\n                    }\n                }\n                val primeiraHttp = fontes.firstNotNullOfOrNull {\n                    it.fonte as? AnimeHttpSource\n                }\n                TextPreferenceWidget(\n                    title = stringResource(\n                        MR.strings.ink_abrir_site_da_fonte,\n                    ),\n                    subtitle = runCatching {\n                        primeiraHttp?.getHomeUrl()\n                    }.getOrNull() ?: siteUrl,\n                    icon = MaterialSymbols.Rounded.Public,\n                    onPreferenceClick = {\n                        abrirWebViewFonteAnime(\n                            context = context,\n                            navigator = navigator,\n                            nome = titulo,\n                            fonteHttp = primeiraHttp,\n                            siteUrl = siteUrl,\n                            sourceId = fontes.firstOrNull()?.id,\n                            mensagemSemEndereco = mensagemSemEndereco,\n                        )\n                    },\n                )\n                HorizontalDivider()\n                PreferenceGroupHeader(\n                    title = stringResource(MR.strings.label_sources),\n                )\n                if (fontes.isEmpty()) {\n                    Text(\n                        text = stringResource(\n                            MR.strings.ink_extensao_anime_sem_fontes,\n                        ),\n                        style = MaterialTheme.typography.bodyMedium,\n                        color = MaterialTheme.colorScheme.onSurfaceVariant,\n                        modifier = Modifier.padding(\n                            horizontal = 16.dp,\n                            vertical = 8.dp,\n                        ),\n                    )\n                }\n            }\n            items(fontes, key = { it.id }) { fonte ->\n                Row(\n                    verticalAlignment = Alignment.CenterVertically,\n                    modifier = Modifier.fillMaxWidth(),\n                ) {\n                    Column(modifier = Modifier.weight(1f)) {\n                        SwitchPreferenceWidget(\n                            title = fonte.nome,\n                            subtitle = rotuloIdioma(fonte.idioma),\n                            checked = "fonte:" + fonte.id !in desativadas &&\n                                pacote !in desativadas,\n                            onCheckedChanged = { ativar ->\n                                alternarFonte(fonte, ativar)\n                            },\n                        )\n                    }\n                    IconButton(\n                        onClick = {\n                            navigator.push(\n                                AnimeSourcePreferencesRoute(\n                                    sourceId = fonte.id,\n                                    pacote = pacote,\n                                    nome = fonte.nome,\n                                    siteUrl = siteUrl,\n                                ),\n                            )\n                        },\n                    ) {\n                        Icon(\n                            imageVector = MaterialSymbols.Rounded.Settings,\n                            contentDescription = stringResource(\n                                MR.strings.ink_configuracoes_da_fonte,\n                            ),\n                            tint = MaterialTheme.colorScheme\n                                .onSurfaceVariant,\n                        )\n                    }\n                }\n            }\n        }\n    }\n\n    if (confirmarDesinstalar) {\n        AlertDialog(\n            onDismissRequest = { confirmarDesinstalar = false },\n            title = {\n                Text(stringResource(MR.strings.ext_confirm_uninstall))\n            },\n            text = {\n                Text(\n                    stringResource(\n                        MR.strings.ink_desinstalar_extensao_texto,\n                        titulo,\n                    ),\n                )\n            },\n            confirmButton = {\n                TextButton(\n                    onClick = {\n                        confirmarDesinstalar = false\n                        runCatching {\n                            context.startActivity(\n                                Intent(\n                                    Intent.ACTION_DELETE,\n                                    Uri.parse("package:" + pacote),\n                                ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),\n                            )\n                        }\n                    },\n                ) {\n                    Text(stringResource(MR.strings.ext_uninstall))\n                }\n            },\n            dismissButton = {\n                TextButton(\n                    onClick = { confirmarDesinstalar = false },\n                ) {\n                    Text(stringResource(MR.strings.ink_cancelar))\n                }\n            },\n        )\n    }\n}\n\n@Composable\nprivate fun InfoExtensaoAnime(rotulo: String, valor: String) {\n    Column(horizontalAlignment = Alignment.CenterHorizontally) {\n        Text(\n            text = valor,\n            style = MaterialTheme.typography.titleSmall,\n            textAlign = TextAlign.Center,\n        )\n        Text(\n            text = rotulo,\n            style = MaterialTheme.typography.bodySmall,\n            color = MaterialTheme.colorScheme.onSurfaceVariant,\n            textAlign = TextAlign.Center,\n        )\n    }\n}\n\nprivate fun debugExtensaoAnime(\n    titulo: String,\n    pacote: String,\n    idioma: String?,\n    versaoInstalada: String?,\n    versaoCatalogo: String?,\n    repositorio: String?,\n    adulta: Boolean,\n    fontes: List<FonteAnimeCarregada>,\n): String {\n    return buildString {\n        appendLine("Extension name: $titulo (lang: $idioma; package: $pacote)")\n        appendLine(\n            "Extension version: $versaoInstalada " +\n                "(catalog: $versaoCatalogo)",\n        )\n        appendLine("Content warning: " + if (adulta) "NSFW" else "SAFE")\n        appendLine("Repository: $repositorio")\n        fontes.forEach { fonte ->\n            appendLine(\n                "Source: " + fonte.nome + " (id: " + fonte.id +\n                    "; lang: " + fonte.idioma + ")",\n            )\n        }\n    }.trim()\n}\n\nprivate fun limparCookiesExtensaoAnime(\n    context: Context,\n    fontes: List<FonteAnimeCarregada>,\n    siteUrl: String?,\n) {\n    val urls = fontes.mapNotNull { it.fonte as? AnimeHttpSource }\n        .flatMap { fonte ->\n            listOf(\n                runCatching { fonte.baseUrl }.getOrNull(),\n                runCatching { fonte.getHomeUrl() }.getOrNull(),\n            )\n        }\n        .plus(siteUrl)\n        .filterNotNull()\n        .filter { it.isNotBlank() }\n        .distinct()\n    val jar = runCatching {\n        context.applicationContext.appGraph.networkHelper.cookieJar\n    }.getOrNull() ?: return\n    urls.forEach { url ->\n        url.toHttpUrlOrNull()?.let { jar.remove(it) }\n    }\n}\n'

SECAO_CHANGELOG = """
## INKVERSE pacote 200 — paridade mangá x anime (leva 8)

- Detalhes da extensão de anime igual aos do mangá:
  tocar na extensão instalada abre a tela com ícone,
  nome e pacote (tocar no cabeçalho copia o debug),
  versão instalada e do catálogo, idioma, loja, selo
  18+, fontes da extensão com ativar/desativar e
  engrenagem pras configurações de cada uma, ativar e
  desativar todas no menu, limpar cookies, abrir o
  site na WebView interna, informações do app e
  desinstalar com confirmação (biblioteca, histórico
  e downloads ficam).
- Anônimo por extensão de anime reusando a mesma
  preferência do mangá (incognitoExtensions, chave =
  pacote): ligado, assistir não grava histórico,
  assistido nem posição dos animes dessa extensão e a
  última fonte não é registrada.
- Itens do INKVERSE (qualidade desta fonte, site,
  cookies e desinstalar) também embaixo das
  configurações próprias da fonte configurável, sem
  duplicar os itens.
- WebView da fonte de anime com os cabeçalhos e o
  User-Agent dela, igual à de mangá: a rota ganhou
  campo próprio pro id de anime, então não confunde
  com mangá de mesmo id, e a tela continua só
  enviando cabeçalho pro host da página aberta.
  Textos novos nos três idiomas. Sem migração, sem
  apagar dado, função, biblioteca, histórico ou
  progresso.
"""

NOVIDADE_PT = (
    "- Extensão de anime agora tem tela de detalhes "
    "igual à dos mangás: toque numa extensão instalada "
    "pra ver versão, idioma, loja e as fontes dela, "
    "ativar ou desativar cada fonte (ou todas de uma "
    "vez), limpar os cookies, abrir o site, ver as "
    "informações do app e desinstalar com confirmação. "
    "Também dá pra ligar o modo anônimo só pra aquela "
    "extensão: assistir por ela não grava histórico nem "
    "posição. E os ajustes do INKVERSE (qualidade desta "
    "fonte, site e cookies) agora aparecem também "
    "embaixo das configurações próprias da fonte. O "
    "site da fonte abre na WebView do app já com os "
    "cabeçalhos dela, igual aos mangás, pra login e "
    "verificação funcionarem melhor.\n"
)

NOVIDADE_EN = (
    "- Anime extensions now have a details screen just "
    "like manga: tap an installed extension to see its "
    "version, language, store and sources, enable or "
    "disable each source (or all at once), clear "
    "cookies, open the website, see app info and "
    "uninstall with confirmation. You can also turn on "
    "incognito mode for that extension only: watching "
    "through it records no history or position. And the "
    "INKVERSE items (quality for this source, website "
    "and cookies) now also appear below the source's "
    "own settings. The source website opens in the "
    "in-app WebView with its own headers, just like "
    "manga, so login and verification work better.\n"
)


def main() -> int:
    changelog = RAIZ / "CHANGELOG.md"
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "## INKVERSE pacote 199" not in texto_changelog:
        print(
            "Pacote 200 abortado: a secao do pacote 199 "
            "ainda nao esta no CHANGELOG. Nada foi escrito."
        )
        return 1

    arquivos = {}

    def ler(caminho):
        if caminho not in arquivos:
            arquivos[caminho] = (RAIZ / caminho).read_text(
                encoding="utf-8"
            )
        return arquivos[caminho]

    for caminho, antigo, novo in EDICOES:
        texto = ler(caminho)
        if novo in texto:
            continue
        if texto.count(antigo) == 1:
            arquivos[caminho] = texto.replace(antigo, novo, 1)
        else:
            print(
                "Pacote 200 abortado: ancora nao unica ou "
                "ausente em " + caminho + ": " + antigo[:80]
            )
            return 1

    destino = RAIZ / NOVO_ARQUIVO
    if destino.exists():
        if destino.read_text(encoding="utf-8") != CONTEUDO_NOVO:
            print(
                "Pacote 200 abortado: arquivo novo ja existe "
                "diferente: " + NOVO_ARQUIVO
            )
            return 1
    else:
        arquivos[NOVO_ARQUIVO] = CONTEUDO_NOVO

    if "## INKVERSE pacote 200" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 200 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 200 abortado: NOVIDADES sem ancora en.")
            return 1
        novidades = novidades.replace(
            "### What improved\n",
            "### What improved\n" + NOVIDADE_EN,
            1,
        )
    arquivos["NOVIDADES.md"] = novidades

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 200 aplicado: detalhes da extensao de "
        "anime, anonimo por extensao, itens do INKVERSE "
        "na fonte configuravel e WebView com cabecalhos "
        "da fonte de anime."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
