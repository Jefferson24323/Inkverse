package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import eu.kanade.presentation.more.settings.Preference
import eu.kanade.presentation.more.settings.PreferenceScaffold
import eu.kanade.tachiyomi.BuildConfig
import eu.kanade.tachiyomi.extension.model.Extension
import eu.kanade.tachiyomi.util.system.copyToClipboard
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import mihon.app.di.appGraph
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.ContentCopy
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Share
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.util.Locale

// INKVERSE pacote 81 (item 43 do PDF de sugestoes): tela de
// diagnostico em Configuracoes -> Avancado, em linguagem
// simples, com o estado do que mais quebra: fontes instaladas
// e com erro, repositorios de anime lendo ou nao, downloads
// e espaco, contagens da biblioteca de animes e de mangas,
// versao do app e do Android e os erros conhecidos agora.
// Copiar/compartilhar manda o mesmo relatorio em texto, sem
// dado pessoal alem do que ja aparece na tela. Contagens
// diretas no banco, sem carregar a biblioteca inteira.

private data class RepositorioDiagnostico(
    val nome: String,
    val extensoes: Int?,
    val erro: String?,
)

private data class DiagnosticoApp(
    val animesBiblioteca: Long,
    val episodiosAssistidos: Long,
    val historicoAnimes: Long,
    val mangasBiblioteca: Int,
    val extensoesAnimeInstaladas: Int,
    val fontesAnimeCarregadas: Int,
    val errosFontesAnime: List<ErroExtensaoAnime>,
    val fontesMangaCarregadas: Int,
    val fontesMangaComErro: List<Pair<String, String>>,
    val repositorios: List<RepositorioDiagnostico>?,
    val downloadsConcluidos: Int,
    val downloadsNaFila: Int,
    val downloadsComErro: List<Pair<String, String>>,
    val espacoUsadoBytes: Long,
    val espacoLivreBytes: Long,
)

@Composable
fun DiagnosticoScreen() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    var diagnostico by remember { mutableStateOf<DiagnosticoApp?>(null) }
    var recarregar by remember { mutableIntStateOf(0) }

    LaunchedEffect(recarregar) {
        diagnostico = null
        val base = runCatching { coletarDiagnostico(context) }.getOrNull()
        diagnostico = base
        if (base != null) {
            // Repositorios por ultimo: conferir cada loja leva
            // rede e pode demorar, a tela ja mostra o resto.
            val repositorios = conferirRepositorios(context)
            diagnostico = base.copy(repositorios = repositorios)
        }
    }

    val dados = diagnostico
    val relatorio = if (dados == null) null else montarRelatorio(dados)

    PreferenceScaffold(
        titleRes = MR.strings.ink_diagnostico,
        onBackPressed = navigator::pop,
        actions = {
            IconButton(onClick = { recarregar++ }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Refresh,
                    contentDescription = stringResource(
                        MR.strings.ink_diagnostico_atualizar,
                    ),
                )
            }
        },
        itemsProvider = {
            if (dados == null || relatorio == null) {
                listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_conferindo,
                        ),
                    ),
                )
            } else {
                gruposDiagnostico(
                    dados = dados,
                    onCopiar = {
                        context.copyToClipboard(
                            stringResource(MR.strings.ink_diagnostico),
                            relatorio,
                        )
                        context.toast(
                            MR.strings.ink_diagnostico_relatorio_copiado,
                        )
                    },
                    onCompartilhar = {
                        val intent = Intent(Intent.ACTION_SEND).apply {
                            type = "text/plain"
                            putExtra(Intent.EXTRA_TEXT, relatorio)
                        }
                        runCatching {
                            context.startActivity(
                                Intent.createChooser(intent, null),
                            )
                        }
                    },
                )
            }
        },
    )
}

