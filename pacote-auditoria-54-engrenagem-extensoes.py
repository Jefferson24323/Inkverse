#!/usr/bin/env python3
# INKVERSE - auditoria 54: engrenagem de configuracoes em
# toda extensao de anime instalada (print dele 2026-12-29
# 00:34: Anikyuu, Anime Fire e Donghua no Sekai com
# engrenagem, DattebayoBR com bolinha roxa de check porque
# a extensao nao oferece tela propria; ele perguntou se da
# pra colocar a engrenagem nela tambem).
# Correcao: toda instalada mostra a engrenagem, em
# Extensoes e em Fontes, e o item "Configuracoes da fonte"
# aparece sempre nos menus da fonte e dos detalhes. Se a
# extensao oferece preferencias proprias, abre as dela
# (comportamento atual); se nao oferece (ou nem carregou),
# abre uma tela do INKVERSE com ajustes reais daquela
# fonte: qualidade preferida da fonte (vale na escolha
# automatica de video), abrir o site da fonte, limpar os
# cookies dela e desinstalar a extensao. Nada de botao
# morto. Lado manga intocado.
# Aplicar SO DEPOIS do pacote 53, na ordem da leva.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ROTAS = "core/navigation/src/main/kotlin/mihon/core/navigation/AppRoutes.kt"
NAV = "app/src/main/java/mihon/core/navigation/AppNavGraph.kt"
PREFS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/browse/"
    "extension/details/SourcePreferencesScreen.kt"
)
BROWSE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBrowseTab.kt"
FONTE = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeSourceScreen.kt"
DETALHES = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeDetailsScreen.kt"
VIDEOS = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeVideos.kt"
HISTORICO = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeHistorico.kt"

