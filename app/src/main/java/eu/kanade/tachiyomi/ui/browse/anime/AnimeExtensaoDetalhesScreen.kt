package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.Settings
import android.widget.Toast
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import eu.kanade.presentation.components.AppBar
import eu.kanade.presentation.components.AppBarActions
import eu.kanade.presentation.more.settings.widget.PreferenceGroupHeader
import eu.kanade.presentation.more.settings.widget.SwitchPreferenceWidget
import eu.kanade.presentation.more.settings.widget.TextPreferenceWidget
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.core.navigation.AnimeSourcePreferencesRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Eyeglasses2
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Settings
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.components.material.Scaffold
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.screens.LoadingScreen

// INKVERSE pacote 200: detalhes da extensao de anime,
// igual aos detalhes da extensao de manga: cabecalho com
// icone/nome/pacote (toque copia o debug), versao, idioma
// e loja, anonimo por extensao, fontes com
// ativar/desativar e engrenagem, ativar/desativar todas,
// limpar cookies, site, informacoes do app e
// desinstalar com confirmacao.
@Composable
fun AnimeExtensaoDetalhesScreen(
    pacote: String,
    nome: String?,
    siteUrl: String?,
    repositorio: String?,
    idioma: String?,
    versaoCatalogo: String?,
    iconeUrl: String?,
    adulta: Boolean,
) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    var carregou by remember { mutableStateOf(false) }
    var fontes by remember {
        mutableStateOf<List<FonteAnimeCarregada>>(emptyList())
    }
    var versaoInstalada by remember { mutableStateOf<String?>(null) }
    var desativadas by remember { mutableStateOf<Set<String>>(emptySet()) }
    var anonimo by remember { mutableStateOf(false) }
    var confirmarDesinstalar by remember { mutableStateOf(false) }
    val mensagemSemEndereco = stringResource(
        MR.strings.ink_fonte_sem_endereco_webview,
    )
    val mensagemCookies = stringResource(
        MR.strings.ink_extensao_anime_cookies_limpos,
    )
    val mensagemDebug = stringResource(
        MR.strings.ink_extensao_anime_debug_copiado,
    )
    val titulo = nome ?: pacote

    fun gravarDesativadas(novas: Set<String>) {
        desativadas = novas
        context.getSharedPreferences(PREFS_ANIME, Context.MODE_PRIVATE)
            .edit()
            .putStringSet("fontes_desativadas", novas)
            .apply()
    }

    fun alternarFonte(fonte: FonteAnimeCarregada, ativar: Boolean) {
        val chave = "fonte:" + fonte.id
        gravarDesativadas(
            if (ativar) desativadas - chave else desativadas + chave,
        )
    }

    LaunchedEffect(pacote) {
        val lido = withContext(Dispatchers.IO) {
            if (AnimeFontes.fontes.none { it.pacote == pacote }) {
                AnimeFontes.carregar(context)
            }
            val versao = runCatching {
                context.packageManager
                    .getPackageInfo(pacote, 0).versionName
            }.getOrNull()
            Triple(
                AnimeFontes.fontes.filter { it.pacote == pacote },
                versao,
                context.getSharedPreferences(
                    PREFS_ANIME,
                    Context.MODE_PRIVATE,
                ).getStringSet("fontes_desativadas", emptySet())
                    .orEmpty().toSet(),
            )
        }
        fontes = lido.first
        versaoInstalada = lido.second
        desativadas = lido.third
        anonimo = modoAnonimoExtensaoAtivo(context, pacote) &&
            !modoAnonimoAtivo(context)
        carregou = true
    }

    if (!carregou) {
        LoadingScreen()
        return
    }

    Scaffold(
        topBar = { scrollBehavior ->
            AppBar(
                title = stringResource(MR.strings.label_extension_info),
                navigateUp = navigator::pop,
                actions = {
                    AppBarActions(
                        actions = listOf(
                            AppBar.OverflowAction(
                                title = stringResource(
                                    MR.strings.action_enable_all,
                                ),
                                onClick = {
                                    gravarDesativadas(
                                        desativadas - fontes.map {
                                            "fonte:" + it.id
                                        }.toSet(),
                                    )
                                },
                            ),
                            AppBar.OverflowAction(
                                title = stringResource(
                                    MR.strings.action_disable_all,
                                ),
                                onClick = {
                                    gravarDesativadas(
                                        desativadas + fontes.map {
                                            "fonte:" + it.id
                                        },
                                    )
                                },
                            ),
                            AppBar.OverflowAction(
                                title = stringResource(
                                    MR.strings.pref_clear_cookies,
                                ),
                                onClick = {
                                    limparCookiesExtensaoAnime(
                                        context,
                                        fontes,
                                        siteUrl,
                                    )
                                    Toast.makeText(
                                        context,
                                        mensagemCookies,
                                        Toast.LENGTH_SHORT,
                                    ).show()
                                },
                            ),
                        ),
                    )
                },
                scrollBehavior = scrollBehavior,
            )
        },
    ) { contentPadding ->
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = contentPadding,
        ) {
            item(key = "cabecalho") {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            copiarTexto(
                                context,
                                debugExtensaoAnime(
                                    titulo = titulo,
                                    pacote = pacote,
                                    idioma = idioma,
                                    versaoInstalada = versaoInstalada,
                                    versaoCatalogo = versaoCatalogo,
                                    repositorio = repositorio,
                                    adulta = adulta,
                                    fontes = fontes,
                                ),
                            )
                            Toast.makeText(
                                context,
                                mensagemDebug,
                                Toast.LENGTH_SHORT,
                            ).show()
                        }
                        .padding(horizontal = 16.dp, vertical = 12.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    IconeExtensao(
                        nome = titulo,
                        iconeUrl = iconeUrl,
                        pacoteInstalado = pacote,
                    )
                    Spacer(Modifier.height(8.dp))
                    Text(
                        text = titulo,
                        style = MaterialTheme.typography.headlineSmall,
                        textAlign = TextAlign.Center,
                    )
                    Text(
                        text = pacote,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        textAlign = TextAlign.Center,
                    )
                    if (adulta) {
                        Spacer(Modifier.height(6.dp))
                        SeloAdultoAnime()
                    }
                }
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                    horizontalArrangement = Arrangement.SpaceEvenly,
                ) {
                    InfoExtensaoAnime(
                        rotulo = stringResource(
                            MR.strings.ext_info_version,
                        ),
                        valor = versaoInstalada ?: "-",
                    )
                    InfoExtensaoAnime(
                        rotulo = stringResource(
                            MR.strings.ext_info_language,
                        ),
                        valor = rotuloIdioma(idioma.orEmpty()),
                    )
                    if (!versaoCatalogo.isNullOrBlank() &&
                        versaoCatalogo != versaoInstalada
                    ) {
                        InfoExtensaoAnime(
                            rotulo = stringResource(
                                MR.strings
                                    .ink_extensao_anime_versao_catalogo,
                            ),
                            valor = versaoCatalogo,
                        )
                    }
                }
                if (!repositorio.isNullOrBlank()) {
                    TextPreferenceWidget(
                        title = stringResource(
                            MR.strings.ink_extensao_anime_loja,
                        ),
                        subtitle = repositorio,
                    )
                }
                SwitchPreferenceWidget(
                    title = stringResource(MR.strings.pref_incognito_mode),
                    subtitle = stringResource(
                        MR.strings.ink_extensao_anime_anonimo_resumo,
                    ),
                    icon = MaterialSymbols.Rounded.Eyeglasses2,
                    checked = anonimo,
                    onCheckedChanged = { ligado ->
                        anonimo = ligado
                        definirAnonimoExtensao(context, pacote, ligado)
                    },
                )
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    OutlinedButton(
                        modifier = Modifier.weight(1f),
                        onClick = { confirmarDesinstalar = true },
                    ) {
                        Text(stringResource(MR.strings.ext_uninstall))
                    }
                    OutlinedButton(
                        modifier = Modifier.weight(1f),
                        onClick = {
                            runCatching {
                                context.startActivity(
                                    Intent(
                                        Settings
                                            .ACTION_APPLICATION_DETAILS_SETTINGS,
                                    ).apply {
                                        data = Uri.fromParts(
                                            "package",
                                            pacote,
                                            null,
                                        )
                                    },
                                )
                            }
                        },
                    ) {
                        Text(stringResource(MR.strings.ext_app_info))
                    }
                }
                val primeiraHttp = fontes.firstNotNullOfOrNull {
                    it.fonte as? AnimeHttpSource
                }
                TextPreferenceWidget(
                    title = stringResource(
                        MR.strings.ink_abrir_site_da_fonte,
                    ),
                    subtitle = runCatching {
                        primeiraHttp?.getHomeUrl()
                    }.getOrNull() ?: siteUrl,
                    icon = MaterialSymbols.Rounded.Public,
                    onPreferenceClick = {
                        abrirWebViewFonteAnime(
                            context = context,
                            navigator = navigator,
                            nome = titulo,
                            fonteHttp = primeiraHttp,
                            siteUrl = siteUrl,
                            sourceId = fontes.firstOrNull()?.id,
                            mensagemSemEndereco = mensagemSemEndereco,
                        )
                    },
                )
                HorizontalDivider()
                // INKVERSE pacote 227: tipo e
                // capacidades do contrato do Play
                // (pacote 226) nos detalhes.
                PreferenceGroupHeader(
                    title = stringResource(
                        MR.strings.ink_play_suporta,
                    ),
                )
                Column(
                    modifier = Modifier.padding(
                        horizontal = 16.dp,
                        vertical = 8.dp,
                    ),
                ) {
                    SelosCapacidadesPlay()
                }
                HorizontalDivider()
                PreferenceGroupHeader(
                    title = stringResource(MR.strings.label_sources),
                )
                if (fontes.isEmpty()) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_extensao_anime_sem_fontes,
                        ),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(
                            horizontal = 16.dp,
                            vertical = 8.dp,
                        ),
                    )
                }
            }
            items(fontes, key = { it.id }) { fonte ->
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        SwitchPreferenceWidget(
                            title = fonte.nome,
                            subtitle = rotuloIdioma(fonte.idioma),
                            checked = "fonte:" + fonte.id !in desativadas &&
                                pacote !in desativadas,
                            onCheckedChanged = { ativar ->
                                alternarFonte(fonte, ativar)
                            },
                        )
                    }
                    IconButton(
                        onClick = {
                            navigator.push(
                                AnimeSourcePreferencesRoute(
                                    sourceId = fonte.id,
                                    pacote = pacote,
                                    nome = fonte.nome,
                                    siteUrl = siteUrl,
                                ),
                            )
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Settings,
                            contentDescription = stringResource(
                                MR.strings.ink_configuracoes_da_fonte,
                            ),
                            tint = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
            }
        }
    }

    if (confirmarDesinstalar) {
        AlertDialog(
            onDismissRequest = { confirmarDesinstalar = false },
            title = {
                Text(stringResource(MR.strings.ext_confirm_uninstall))
            },
            text = {
                Text(
                    stringResource(
                        MR.strings.ink_desinstalar_extensao_texto,
                        titulo,
                    ),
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
                                ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
                            )
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ext_uninstall))
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { confirmarDesinstalar = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
}

@Composable
private fun InfoExtensaoAnime(rotulo: String, valor: String) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Text(
            text = valor,
            style = MaterialTheme.typography.titleSmall,
            textAlign = TextAlign.Center,
        )
        Text(
            text = rotulo,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            textAlign = TextAlign.Center,
        )
    }
}