@Composable
private fun gruposDiagnostico(
    dados: DiagnosticoApp,
    onCopiar: () -> Unit,
    onCompartilhar: () -> Unit,
): List<Preference> {
    val erros = errosConhecidos(dados)
    return listOf(
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_relatorio),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_copiar,
                    ),
                    subtitle = stringResource(
                        MR.strings.ink_diagnostico_relatorio_explicacao,
                    ),
                    widget = {
                        IconButton(onClick = onCopiar) {
                            Icon(
                                imageVector =
                                MaterialSymbols.Rounded.ContentCopy,
                                tint = MaterialTheme.colorScheme.primary,
                                contentDescription = stringResource(
                                    MR.strings.ink_diagnostico_copiar,
                                ),
                            )
                        }
                    },
                    onClick = onCopiar,
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_compartilhar,
                    ),
                    widget = {
                        IconButton(onClick = onCompartilhar) {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Share,
                                tint = MaterialTheme.colorScheme.primary,
                                contentDescription = stringResource(
                                    MR.strings.ink_diagnostico_compartilhar,
                                ),
                            )
                        }
                    },
                    onClick = onCompartilhar,
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_app_aparelho),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_versao_app,
                    ),
                    subtitle = BuildConfig.VERSION_NAME,
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_versao_android,
                    ),
                    subtitle = Build.VERSION.RELEASE +
                        " (SDK " + Build.VERSION.SDK_INT + ")",
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_modelo,
                    ),
                    subtitle = Build.MANUFACTURER + " " + Build.MODEL,
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_biblioteca),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_animes_biblioteca,
                    ),
                    subtitle = formatarNumero(dados.animesBiblioteca),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_mangas_biblioteca,
                    ),
                    subtitle = formatarNumero(
                        dados.mangasBiblioteca.toLong(),
                    ),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_episodios_assistidos,
                    ),
                    subtitle = formatarNumero(dados.episodiosAssistidos),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_historico_animes,
                    ),
                    subtitle = formatarNumero(dados.historicoAnimes),
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_fontes_anime),
            preferenceItems = buildList {
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings
                                .ink_diagnostico_extensoes_instaladas,
                        ),
                        subtitle = dados.extensoesAnimeInstaladas.toString(),
                    ),
                )
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_fontes_carregadas,
                        ),
                        subtitle = dados.fontesAnimeCarregadas.toString(),
                    ),
                )
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_fontes_com_erro,
                        ),
                        subtitle = dados.errosFontesAnime.size.toString(),
                    ),
                )
                for (erro in dados.errosFontesAnime) {
                    add(
                        Preference.PreferenceItem.TextPreference(
                            title = erro.nome,
                            subtitle = erro.motivo,
                        ),
                    )
                }
            },
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_fontes_manga),
            preferenceItems = buildList {
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_fontes_carregadas,
                        ),
                        subtitle = dados.fontesMangaCarregadas.toString(),
                    ),
                )
                add(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_fontes_com_erro,
                        ),
                        subtitle = dados.fontesMangaComErro.size.toString(),
                    ),
                )
                for ((nome, motivo) in dados.fontesMangaComErro) {
                    add(
                        Preference.PreferenceItem.TextPreference(
                            title = nome,
                            subtitle = motivo,
                        ),
                    )
                }
            },
        ),
        Preference.PreferenceGroup(
            title = stringResource(
                MR.strings.ink_diagnostico_repositorios_anime,
            ),
            preferenceItems = when {
                dados.repositorios == null -> listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_conferindo_lojas,
                        ),
                    ),
                )
                dados.repositorios.isEmpty() -> listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_nenhum_repositorio,
                        ),
                    ),
                )
                else -> dados.repositorios.map { repositorio ->
                    Preference.PreferenceItem.TextPreference(
                        title = repositorio.nome,
                        subtitle = if (repositorio.extensoes != null) {
                            stringResource(
                                MR.strings.ink_diagnostico_lendo,
                            ) + " - " + repositorio.extensoes + " " +
                                stringResource(
                                    MR.strings.ink_diagnostico_extensoes,
                                )
                        } else {
                            stringResource(
                                MR.strings.ink_diagnostico_nao_lendo,
                            ) + ": " + (repositorio.erro ?: "")
                        },
                    )
                }
            },
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_downloads),
            preferenceItems = listOf(
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_downloads_concluidos,
                    ),
                    subtitle = dados.downloadsConcluidos.toString(),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_downloads_na_fila,
                    ),
                    subtitle = dados.downloadsNaFila.toString(),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_downloads_com_erro,
                    ),
                    subtitle = dados.downloadsComErro.size.toString(),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_espaco_usado,
                    ),
                    subtitle = formatarBytesDiagnostico(
                        dados.espacoUsadoBytes,
                    ),
                ),
                Preference.PreferenceItem.TextPreference(
                    title = stringResource(
                        MR.strings.ink_diagnostico_espaco_livre,
                    ),
                    subtitle = if (dados.espacoLivreBytes >= 0) {
                        formatarBytesDiagnostico(dados.espacoLivreBytes)
                    } else {
                        stringResource(
                            MR.strings.ink_diagnostico_nao_medido,
                        )
                    },
                ),
            ),
        ),
        Preference.PreferenceGroup(
            title = stringResource(MR.strings.ink_diagnostico_ultimos_erros),
            preferenceItems = if (erros.isEmpty()) {
                listOf(
                    Preference.PreferenceItem.TextPreference(
                        title = stringResource(
                            MR.strings.ink_diagnostico_sem_erros,
                        ),
                    ),
                )
            } else {
                erros.map { (titulo, motivo) ->
                    Preference.PreferenceItem.TextPreference(
                        title = titulo,
                        subtitle = motivo,
                    )
                }
            },
        ),
    )
}