EDICOES = [
    (
        ROTAS,
        "rota leva pacote nome e site",
        r"""// INKVERSE: configurações de uma fonte de anime (engrenagem em Fontes).
@Serializable
data class AnimeSourcePreferencesRoute(val sourceId: Long) : NavKey
""",
        r"""// INKVERSE: configurações de uma fonte de anime (engrenagem em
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
""",
    ),
    (
        NAV,
        "nav passa pacote nome e site",
        r"""    entry<AnimeSourcePreferencesRoute> { route ->
        AnimeSourcePreferencesScreen(route.sourceId)
    }
""",
        r"""    entry<AnimeSourcePreferencesRoute> { route ->
        AnimeSourcePreferencesScreen(
            sourceId = route.sourceId,
            pacote = route.pacote,
            nome = route.nome,
            siteUrl = route.siteUrl,
        )
    }
""",
    ),
    (
        PREFS,
        "imports android da tela inkverse",
        r"""import android.content.Context
import android.content.SharedPreferences
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.EditText
import android.widget.LinearLayout
""",
        r"""import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.net.Uri
import android.view.ViewGroup
import android.view.WindowManager
import android.webkit.CookieManager
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.Toast
""",
    ),
    (
        PREFS,
        "imports compose da tela inkverse",
        r"""import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
""",
        r"""import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
""",
    ),
    (
        PREFS,
        "imports material3 da tela inkverse",
        r"""import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
""",
        r"""import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
""",
    ),
    (
        PREFS,
        "imports fonte http e carregada",
        r"""import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource
""",
        r"""import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
""",
    ),
    (
        PREFS,
        "import fonte carregada",
        r"""import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
""",
        r"""import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.FonteAnimeCarregada
""",
    ),
    (
        PREFS,
        "tela de configuracoes pra toda fonte",
        r"""@Composable
fun AnimeSourcePreferencesScreen(sourceId: Long) {
    val context = LocalContext.current
    ExtensionPreferencesContent { savedDialogKey ->
        if (AnimeFontes.fonte(sourceId) == null) {
            AnimeFontes.carregar(context)
        }
        val carregada = AnimeFontes.fonte(sourceId)
            ?: throw IllegalStateException("Fonte de anime não carregada.")
        val fonte = carregada.fonte as? ConfigurableAnimeSource
            ?: throw IllegalStateException("Esta fonte não tem configurações próprias.")
        // Reading a value loads the file, which shouldn't happen on the main thread
        val sourcePreferences = withContext(Dispatchers.IO) {
            fonte.getSourcePreferences().apply { all }
        }
        ExtensionPreferenceScreen(
            context = context,
            title = carregada.nome,
            sourcePreferences = sourcePreferences,
            dialogKey = savedDialogKey,
            setup = { screen -> fonte.setupPreferenceScreen(screen) },
            // Dominio/site e qualquer outra preferencia: a
            // instancia em cache leu o valor antigo ao nascer,
            // entao ela e recriada na proxima abertura da fonte.
            aoMudarPreferencia = { AnimeFontes.invalidar() },
        )
    }
}
""",
        r"""@Composable
fun AnimeSourcePreferencesScreen(
    sourceId: Long,
    pacote: String? = null,
    nome: String? = null,
    siteUrl: String? = null,
) {
    val context = LocalContext.current
    var carregada by remember { mutableStateOf<FonteAnimeCarregada?>(null) }
    var carregou by remember { mutableStateOf(false) }
    LaunchedEffect(sourceId, pacote) {
        carregada = withContext(Dispatchers.IO) {
            if (AnimeFontes.fonte(sourceId) == null) {
                AnimeFontes.carregar(context)
            }
            AnimeFontes.fonte(sourceId)
                ?: pacote?.let { pacoteFonte ->
                    AnimeFontes.fontes.firstOrNull { it.pacote == pacoteFonte }
                }
        }
        carregou = true
    }
    if (!carregou) {
        LoadingScreen()
        return
    }
    val atual = carregada
    val fonte = atual?.fonte as? ConfigurableAnimeSource
    if (atual == null || fonte == null) {
        // INKVERSE (auditoria 54): fonte sem configuracoes
        // proprias (ou que nem carregou) ganha a tela do
        // INKVERSE em vez de erro, pra engrenagem existir em
        // toda extensao instalada.
        AnimeSourcePreferencesInkverse(
            titulo = atual?.nome ?: nome ?: pacote ?: "Fonte de anime",
            pacote = atual?.pacote ?: pacote,
            siteUrl = siteUrl
                ?: (atual?.fonte as? AnimeHttpSource)?.baseUrl,
        )
        return
    }
    ExtensionPreferencesContent { savedDialogKey ->
        // Reading a value loads the file, which shouldn't happen on the main thread
        val sourcePreferences = withContext(Dispatchers.IO) {
            fonte.getSourcePreferences().apply { all }
        }
        ExtensionPreferenceScreen(
            context = context,
            title = atual.nome,
            sourcePreferences = sourcePreferences,
            dialogKey = savedDialogKey,
            setup = { screen -> fonte.setupPreferenceScreen(screen) },
            // Dominio/site e qualquer outra preferencia: a
            // instancia em cache leu o valor antigo ao nascer,
            // entao ela e recriada na proxima abertura da fonte.
            aoMudarPreferencia = { AnimeFontes.invalidar() },
        )
    }
}

// INKVERSE (auditoria 54): ajustes do app pra fonte que nao
// oferece tela propria. So acao real: qualidade preferida
// desta fonte, site da fonte, cookies dela e desinstalar.
@Composable
private fun AnimeSourcePreferencesInkverse(
    titulo: String,
    pacote: String?,
    siteUrl: String?,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val prefs = remember {
        context.getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
    }
    val chaveQualidade = "qualidade_fonte_" + (pacote ?: titulo)
    var qualidade by remember {
        mutableIntStateOf(prefs.getInt(chaveQualidade, 0))
    }
    var confirmarDesinstalar by remember { mutableStateOf(false) }
    val motivoErro = pacote?.let { pacoteFonte ->
        AnimeFontes.erros.firstOrNull { it.pacote == pacoteFonte }?.motivo
    }

    Scaffold(
        topBar = {
            AppBar(
                title = titulo,
                navigateUp = navigator::pop,
                scrollBehavior = it,
            )
        },
    ) { contentPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(contentPadding)
                .verticalScroll(rememberScrollState()),
        ) {
            Text(
                text = "Esta fonte não tem configurações próprias. " +
                    "Aqui ficam os ajustes do INKVERSE pra ela.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
            )
            if (motivoErro != null) {
                Text(
                    text = motivoErro,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.error,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp),
                )
            }
            Box(modifier = Modifier.padding(horizontal = 16.dp)) {
                PreferenceGroupHeader(title = "Qualidade preferida desta fonte")
            }
            Text(
                text = "Usada quando o app escolhe a qualidade sozinho " +
                    "nesta fonte, como em baixar próximos e retomar " +
                    "do histórico.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp),
            )
            val opcoes = listOf(
                0 to "Automática",
                480 to "480p",
                720 to "720p",
                1080 to "1080p",
            )
            for ((valor, rotulo) in opcoes) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            qualidade = valor
                            prefs.edit().putInt(chaveQualidade, valor).apply()
                        }
                        .padding(horizontal = 16.dp, vertical = 4.dp),
                ) {
                    RadioButton(
                        selected = qualidade == valor,
                        onClick = {
                            qualidade = valor
                            prefs.edit().putInt(chaveQualidade, valor).apply()
                        },
                    )
                    Text(
                        text = rotulo,
                        style = MaterialTheme.typography.bodyLarge,
                        modifier = Modifier.padding(top = 12.dp),
                    )
                }
            }
            if (!siteUrl.isNullOrBlank()) {
                PreferenceGroupHeader(title = "Site da fonte")
                TextPreferenceWidget(
                    title = "Abrir site da fonte",
                    subtitle = siteUrl,
                    onPreferenceClick = {
                        runCatching {
                            context.startActivity(
                                Intent(Intent.ACTION_VIEW, Uri.parse(siteUrl)),
                            )
                        }
                    },
                )
                TextPreferenceWidget(
                    title = "Limpar cookies desta fonte",
                    subtitle = "Útil quando o site pede login ou " +
                        "verificação de novo",
                    onPreferenceClick = {
                        limparCookiesFonte(siteUrl)
                        Toast.makeText(
                            context,
                            "Cookies desta fonte limpos.",
                            Toast.LENGTH_SHORT,
                        ).show()
                    },
                )
            }
            if (pacote != null) {
                PreferenceGroupHeader(title = "Extensão")
                TextPreferenceWidget(
                    title = "Desinstalar extensão",
                    subtitle = pacote,
                    onPreferenceClick = { confirmarDesinstalar = true },
                )
            }
            Spacer(Modifier.height(16.dp))
        }
    }

    if (confirmarDesinstalar && pacote != null) {
        AlertDialog(
            onDismissRequest = { confirmarDesinstalar = false },
            title = { Text("Desinstalar extensão?") },
            text = {
                Text(
                    "A fonte some do app. Animes salvos dela " +
                        "continuam na biblioteca.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        confirmarDesinstalar = false
                        runCatching {
                            context.startActivity(
                                Intent(
                                    Intent.ACTION_DELETE,
                                    Uri.parse("package:" + pacote),
                                ),
                            )
                        }
                    },
                ) {
                    Text("Desinstalar")
                }
            },
            dismissButton = {
                TextButton(onClick = { confirmarDesinstalar = false }) {
                    Text("Cancelar")
                }
            },
        )
    }
}

private fun limparCookiesFonte(siteUrl: String) {
    runCatching {
        val manager = CookieManager.getInstance()
        val cookies = manager.getCookie(siteUrl) ?: return
        cookies.split(";").forEach { parte ->
            val nomeCookie = parte.substringBefore("=").trim()
            if (nomeCookie.isNotEmpty()) {
                manager.setCookie(
                    siteUrl,
                    nomeCookie +
                        "=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Path=/",
                )
            }
        }
        manager.flush()
    }
}
""",
    ),
    (
        BROWSE,
        "remove import configuravel sem uso",
        r"""import eu.kanade.presentation.components.TabContent
import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource
import kotlinx.coroutines.CoroutineScope
""",
        r"""import eu.kanade.presentation.components.TabContent
import kotlinx.coroutines.CoroutineScope
""",
    ),
    (
        BROWSE,
        "remove import check sem uso",
        r"""import mihon.icons.materialsymbols.rounded.TravelExplore
import mihon.icons.materialsymbols.roundedfilled.CheckCircle
import mihon.icons.materialsymbols.roundedfilled.Keep
""",
        r"""import mihon.icons.materialsymbols.rounded.TravelExplore
import mihon.icons.materialsymbols.roundedfilled.Keep
""",
    ),
    (
        BROWSE,
        "fonte leva site do catalogo",
        r"""    // Engrenagem só aparece se a fonte tiver configurações próprias.
    val configuravel: Boolean = false,
""",
        r"""    // Site da fonte no catalogo, pra tela de configuracoes
    // do INKVERSE (auditoria 54).
    val siteUrl: String? = null,
""",
    ),
    (
        BROWSE,
        "carregada leva site do catalogo",
        r"""                fonteId = carregada.id,
                configuravel = carregada.fonte is ConfigurableAnimeSource,
""",
        r"""                fonteId = carregada.id,
                siteUrl = doCatalogo?.siteUrl,
""",
    ),
    (
        BROWSE,
        "com erro leva site do catalogo",
        r"""                iconeUrl = doCatalogo?.iconeUrl,
                erro = falha.motivo,
""",
        r"""                iconeUrl = doCatalogo?.iconeUrl,
                siteUrl = doCatalogo?.siteUrl,
                erro = falha.motivo,
""",
    ),
    (
        BROWSE,
        "engrenagem sempre em fontes",
        r"""        if (fonte.configuravel) {
            IconButton(
                onClick = {
                    fonte.fonteId?.let { id ->
                        navigator.push(AnimeSourcePreferencesRoute(id))
                    }
                },
            ) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Settings,
                    contentDescription = "Configurações da fonte",
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
""",
        r"""        // INKVERSE (auditoria 54): engrenagem em toda fonte
        // instalada, tenha ela configuracoes proprias ou nao.
        IconButton(
            onClick = {
                navigator.push(
                    AnimeSourcePreferencesRoute(
                        sourceId = fonte.fonteId ?: 0L,
                        pacote = fonte.pacote,
                        nome = fonte.nome,
                        siteUrl = fonte.siteUrl,
                    ),
                )
            },
        ) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Settings,
                contentDescription = "Configurações da fonte",
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
""",
    ),
    (
        BROWSE,
        "engrenagem sempre em extensoes",
        r"""            versaoInstalada != null && !temAtualizacao -> {
                // Instalada: engrenagem de configuracoes da
                // fonte, igual ao manga; sem configuracoes,
                // o check de instalada.
                val configuravel = estado.fontesCarregadas.firstOrNull {
                    it.pacote == extensao.pacote &&
                        it.fonte is ConfigurableAnimeSource
                }
                if (configuravel != null) {
                    IconButton(
                        onClick = {
                            navigator.push(
                                AnimeSourcePreferencesRoute(configuravel.id),
                            )
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Settings,
                            contentDescription = "Configurações da fonte",
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                } else {
                    Box(
                        modifier = Modifier.size(48.dp),
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                            contentDescription = "Instalada",
                            tint = MaterialTheme.colorScheme.primary,
                        )
                    }
                }
            }
""",
        r"""            versaoInstalada != null && !temAtualizacao -> {
                // INKVERSE (auditoria 54): instalada sempre com
                // engrenagem, igual as outras; fonte sem
                // configuracoes proprias abre a tela do
                // INKVERSE em vez da bolinha de check.
                val carregada = estado.fontesCarregadas.firstOrNull {
                    it.pacote == extensao.pacote
                }
                IconButton(
                    onClick = {
                        navigator.push(
                            AnimeSourcePreferencesRoute(
                                sourceId = carregada?.id ?: 0L,
                                pacote = extensao.pacote,
                                nome = extensao.nome,
                                siteUrl = extensao.siteUrl,
                            ),
                        )
                    },
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Settings,
                        contentDescription = "Configurações da fonte",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
""",
    ),
    (
        BROWSE,
        "engrenagem tambem com atualizacao",
        r"""            else -> {
                IconButton(
                    onClick = {
                        if (temAtualizacao && extensao.conflitoAssinatura) {
                            mostrarConflito = true
                        } else {
                            estado.instalar(context, escopo, extensao)
                        }
                    },
                ) {
""",
        r"""            else -> {
                // INKVERSE (auditoria 54): instalada com
                // atualizacao esperando mantem a engrenagem
                // do lado do botao de atualizar.
                if (versaoInstalada != null) {
                    val carregada = estado.fontesCarregadas.firstOrNull {
                        it.pacote == extensao.pacote
                    }
                    IconButton(
                        onClick = {
                            navigator.push(
                                AnimeSourcePreferencesRoute(
                                    sourceId = carregada?.id ?: 0L,
                                    pacote = extensao.pacote,
                                    nome = extensao.nome,
                                    siteUrl = extensao.siteUrl,
                                ),
                            )
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Settings,
                            contentDescription = "Configurações da fonte",
                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
                IconButton(
                    onClick = {
                        if (temAtualizacao && extensao.conflitoAssinatura) {
                            mostrarConflito = true
                        } else {
                            estado.instalar(context, escopo, extensao)
                        }
                    },
                ) {
""",
    ),
    (
        FONTE,
        "menu da fonte sempre com configuracoes",
        r"""                    if (carregada?.fonte is ConfigurableAnimeSource) {
                        DropdownMenuItem(
                            text = { Text("Configurações da fonte") },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Settings,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuFonteAberto = false
                                navigator.push(AnimeSourcePreferencesRoute(fonteId))
                            },
                        )
                    }
""",
        r"""                    // INKVERSE (auditoria 54): configuracoes
                    // sempre no menu, com tela do INKVERSE
                    // quando a fonte nao tem a propria.
                    DropdownMenuItem(
                        text = { Text("Configurações da fonte") },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Settings,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuFonteAberto = false
                            navigator.push(
                                AnimeSourcePreferencesRoute(
                                    sourceId = fonteId,
                                    pacote = carregada?.pacote,
                                    nome = carregada?.nome,
                                ),
                            )
                        },
                    )
""",
    ),
    (
        DETALHES,
        "menu dos detalhes sempre com configuracoes",
        r"""                    if (carregada?.fonte is ConfigurableAnimeSource) {
                        DropdownMenuItem(
                            text = { Text("Configurações da fonte") },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Settings,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                navigator.push(
                                    AnimeSourcePreferencesRoute(fonteId),
                                )
                            },
                        )
                    }
""",
        r"""                    // INKVERSE (auditoria 54): configuracoes
                    // sempre no menu, com tela do INKVERSE
                    // quando a fonte nao tem a propria.
                    DropdownMenuItem(
                        text = { Text("Configurações da fonte") },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Settings,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuDetalhesAberto = false
                            navigator.push(
                                AnimeSourcePreferencesRoute(
                                    sourceId = fonteId,
                                    pacote = carregada?.pacote,
                                    nome = carregada?.nome,
                                ),
                            )
                        },
                    )
""",
    ),
    (
        FONTE,
        "remove import configuravel sem uso na fonte",
        r"""import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
""",
        r"""import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.AnimeFilter
""",
    ),
    (
        DETALHES,
        "remove import configuravel sem uso nos detalhes",
        r"""import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.ConfigurableAnimeSource
import eu.kanade.tachiyomi.animesource.model.FetchType
""",
        r"""import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.FetchType
""",
    ),
    (
        VIDEOS,
        "qualidade preferida da fonte",
        r"""fun escolherVideoAutomatico(
""",
        r"""// INKVERSE (auditoria 54): qualidade preferida guardada
// na tela de configuracoes da fonte (engrenagem). Zero ou
// ausente = automatica, sem preferencia da fonte.
fun qualidadePreferidaDaFonte(context: Context, pacote: String?): Int? {
    if (pacote.isNullOrBlank()) return null
    return context
        .getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
        .getInt("qualidade_fonte_" + pacote, 0)
        .takeIf { it > 0 }
}

fun escolherVideoAutomatico(
""",
    ),
    (
        DETALHES,
        "baixar proximos usa qualidade da fonte",
        r"""                val (servidor, qualidade) = escolhaVideoLembrada(context)
""",
        r"""                val (servidor, qualidade) =
                    escolhaVideoLembrada(context, atual.pacote)
""",
    ),
    (
        DETALHES,
        "escolha lembrada com qualidade da fonte",
        r"""private fun escolhaVideoLembrada(
    context: Context,
): Pair<String?, Int?> {
    val prefs = context.getSharedPreferences(
        "inkverse_anime",
        Context.MODE_PRIVATE,
    )
    val servidor = prefs.getString("download_servidor", null)
        ?: prefs.getString("assistir_servidor", null)
    val qualidade = prefs.getInt("download_qualidade", -1)
""",
        r"""private fun escolhaVideoLembrada(
    context: Context,
    pacoteFonte: String? = null,
): Pair<String?, Int?> {
    val prefs = context.getSharedPreferences(
        "inkverse_anime",
        Context.MODE_PRIVATE,
    )
    val servidor = prefs.getString("download_servidor", null)
        ?: prefs.getString("assistir_servidor", null)
    // INKVERSE (auditoria 54): qualidade preferida desta
    // fonte (engrenagem) manda na escolha automatica.
    val qualidade = qualidadePreferidaDaFonte(context, pacoteFonte)
        ?: prefs.getInt("download_qualidade", -1)
""",
    ),
    (
        HISTORICO,
        "historico usa qualidade da fonte",
        r"""                    servidorPreferido = null,
                    qualidadePreferida = null,
                    evitarLocal = true,
""",
        r"""                    servidorPreferido = null,
                    qualidadePreferida = qualidadePreferidaDaFonte(
                        context,
                        carregada.pacote,
                    ),
                    evitarLocal = true,
""",
    ),
]


def main() -> int:
    for arquivo, nome, antes, depois in EDICOES:
        destino = RAIZ / arquivo
        if not destino.exists():
            print("ERRO: arquivo nao encontrado:", arquivo)
            return 1
        texto = destino.read_text(encoding="utf-8")
        if depois in texto:
            print("ja aplicado, pulando:", nome)
            continue
        if antes not in texto:
            print("ERRO: ancora nao encontrada em", arquivo, ":", nome)
            return 1
        destino.write_text(texto.replace(antes, depois, 1), encoding="utf-8")
        print("aplicado:", nome)
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