private fun debugExtensaoAnime(
    titulo: String,
    pacote: String,
    idioma: String?,
    versaoInstalada: String?,
    versaoCatalogo: String?,
    repositorio: String?,
    adulta: Boolean,
    fontes: List<FonteAnimeCarregada>,
): String {
    return buildString {
        appendLine("Extension name: $titulo (lang: $idioma; package: $pacote)")
        appendLine(
            "Extension version: $versaoInstalada " +
                "(catalog: $versaoCatalogo)",
        )
        appendLine("Content warning: " + if (adulta) "NSFW" else "SAFE")
        appendLine("Repository: $repositorio")
        fontes.forEach { fonte ->
            appendLine(
                "Source: " + fonte.nome + " (id: " + fonte.id +
                    "; lang: " + fonte.idioma + ")",
            )
        }
    }.trim()
}

private fun limparCookiesExtensaoAnime(
    context: Context,
    fontes: List<FonteAnimeCarregada>,
    siteUrl: String?,
) {
    val urls = fontes.mapNotNull { it.fonte as? AnimeHttpSource }
        .flatMap { fonte ->
            listOf(
                runCatching { fonte.baseUrl }.getOrNull(),
                runCatching { fonte.getHomeUrl() }.getOrNull(),
            )
        }
        .plus(siteUrl)
        .filterNotNull()
        .filter { it.isNotBlank() }
        .distinct()
    val jar = runCatching {
        context.applicationContext.appGraph.networkHelper.cookieJar
    }.getOrNull() ?: return
    urls.forEach { url ->
        url.toHttpUrlOrNull()?.let { jar.remove(it) }
    }
}