private fun errosConhecidos(
    dados: DiagnosticoApp,
): List<Pair<String, String>> {
    val erros = mutableListOf<Pair<String, String>>()
    for (erro in dados.errosFontesAnime) {
        erros += erro.nome to erro.motivo
    }
    erros += dados.fontesMangaComErro
    for (repositorio in dados.repositorios.orEmpty()) {
        if (repositorio.extensoes == null) {
            erros += repositorio.nome to (repositorio.erro ?: "")
        }
    }
    erros += dados.downloadsComErro
    return erros
}

private suspend fun coletarDiagnostico(
    context: Context,
): DiagnosticoApp = withContext(Dispatchers.IO) {
    val app = context.applicationContext
    AnimeFontes.carregar(app)
    val estatisticas = AnimeBanco.estatisticas(app)
    val mangas = runCatching {
        app.appGraph.getFavorites.await().size
    }.getOrDefault(0)
    val extensionManager = app.appGraph.extensionManager
    val mangaCarregadas = runCatching {
        extensionManager.getLoadedExtensions().size
    }.getOrDefault(0)
    val mangaComErro = runCatching {
        extensionManager.getNotLoadedExtensions().map { extensao ->
            extensao.name to motivoExtensaoManga(extensao.reason)
        }
    }.getOrDefault(emptyList())
    AnimeDownloads.inicializar(app)
    val downloads = AnimeDownloads.itens.value
    DiagnosticoApp(
        animesBiblioteca = estatisticas.biblioteca,
        episodiosAssistidos = estatisticas.episodiosAssistidos,
        historicoAnimes = estatisticas.historico,
        mangasBiblioteca = mangas,
        extensoesAnimeInstaladas = extensoesInstaladas(app).size,
        fontesAnimeCarregadas = AnimeFontes.fontes.size,
        errosFontesAnime = AnimeFontes.erros,
        fontesMangaCarregadas = mangaCarregadas,
        fontesMangaComErro = mangaComErro,
        repositorios = null,
        downloadsConcluidos = downloads.count {
            it.estado == EstadoDownloadAnime.CONCLUIDO
        },
        downloadsNaFila = downloads.count {
            it.estado != EstadoDownloadAnime.CONCLUIDO &&
                it.estado != EstadoDownloadAnime.ERRO
        },
        downloadsComErro = downloads
            .filter { it.estado == EstadoDownloadAnime.ERRO }
            .map { item ->
                (item.animeTitulo + " - " + item.episodioNome) to
                    (item.erro ?: "")
            },
        espacoUsadoBytes = AnimeDownloads.espacoUsadoBytes(app),
        espacoLivreBytes = AnimeDownloads.espacoLivreBytes(app),
    )
}

private suspend fun conferirRepositorios(
    context: Context,
): List<RepositorioDiagnostico> = withContext(Dispatchers.IO) {
    val app = context.applicationContext
    carregarRepositorios(app).map { repositorio ->
        try {
            val resultado = lerIndiceRepositorio(repositorio)
            RepositorioDiagnostico(
                nome = repositorio.nome,
                extensoes = resultado.extensoes.size,
                erro = null,
            )
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            RepositorioDiagnostico(
                nome = repositorio.nome,
                extensoes = null,
                erro = motivoErroLeitura(e),
            )
        }
    }
}

private fun motivoExtensaoManga(
    motivo: Extension.NotLoaded.Reason,
): String = when (motivo) {
    is Extension.NotLoaded.Reason.Untrusted ->
        "assinatura ainda não confiável"
    Extension.NotLoaded.Reason.Filtered ->
        "oculta pelo filtro de conteúdo"
    Extension.NotLoaded.Reason.Unsigned -> "sem assinatura"
    Extension.NotLoaded.Reason.UnsupportedLibVersion ->
        "versão da extensão não suportada"
    Extension.NotLoaded.Reason.Malformed ->
        "extensão incompleta ou quebrada"
    is Extension.NotLoaded.Reason.Failed ->
        motivo.message.ifBlank { "falhou ao carregar" }
}

private fun formatarNumero(numero: Long): String =
    String.format(Locale.getDefault(), "%,d", numero)

private fun formatarBytesDiagnostico(bytes: Long): String {
    if (bytes < 1024) return "$bytes B"
    val unidades = listOf("KB", "MB", "GB", "TB")
    var valor = bytes.toDouble()
    var unidade = "B"
    for (proxima in unidades) {
        if (valor < 1024) break
        valor /= 1024
        unidade = proxima
    }
    return String.format(Locale.getDefault(), "%.1f %s", valor, unidade)
}

// Mesmo relatorio da tela, em texto simples pra copiar ou
// compartilhar quando der problema. So o que ja aparece na
// tela, nenhum dado pessoal alem disso.
@Composable
private fun montarRelatorio(dados: DiagnosticoApp): String {
    val linhas = mutableListOf<String>()
    linhas += stringResource(MR.strings.ink_diagnostico)
    linhas += stringResource(MR.strings.ink_diagnostico_versao_app) +
        ": " + BuildConfig.VERSION_NAME
    linhas += stringResource(MR.strings.ink_diagnostico_versao_android) +
        ": " + Build.VERSION.RELEASE +
        " (SDK " + Build.VERSION.SDK_INT + ")"
    linhas += stringResource(MR.strings.ink_diagnostico_modelo) +
        ": " + Build.MANUFACTURER + " " + Build.MODEL
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_biblioteca)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_animes_biblioteca) +
        ": " + formatarNumero(dados.animesBiblioteca)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_mangas_biblioteca) +
        ": " + formatarNumero(dados.mangasBiblioteca.toLong())
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_episodios_assistidos) +
        ": " + formatarNumero(dados.episodiosAssistidos)
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_fontes_anime)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_extensoes_instaladas) +
        ": " + dados.extensoesAnimeInstaladas
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_fontes_carregadas) +
        ": " + dados.fontesAnimeCarregadas
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_fontes_com_erro) +
        ": " + dados.errosFontesAnime.size
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_fontes_manga)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_fontes_carregadas) +
        ": " + dados.fontesMangaCarregadas
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_fontes_com_erro) +
        ": " + dados.fontesMangaComErro.size
    linhas += ""
    linhas += stringResource(
        MR.strings.ink_diagnostico_repositorios_anime,
    )
    val repositorios = dados.repositorios
    if (repositorios == null) {
        linhas += "- " +
            stringResource(MR.strings.ink_diagnostico_conferindo_lojas)
    } else if (repositorios.isEmpty()) {
        linhas += "- " +
            stringResource(MR.strings.ink_diagnostico_nenhum_repositorio)
    } else {
        for (repositorio in repositorios) {
            linhas += if (repositorio.extensoes != null) {
                "- " + repositorio.nome + ": " +
                    stringResource(MR.strings.ink_diagnostico_lendo) +
                    " - " + repositorio.extensoes + " " +
                    stringResource(MR.strings.ink_diagnostico_extensoes)
            } else {
                "- " + repositorio.nome + ": " +
                    stringResource(MR.strings.ink_diagnostico_nao_lendo) +
                    ": " + (repositorio.erro ?: "")
            }
        }
    }
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_downloads)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_downloads_concluidos) +
        ": " + dados.downloadsConcluidos
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_downloads_na_fila) +
        ": " + dados.downloadsNaFila
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_downloads_com_erro) +
        ": " + dados.downloadsComErro.size
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_espaco_usado) +
        ": " + formatarBytesDiagnostico(dados.espacoUsadoBytes)
    linhas += "- " +
        stringResource(MR.strings.ink_diagnostico_espaco_livre) +
        ": " + if (dados.espacoLivreBytes >= 0) {
            formatarBytesDiagnostico(dados.espacoLivreBytes)
        } else {
            stringResource(MR.strings.ink_diagnostico_nao_medido)
        }
    linhas += ""
    linhas += stringResource(MR.strings.ink_diagnostico_ultimos_erros)
    val erros = errosConhecidos(dados)
    if (erros.isEmpty()) {
        linhas += "- " +
            stringResource(MR.strings.ink_diagnostico_sem_erros)
    } else {
        for ((titulo, motivo) in erros) {
            linhas += "- " + titulo + ": " + motivo
        }
    }
    return linhas.joinToString("\n")
}
