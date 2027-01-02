package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Intent
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import eu.kanade.presentation.theme.LocalAppLayout
import eu.kanade.presentation.theme.cantoCapa
import eu.kanade.presentation.theme.cantoCartao
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.KeyboardArrowLeft
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Share
import mihon.icons.materialsymbols.roundedfilled.Pause
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.io.File
import java.util.Locale

// INKVERSE: fila e episodios baixados de anime, pra assistir
// sem internet. O motor de download mora em AnimeDownloads.kt;
// esta tela so mostra a fila, as opcoes e abre o player offline.

@Composable
fun AnimeDownloadsScreen() {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    val escopo = rememberCoroutineScope()
    val itens by AnimeDownloads.itens.collectAsState()
    var somenteWifi by remember { mutableStateOf(false) }
    var apagarDepoisAssistir by remember { mutableStateOf(false) }
    // INKVERSE pacote 204: baixar adiantado com numero
    // a escolha e downloads simultaneos, igual ao manga.
    var baixarAdiantado by remember { mutableIntStateOf(0) }
    var simultaneos by remember { mutableIntStateOf(1) }
    // INKVERSE pacote 198: baixar novos automatico e
    // apagar mantendo os ultimos N.
    var baixarNovos by remember { mutableStateOf(false) }
    var baixarNovosSoNaoAssistidos by remember {
        mutableStateOf(true)
    }
    var baixarNovosTeto by remember { mutableIntStateOf(10) }
    var manterUltimos by remember { mutableIntStateOf(0) }
    var categoriasAnime by remember {
        mutableStateOf<List<CategoriaAnime>>(emptyList())
    }
    var pastasAnime by remember {
        mutableStateOf<List<PastaAnime>>(emptyList())
    }
    var incluirCategorias by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var excluirCategorias by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var categoriasProtegidas by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var pastasProtegidas by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var dialogoCategoriasNovos by remember {
        mutableStateOf(false)
    }
    var dialogoProtegidas by remember { mutableStateOf(false) }
    var agendarMadrugada by remember { mutableStateOf(false) }
    var janelaInicio by remember { mutableIntStateOf(2) }
    var janelaFim by remember { mutableIntStateOf(7) }
    var limiteKbps by remember { mutableIntStateOf(0) }
    var limiteEspacoGb by remember { mutableIntStateOf(0) }
    var baixarSoCarregando by remember {
        mutableStateOf(false)
    }
    // INKVERSE pacote 348: gerenciador
    // externo, app preferido e legenda
    // junto nas opcoes de Downloads.
    var usarGerenciadorExterno by remember {
        mutableStateOf(false)
    }
    var pacoteGerenciadorExterno by remember {
        mutableStateOf("")
    }
    var gerenciadoresExternos by remember {
        mutableStateOf<List<GerenciadorExternoDownload>>(
            emptyList(),
        )
    }
    var baixarLegendasJunto by remember {
        mutableStateOf(true)
    }
    var espacoUsado by remember { mutableLongStateOf(0L) }
    var espacoLivre by remember { mutableLongStateOf(-1L) }
    var paraApagar by remember { mutableStateOf<DownloadAnimeItem?>(null) }
    var espacosPorAnime by remember {
        mutableStateOf<List<EspacoAnimeDownload>>(emptyList())
    }
    var paraApagarAnime by remember {
        mutableStateOf<EspacoAnimeDownload?>(null)
    }
    var baixadosAssistidos by remember {
        mutableStateOf<BaixadosAssistidos?>(null)
    }
    var paraApagarVistos by remember {
        mutableStateOf<BaixadosAssistidos?>(null)
    }
    var aviso by remember { mutableStateOf<String?>(null) }
    // INKVERSE pacote 161 (item 40 do PDF): exportar
    // o episodio baixado pelo seletor de arquivos.
    var planoExportacao by remember {
        mutableStateOf<ExportacaoEpisodio?>(null)
    }
    var exportando by remember { mutableStateOf(false) }
    var confirmarCancelarTodos by remember { mutableStateOf(false) }
    var progressoExportacao by remember {
        mutableStateOf(0f)
    }
    var trabalhoExportacao by remember {
        mutableStateOf<Job?>(null)
    }
    // INKVERSE pacote 162 (item 41 do PDF):
    // contador de dados moveis na tela.
    var resumoDados by remember {
        mutableStateOf<ResumoDadosMoveis?>(null)
    }
    var confirmarZerarDados by remember {
        mutableStateOf(false)
    }

    LaunchedEffect(Unit) {
        runCatching { AnimeDownloads.inicializar(context) }
        somenteWifi = runCatching {
            AnimeDownloads.somenteWifi(context)
        }.getOrDefault(false)
        apagarDepoisAssistir = runCatching {
            AnimeDownloads.apagarDepoisAssistir(context)
        }.getOrDefault(false)
        baixarAdiantado = runCatching {
            AnimeDownloads.baixarAdiantadoQuantidade(context)
        }.getOrDefault(0)
        simultaneos = runCatching {
            AnimeDownloads.simultaneos(context)
        }.getOrDefault(1)
        baixarNovos = runCatching {
            AnimeDownloads.baixarNovosAutomatico(context)
        }.getOrDefault(false)
        baixarNovosSoNaoAssistidos = runCatching {
            AnimeDownloads.baixarNovosSoNaoAssistidos(context)
        }.getOrDefault(true)
        baixarNovosTeto = runCatching {
            AnimeDownloads.baixarNovosTeto(context)
        }.getOrDefault(10)
        manterUltimos = runCatching {
            AnimeDownloads.manterUltimosAssistidos(context)
        }.getOrDefault(0)
        incluirCategorias = runCatching {
            AnimeDownloads.baixarNovosCategoriasIncluir(context)
        }.getOrDefault(emptySet())
        excluirCategorias = runCatching {
            AnimeDownloads.baixarNovosCategoriasExcluir(context)
        }.getOrDefault(emptySet())
        categoriasProtegidas = runCatching {
            AnimeDownloads.apagarCategoriasProtegidas(context)
        }.getOrDefault(emptySet())
        pastasProtegidas = runCatching {
            AnimeDownloads.apagarPastasProtegidas(context)
        }.getOrDefault(emptySet())
        categoriasAnime = withContext(Dispatchers.IO) {
            runCatching { AnimeBanco.categorias(context) }
                .getOrDefault(emptyList())
        }
        pastasAnime = withContext(Dispatchers.IO) {
            runCatching { AnimeBanco.pastas(context) }
                .getOrDefault(emptyList())
        }
        agendarMadrugada = runCatching {
            AnimeDownloads.agendarMadrugada(context)
        }.getOrDefault(false)
        janelaInicio = runCatching {
            AnimeDownloads.janelaInicioHora(context)
        }.getOrDefault(2)
        janelaFim = runCatching {
            AnimeDownloads.janelaFimHora(context)
        }.getOrDefault(7)
        limiteKbps = runCatching {
            AnimeDownloads.limiteVelocidadeKbps(context)
        }.getOrDefault(0)
        limiteEspacoGb = runCatching {
            AnimeDownloads.limiteEspacoGb(context)
        }.getOrDefault(0)
        baixarSoCarregando = runCatching {
            AnimeDownloads.baixarSoCarregando(context)
        }.getOrDefault(false)
        usarGerenciadorExterno = runCatching {
            AnimeDownloads.usarGerenciadorExterno(context)
        }.getOrDefault(false)
        pacoteGerenciadorExterno = runCatching {
            AnimeDownloads.pacoteGerenciadorExterno(context)
        }.getOrDefault("")
        gerenciadoresExternos = withContext(Dispatchers.IO) {
            runCatching {
                AnimeDownloads
                    .gerenciadoresExternosInstalados(context)
            }.getOrDefault(emptyList())
        }
        baixarLegendasJunto = runCatching {
            AnimeDownloads.baixarLegendasJunto(context)
        }.getOrDefault(true)
        // INKVERSE pacote 159: abrir a tela recoloca a
        // fila no estado certo do limite de espaco.
        runCatching {
            withContext(Dispatchers.IO) {
                AnimeDownloads.reaplicarLimiteEspaco(context)
            }
        }
        // INKVERSE pacote 160: abrir a tela recoloca a
        // fila no estado certo do carregador.
        runCatching {
            AnimeDownloads.reaplicarCarregando(context)
        }
        resumoDados = withContext(Dispatchers.IO) {
            runCatching {
                ContadorDadosMoveis.resumo(context)
            }.getOrNull()
        }
    }
    // INKVERSE pacote 79: medir espaco (total, livre e por
    // anime) fora da thread da tela, e so quando a fila muda
    // de verdade - nao a cada atualizacao de progresso.
    val chaveEspaco = itens.map { item ->
        Triple(
            item.id,
            item.estado,
            item.baixadosBytes / (10L * 1024 * 1024),
        )
    }
    LaunchedEffect(chaveEspaco) {
        val medido = withContext(Dispatchers.IO) {
            Triple(
                runCatching {
                    AnimeDownloads.espacoUsadoBytes(context)
                }.getOrDefault(0L),
                runCatching {
                    AnimeDownloads.espacoLivreBytes(context)
                }.getOrDefault(-1L),
                runCatching {
                    AnimeDownloads.espacoPorAnime(context)
                }.getOrDefault(emptyList()),
            )
        }
        espacoUsado = medido.first
        espacoLivre = medido.second
        espacosPorAnime = medido.third
        // INKVERSE pacote 80: quantos baixados ja foram
        // assistidos e quanto espaco eles ocupam, pra
        // oferecer apagar todos com confirmacao.
        resumoDados = withContext(Dispatchers.IO) {
            runCatching {
                ContadorDadosMoveis.resumo(context)
            }.getOrNull()
        }
        baixadosAssistidos = withContext(Dispatchers.IO) {
            runCatching {
                val concluidos = itens.filter { item ->
                    item.estado == EstadoDownloadAnime.CONCLUIDO
                }
                val assistidos = AnimeBanco.episodiosAssistidos(
                    context,
                    concluidos.map { it.episodioId },
                )
                AnimeDownloads.baixadosAssistidos(
                    context,
                    assistidos,
                )
            }.getOrNull()
        }
    }

    fun assistir(item: DownloadAnimeItem) {
        val arquivo = item.arquivo
        if (arquivo.isNullOrBlank() || !File(arquivo).exists()) {
            aviso = "O arquivo deste episódio não foi encontrado " +
                "no aparelho. Apague o download e baixe de novo."
            return
        }
        escopo.launch {
            val posicaoMs = runCatching {
                val salvos = AnimeBanco.episodiosSalvos(
                    context,
                    item.animeId,
                )
                salvos[item.episodioUrl]?.posicaoMs ?: 0L
            }.getOrDefault(0L)
            val legendasJson = JSONArray()
            item.legendas.forEach { (url, lang) ->
                legendasJson.put(
                    JSONObject()
                        .put("url", uriLegendaLocal(url))
                        .put("lang", lang),
                )
            }
            val titulo = listOf(
                item.animeTitulo.takeIf { it.isNotBlank() },
                item.episodioNome.takeIf { it.isNotBlank() },
            ).filterNotNull().joinToString(" - ")
            val intent = Intent(context, PlayerActivity::class.java).apply {
                putExtra(
                    PlayerActivity.EXTRA_URI,
                    Uri.fromFile(File(arquivo)).toString(),
                )
                putExtra(PlayerActivity.EXTRA_TITULO, titulo)
                putExtra(
                    PlayerActivity.EXTRA_LEGENDAS,
                    legendasJson.toString(),
                )
                if (item.animeId > 0) {
                    putExtra(PlayerActivity.EXTRA_ANIME_ID, item.animeId)
                }
                if (item.episodioId > 0) {
                    putExtra(
                        PlayerActivity.EXTRA_EPISODIO_ID,
                        item.episodioId,
                    )
                }
                putExtra(PlayerActivity.EXTRA_POSICAO_MS, posicaoMs)
                putExtra(PlayerActivity.EXTRA_FONTE_ID, item.fonteId)
                putExtra(PlayerActivity.EXTRA_ANIME_URL, item.animeUrl)
                putExtra(
                    PlayerActivity.EXTRA_ANIME_TITULO,
                    item.animeTitulo,
                )
                putExtra(PlayerActivity.EXTRA_SERVIDOR, item.servidor)
                putExtra(
                    PlayerActivity.EXTRA_QUALIDADE,
                    item.qualidade ?: -1,
                )
            }
            runCatching { context.startActivity(intent) }
                .onFailure {
                    aviso = "Não consegui abrir o player agora. " +
                        "Tente de novo."
                }
        }
    }

    val seletorExportacao = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("*/*"),
    ) { destino ->
        val plano = planoExportacao
        if (destino == null || plano == null) {
            planoExportacao = null
        } else {
            exportando = true
            progressoExportacao = 0f
            trabalhoExportacao = escopo.launch {
                try {
                    ExportarEpisodioAnime.exportar(
                        context,
                        plano,
                        destino,
                    ) { progresso ->
                        progressoExportacao = progresso
                    }
                    aviso = "Episódio exportado. O download " +
                        "original continua no app, sem apagar nada."
                } catch (e: CancellationException) {
                    aviso = "Exportação cancelada. O download " +
                        "original continua no app."
                } catch (e: Exception) {
                    aviso = e.message
                        ?: "Não consegui exportar o episódio. " +
                        "Tente de novo."
                } finally {
                    exportando = false
                    planoExportacao = null
                    trabalhoExportacao = null
                }
            }
        }
    }

    fun exportar(item: DownloadAnimeItem) {
        if (exportando) return
        escopo.launch {
            val plano = try {
                withContext(Dispatchers.IO) {
                    ExportarEpisodioAnime.preparar(item)
                }
            } catch (e: Exception) {
                aviso = e.message
                    ?: "Não consegui exportar o episódio. " +
                    "Tente de novo."
                return@launch
            }
            planoExportacao = plano
            runCatching {
                seletorExportacao.launch(plano.nomeArquivo)
            }.onFailure {
                planoExportacao = null
                aviso = "Não consegui abrir o seletor de " +
                    "arquivos agora. Tente de novo."
            }
        }
    }

    if (exportando) {
        AlertDialog(
            onDismissRequest = {},
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_exportando_episodio,
                    ),
                )
            },
            text = {
                Column {
                    LinearProgressIndicator(
                        progress = {
                            progressoExportacao.coerceIn(0f, 1f)
                        },
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Spacer(Modifier.height(8.dp))
                    Text(
                        text = (progressoExportacao * 100)
                            .toInt().toString() + "%",
                    )
                }
            },
            confirmButton = {
                TextButton(
                    onClick = { trabalhoExportacao?.cancel() },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    paraApagar?.let { item ->
        AlertDialog(
            onDismissRequest = { paraApagar = null },
            title = { Text(stringResource(MR.strings.ink_apagar_download_pergunta)) },
            text = {
                Text(
                    text = "O episódio baixado de " +
                        item.animeTitulo.ifBlank { "este anime" } +
                        " vai ser apagado do aparelho. Pra assistir " +
                        "de novo sem internet, vai precisar baixar " +
                        "outra vez.",
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        AnimeDownloads.apagar(context, item.id)
                        paraApagar = null
                    },
                ) {
                    Text(stringResource(MR.strings.ink_apagar))
                }
            },
            dismissButton = {
                TextButton(onClick = { paraApagar = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    paraApagarAnime?.let { espaco ->
        AlertDialog(
            onDismissRequest = { paraApagarAnime = null },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_apagar_downloads_do_anime_pergunta,
                    ),
                )
            },
            text = {
                Text(
                    text = espaco.animeTitulo.ifBlank { "?" } +
                        " - " + formatarBytesDownload(espaco.bytes) +
                        "\n\n" +
                        stringResource(
                            MR.strings
                                .ink_todos_os_downloads_deste_anime_vao,
                        ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        AnimeDownloads.apagarDownloads(
                            context,
                            espaco.ids,
                        )
                        paraApagarAnime = null
                    },
                ) {
                    Text(stringResource(MR.strings.ink_apagar))
                }
            },
            dismissButton = {
                TextButton(onClick = { paraApagarAnime = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    paraApagarVistos?.let { vistos ->
        AlertDialog(
            onDismissRequest = { paraApagarVistos = null },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_apagar_vistos_pergunta,
                    ),
                )
            },
            text = {
                Text(
                    text = vistos.episodios.toString() + " " +
                        stringResource(MR.strings.ink_episodios)
                            .lowercase() +
                        " (" + formatarBytesDownload(vistos.bytes) +
                        ") " +
                        stringResource(
                            MR.strings.ink_apagar_vistos_texto,
                        ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        AnimeDownloads.apagarDownloads(
                            context,
                            vistos.ids,
                        )
                        paraApagarVistos = null
                    },
                ) {
                    Text(stringResource(MR.strings.ink_apagar))
                }
            },
            dismissButton = {
                TextButton(onClick = { paraApagarVistos = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    if (confirmarZerarDados) {
        AlertDialog(
            onDismissRequest = { confirmarZerarDados = false },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_contador_dados_moveis,
                    ),
                )
            },
            text = {
                Text(
                    stringResource(
                        MR.strings.ink_zerar_contador_pergunta,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        confirmarZerarDados = false
                        escopo.launch {
                            resumoDados = withContext(
                                Dispatchers.IO,
                            ) {
                                ContadorDadosMoveis.zerar(context)
                                runCatching {
                                    ContadorDadosMoveis
                                        .resumo(context)
                                }.getOrNull()
                            }
                        }
                    },
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_zerar_contador,
                        ),
                    )
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { confirmarZerarDados = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }
    if (confirmarCancelarTodos) {
        AlertDialog(
            onDismissRequest = { confirmarCancelarTodos = false },
            title = {
                Text(stringResource(MR.strings.ink_cancelar_todos))
            },
            text = {
                Text(
                    stringResource(
                        MR.strings.ink_cancelar_todos_confirmar,
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        confirmarCancelarTodos = false
                        AnimeDownloads.cancelarTodos(context)
                    },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar_todos))
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { confirmarCancelarTodos = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    // INKVERSE pacote 198: categorias do baixar novos
    // (toque alterna incluir/excluir/todas, igual ao
    // dialogo de tres estados do manga) e categorias/
    // pastas protegidas do apagar depois de assistir.
    if (dialogoCategoriasNovos) {
        val todas = listOf(0L to stringResource(MR.strings.ink_padrao)) +
            categoriasAnime.map { it.id to it.nome }
        AlertDialog(
            onDismissRequest = { dialogoCategoriasNovos = false },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_categorias_baixar_novos,
                    ),
                )
            },
            text = {
                LazyColumn(
                    modifier = Modifier.heightIn(max = 420.dp),
                ) {
                    items(todas, key = { it.first }) { (id, nome) ->
                        val estado = when {
                            id in incluirCategorias ->
                                stringResource(
                                    MR.strings.ink_incluir_categoria,
                                )
                            id in excluirCategorias ->
                                stringResource(
                                    MR.strings.ink_excluir_categoria_download,
                                )
                            else -> stringResource(
                                MR.strings.ink_todas_categorias,
                            )
                        }
                        Row(
                            verticalAlignment =
                            Alignment.CenterVertically,
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    when {
                                        id in incluirCategorias -> {
                                            incluirCategorias =
                                                incluirCategorias - id
                                            excluirCategorias =
                                                excluirCategorias + id
                                        }
                                        id in excluirCategorias -> {
                                            excluirCategorias =
                                                excluirCategorias - id
                                        }
                                        else -> {
                                            incluirCategorias =
                                                incluirCategorias + id
                                        }
                                    }
                                    AnimeDownloads
                                        .definirBaixarNovosCategoriasIncluir(
                                            context,
                                            incluirCategorias,
                                        )
                                    AnimeDownloads
                                        .definirBaixarNovosCategoriasExcluir(
                                            context,
                                            excluirCategorias,
                                        )
                                }
                                .padding(vertical = 10.dp),
                        ) {
                            Text(
                                text = nome,
                                modifier = Modifier.weight(1f),
                                style = MaterialTheme.typography
                                    .bodyLarge,
                            )
                            Text(
                                text = estado,
                                style = MaterialTheme.typography
                                    .bodyMedium,
                                color = MaterialTheme.colorScheme
                                    .primary,
                            )
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = { dialogoCategoriasNovos = false },
                ) {
                    Text(stringResource(MR.strings.ink_entendi))
                }
            },
        )
    }
    if (dialogoProtegidas) {
        val nomePadrao = stringResource(MR.strings.ink_padrao)
        AlertDialog(
            onDismissRequest = { dialogoProtegidas = false },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_proteger_categorias_pastas,
                    ),
                )
            },
            text = {
                LazyColumn(
                    modifier = Modifier.heightIn(max = 420.dp),
                ) {
                    item {
                        Text(
                            text = stringResource(
                                MR.strings.ink_categorias,
                            ),
                            style = MaterialTheme.typography
                                .titleSmall,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                    items(
                        listOf(0L to nomePadrao) +
                            categoriasAnime.map {
                                it.id to it.nome
                            },
                        key = { "c" + it.first },
                    ) { (id, nome) ->
                        LinhaOpcaoDownload(
                            titulo = nome,
                            subtitulo = "",
                            marcado = id in categoriasProtegidas,
                            onMudar = { valor ->
                                categoriasProtegidas = if (valor) {
                                    categoriasProtegidas + id
                                } else {
                                    categoriasProtegidas - id
                                }
                                AnimeDownloads
                                    .definirApagarCategoriasProtegidas(
                                        context,
                                        categoriasProtegidas,
                                    )
                            },
                        )
                    }
                    item {
                        Text(
                            text = stringResource(
                                MR.strings.ink_pastas,
                            ),
                            style = MaterialTheme.typography
                                .titleSmall,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                    items(
                        pastasAnime,
                        key = { "p" + it.id },
                    ) { pasta ->
                        LinhaOpcaoDownload(
                            titulo = pasta.nome,
                            subtitulo = "",
                            marcado = pasta.id in pastasProtegidas,
                            onMudar = { valor ->
                                pastasProtegidas = if (valor) {
                                    pastasProtegidas + pasta.id
                                } else {
                                    pastasProtegidas - pasta.id
                                }
                                AnimeDownloads
                                    .definirApagarPastasProtegidas(
                                        context,
                                        pastasProtegidas,
                                    )
                            },
                        )
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = { dialogoProtegidas = false },
                ) {
                    Text(stringResource(MR.strings.ink_entendi))
                }
            },
        )
    }

    aviso?.let { texto ->
        AlertDialog(
            onDismissRequest = { aviso = null },
            title = { Text(stringResource(MR.strings.ink_downloads_de_anime)) },
            text = { Text(texto) },
            confirmButton = {
                TextButton(onClick = { aviso = null }) {
                    Text(stringResource(MR.strings.ink_entendi))
                }
            },
        )
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding(),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .padding(start = 8.dp, end = 16.dp, top = 8.dp),
        ) {
            IconButton(onClick = { navigator.pop() }) {
                Icon(
                    MaterialSymbols.Rounded.KeyboardArrowLeft,
                    contentDescription = stringResource(MR.strings.ink_voltar),
                )
            }
            Text(
                text = stringResource(MR.strings.ink_downloads_de_anime),
                style = MaterialTheme.typography.headlineSmall,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.padding(start = 8.dp),
            )
        }
        // INKVERSE pacote 193 (paridade mangá x anime):
        // pausar, retomar e cancelar a fila toda, igual a
        // fila do mangá. Cancelar pede confirmacao e nao
        // apaga episodio ja baixado.
        if (itens.any {
                it.estado != EstadoDownloadAnime.CONCLUIDO
            }
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp),
            ) {
                TextButton(
                    onClick = { AnimeDownloads.pausarTodos(context) },
                ) {
                    Text(stringResource(MR.strings.ink_pausar_todos))
                }
                TextButton(
                    onClick = { AnimeDownloads.retomarTodos(context) },
                ) {
                    Text(stringResource(MR.strings.ink_retomar_todos))
                }
                TextButton(
                    onClick = { confirmarCancelarTodos = true },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar_todos))
                }
            }
        }
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 8.dp)
                .clip(RoundedCornerShape(16.dp))
                .background(MaterialTheme.colorScheme.surfaceContainerLow)
                .padding(12.dp),
        ) {
            Text(
                text = "Usado pelos downloads: " +
                    formatarBytesDownload(espacoUsado),
                style = MaterialTheme.typography.bodyMedium,
                fontWeight = FontWeight.SemiBold,
            )
            Text(
                text = if (espacoLivre >= 0) {
                    "Espaço livre no aparelho: " +
                        formatarBytesDownload(espacoLivre)
                } else {
                    stringResource(MR.strings.ink_espaco_livre_no_aparelho_nao)
                },
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.height(8.dp))
            LinhaOpcaoDownload(
                titulo = stringResource(MR.strings.ink_baixar_so_no_wi_fi),
                subtitulo = stringResource(MR.strings.ink_sem_wi_fi_o_download),
                marcado = somenteWifi,
                onMudar = { valor ->
                    somenteWifi = valor
                    AnimeDownloads.definirSomenteWifi(context, valor)
                },
            )
            // INKVERSE pacote 204: quantos episodios baixam
            // ao mesmo tempo, como opcao igual ao manga.
            // Nasce em 1; toque avanca ate 4 e volta.
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        val opcoes = listOf(1, 2, 3, 4)
                        val proximo = opcoes[
                            (opcoes.indexOf(simultaneos) + 1) %
                                opcoes.size,
                        ]
                        simultaneos = proximo
                        AnimeDownloads.definirSimultaneos(
                            context,
                            proximo,
                        )
                    }
                    .padding(vertical = 4.dp),
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_downloads_simultaneos,
                        ),
                        style = MaterialTheme.typography.bodyLarge,
                    )
                    Text(
                        text = if (simultaneos == 1) {
                            stringResource(
                                MR.strings
                                    .ink_um_episodio_por_vez_toque,
                            )
                        } else {
                            simultaneos.toString() + " " +
                                stringResource(
                                    MR.strings
                                        .ink_episodios_ao_mesmo_tempo_toque,
                                )
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
            }
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        val opcoes = listOf(0, 512, 1024, 2048, 5120)
                        val proximo = opcoes[
                            (opcoes.indexOf(limiteKbps) + 1) %
                                opcoes.size,
                        ]
                        limiteKbps = proximo
                        AnimeDownloads
                            .definirLimiteVelocidadeKbps(
                                context,
                                proximo,
                            )
                    }
                    .padding(vertical = 4.dp),
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = stringResource(MR.strings.ink_limite_de_velocidade),
                        style = MaterialTheme.typography.bodyLarge,
                    )
                    Text(
                        text = if (limiteKbps == 0) {
                            stringResource(MR.strings.ink_sem_limite_toque_pra_limitar)
                        } else {
                            "Até $limiteKbps KB/s. Toque pra mudar"
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
            }
            LinhaOpcaoDownload(
                titulo = stringResource(MR.strings.ink_apagar_depois_de_assistir),
                subtitulo = stringResource(MR.strings.ink_o_episodio_sai_do_aparelho),
                marcado = apagarDepoisAssistir,
                onMudar = { valor ->
                    apagarDepoisAssistir = valor
                    AnimeDownloads.definirApagarDepoisAssistir(
                        context,
                        valor,
                    )
                },
            )
            if (apagarDepoisAssistir) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            val opcoes = listOf(0, 1, 2, 3, 5)
                            val proximo = opcoes[
                                (opcoes.indexOf(manterUltimos) + 1) %
                                    opcoes.size,
                            ]
                            manterUltimos = proximo
                            AnimeDownloads
                                .definirManterUltimosAssistidos(
                                    context,
                                    proximo,
                                )
                        }
                        .padding(vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_manter_ultimos_assistidos,
                            ),
                            style = MaterialTheme.typography.bodyLarge,
                        )
                        Text(
                            text = if (manterUltimos == 0) {
                                stringResource(
                                    MR.strings
                                        .ink_manter_nenhum_toque,
                                )
                            } else {
                                manterUltimos.toString() + " " +
                                    stringResource(
                                        MR.strings
                                            .ink_ultimos_ficam_toque,
                                    )
                            },
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { dialogoProtegidas = true }
                        .padding(vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_proteger_categorias_pastas,
                            ),
                            style = MaterialTheme.typography.bodyLarge,
                        )
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_proteger_categorias_pastas_sub,
                            ),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
            }
            // INKVERSE pacote 204: baixar adiantado com
            // numero a escolha, igual ao manga. Toque
            // avanca 0, 1, 2, 3, 5, 10 e volta; 0 desliga.
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        val opcoes = listOf(0, 1, 2, 3, 5, 10)
                        val proximo = opcoes[
                            (opcoes.indexOf(baixarAdiantado) + 1) %
                                opcoes.size,
                        ]
                        baixarAdiantado = proximo
                        AnimeDownloads
                            .definirBaixarAdiantadoQuantidade(
                                context,
                                proximo,
                            )
                    }
                    .padding(vertical = 4.dp),
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = stringResource(
                            MR.strings.ink_baixar_adiantado,
                        ),
                        style = MaterialTheme.typography.bodyLarge,
                    )
                    Text(
                        text = if (baixarAdiantado == 0) {
                            stringResource(
                                MR.strings
                                    .ink_baixar_adiantado_desligado,
                            )
                        } else {
                            stringResource(
                                MR.strings
                                    .ink_baixar_adiantado_ligado,
                            ) + " " + baixarAdiantado.toString()
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
            }
            // INKVERSE pacote 198: baixar episodio novo
            // automaticamente, igual ao manga. Nasce
            // desligado; categorias incluir/excluir, so
            // nao assistidos e teto por rodada.
            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_baixar_novos_automatico,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_baixar_novos_automatico_sub,
                ),
                marcado = baixarNovos,
                onMudar = { valor ->
                    baixarNovos = valor
                    AnimeDownloads.definirBaixarNovosAutomatico(
                        context,
                        valor,
                    )
                },
            )
            if (baixarNovos) {
                LinhaOpcaoDownload(
                    titulo = stringResource(
                        MR.strings
                            .ink_baixar_novos_so_nao_assistidos,
                    ),
                    subtitulo = stringResource(
                        MR.strings
                            .ink_baixar_novos_so_nao_assistidos_sub,
                    ),
                    marcado = baixarNovosSoNaoAssistidos,
                    onMudar = { valor ->
                        baixarNovosSoNaoAssistidos = valor
                        AnimeDownloads
                            .definirBaixarNovosSoNaoAssistidos(
                                context,
                                valor,
                            )
                    },
                )
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            val opcoes = listOf(5, 10, 20, 50)
                            val proximo = opcoes[
                                (
                                    opcoes.indexOf(baixarNovosTeto) +
                                        1
                                    ) % opcoes.size,
                            ]
                            baixarNovosTeto = proximo
                            AnimeDownloads.definirBaixarNovosTeto(
                                context,
                                proximo,
                            )
                        }
                        .padding(vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_baixar_novos_teto,
                            ),
                            style = MaterialTheme.typography.bodyLarge,
                        )
                        Text(
                            text = baixarNovosTeto.toString() +
                                " " + stringResource(
                                    MR.strings
                                        .ink_por_rodada_toque,
                                ),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            dialogoCategoriasNovos = true
                        }
                        .padding(vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_categorias_baixar_novos,
                            ),
                            style = MaterialTheme.typography.bodyLarge,
                        )
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_categorias_baixar_novos_sub,
                            ),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
            }
            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_agendar_downloads_madrugada,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_a_fila_so_baixa_dentro,
                ),
                marcado = agendarMadrugada,
                onMudar = { valor ->
                    agendarMadrugada = valor
                    AnimeDownloads.definirAgendarMadrugada(
                        context,
                        valor,
                    )
                },
            )
            if (agendarMadrugada) {
                LinhaHoraJanela(
                    titulo = stringResource(
                        MR.strings.ink_janela_comeca,
                    ),
                    hora = janelaInicio,
                    onMudar = { hora ->
                        janelaInicio = hora
                        AnimeDownloads.definirJanelaMadrugada(
                            context,
                            hora,
                            janelaFim,
                        )
                    },
                )
                LinhaHoraJanela(
                    titulo = stringResource(
                        MR.strings.ink_janela_termina,
                    ),
                    hora = janelaFim,
                    onMudar = { hora ->
                        janelaFim = hora
                        AnimeDownloads.definirJanelaMadrugada(
                            context,
                            janelaInicio,
                            hora,
                        )
                    },
                )
            }
            // INKVERSE pacote 159 (item 38 do PDF):
            // limite de espaco dos downloads em GB,
            // toque avanca igual ao limite de velocidade.
            // Sem limite por padrao; atingido, avisa aqui
            // e os novos downloads aguardam espaco.
            val limiteEspacoBytes = limiteEspacoGb.toLong() *
                1024L * 1024L * 1024L
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        val opcoes = listOf(
                            0,
                            1,
                            2,
                            5,
                            10,
                            20,
                            50,
                            100,
                        )
                        val proximo = opcoes[
                            (opcoes.indexOf(limiteEspacoGb) + 1) %
                                opcoes.size,
                        ]
                        limiteEspacoGb = proximo
                        AnimeDownloads.definirLimiteEspacoGb(
                            context,
                            proximo,
                        )
                    }
                    .padding(vertical = 4.dp),
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = stringResource(
                            MR.strings
                                .ink_limite_espaco_downloads,
                        ),
                        style = MaterialTheme.typography.bodyLarge,
                    )
                    Text(
                        text = if (limiteEspacoGb == 0) {
                            stringResource(
                                MR.strings
                                    .ink_sem_limite_espaco_toque,
                            )
                        } else {
                            "Até " + limiteEspacoGb +
                                " GB. Toque pra mudar"
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
            }
            if (limiteEspacoGb > 0 &&
                espacoUsado >= limiteEspacoBytes
            ) {
                Text(
                    text = stringResource(
                        MR.strings
                            .ink_limite_espaco_atingido_aviso,
                    ) + " (" +
                        formatarBytesDownload(espacoUsado) +
                        " de " +
                        formatarBytesDownload(
                            limiteEspacoBytes,
                        ) + ")",
                    style = MaterialTheme.typography.bodySmall,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.error,
                    modifier = Modifier.padding(vertical = 4.dp),
                )
            }
            // INKVERSE pacote 160 (item 39 do PDF):
            // baixar so carregando, desligado por
            // padrao; fora do carregador a fila fica
            // "Aguardando o carregador" e retoma
            // sozinha ao plugar.
            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_baixar_so_carregando,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_a_fila_so_baixa_carregando,
                ),
                marcado = baixarSoCarregando,
                onMudar = { valor ->
                    baixarSoCarregando = valor
                    AnimeDownloads.definirBaixarSoCarregando(
                        context,
                        valor,
                    )
                },
            )
            // INKVERSE pacote 348: gerenciador
            // externo igual ao AniZen, desligado
            // por padrao; app preferido entre os
            // instalados e legenda junto ligavel.
            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_gerenciador_externo_download,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_gerenciador_externo_sub,
                ),
                marcado = usarGerenciadorExterno,
                onMudar = { valor ->
                    usarGerenciadorExterno = valor
                    AnimeDownloads
                        .definirUsarGerenciadorExterno(
                            context,
                            valor,
                        )
                },
            )
            if (usarGerenciadorExterno) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable {
                            val opcoes = listOf("") +
                                gerenciadoresExternos.map {
                                    it.pacote
                                }
                            val indice = opcoes.indexOf(
                                pacoteGerenciadorExterno,
                            ).takeIf { it >= 0 } ?: 0
                            val proximo = opcoes[
                                (indice + 1) % opcoes.size,
                            ]
                            pacoteGerenciadorExterno = proximo
                            AnimeDownloads
                                .definirPacoteGerenciadorExterno(
                                    context,
                                    proximo,
                                )
                        }
                        .padding(vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_app_gerenciador_externo,
                            ),
                            style = MaterialTheme
                                .typography.bodyLarge,
                        )
                        Text(
                            text = if (
                                gerenciadoresExternos.isEmpty()
                            ) {
                                stringResource(
                                    MR.strings
                                        .ink_gerenciador_externo_nenhum_sub,
                                )
                            } else {
                                val nome = gerenciadoresExternos
                                    .firstOrNull {
                                        it.pacote ==
                                            pacoteGerenciadorExterno
                                    }?.nome ?: stringResource(
                                    MR.strings.ink_automatico_padrao,
                                )
                                nome + " • " + stringResource(
                                    MR.strings.ink_toque_pra_mudar,
                                )
                            },
                            style = MaterialTheme
                                .typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                }
            }
            LinhaOpcaoDownload(
                titulo = stringResource(
                    MR.strings.ink_baixar_legendas_junto,
                ),
                subtitulo = stringResource(
                    MR.strings.ink_baixar_legendas_junto_sub,
                ),
                marcado = baixarLegendasJunto,
                onMudar = { valor ->
                    baixarLegendasJunto = valor
                    AnimeDownloads.definirBaixarLegendasJunto(
                        context,
                        valor,
                    )
                },
            )
            // INKVERSE pacote 162 (item 41 do PDF):
            // contador de dados moveis (hoje, este mes
            // e total), com o Wi-Fi separado e zerar
            // com confirmacao. Nasce zerado.
            val resumo = resumoDados
            Column(modifier = Modifier.padding(vertical = 4.dp)) {
                Text(
                    text = stringResource(
                        MR.strings.ink_contador_dados_moveis,
                    ),
                    style = MaterialTheme.typography.bodyLarge,
                )
                if (resumo != null && !resumo.suportado) {
                    Text(
                        text = stringResource(
                            MR.strings
                                .ink_contador_dados_nao_suportado,
                        ),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                } else if (resumo != null) {
                    Text(
                        text = stringResource(MR.strings.ink_hoje) +
                            ": " +
                            formatarBytesDownload(
                                resumo.movelHojeBytes,
                            ) +
                            " - " +
                            stringResource(
                                MR.strings.ink_este_mes,
                            ) +
                            ": " +
                            formatarBytesDownload(
                                resumo.movelMesBytes,
                            ) +
                            " - " +
                            stringResource(MR.strings.ink_total) +
                            ": " +
                            formatarBytesDownload(
                                resumo.movelTotalBytes,
                            ),
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = FontWeight.SemiBold,
                    )
                    Text(
                        text = stringResource(
                            MR.strings.ink_no_wifi,
                        ) +
                            " - " +
                            stringResource(MR.strings.ink_hoje) +
                            ": " +
                            formatarBytesDownload(
                                resumo.wifiHojeBytes,
                            ) +
                            " - " +
                            stringResource(
                                MR.strings.ink_este_mes,
                            ) +
                            ": " +
                            formatarBytesDownload(
                                resumo.wifiMesBytes,
                            ) +
                            " - " +
                            stringResource(MR.strings.ink_total) +
                            ": " +
                            formatarBytesDownload(
                                resumo.wifiTotalBytes,
                            ),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
                Text(
                    text = stringResource(
                        MR.strings.ink_contador_dados_explicacao,
                    ),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme
                        .onSurfaceVariant,
                )
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { confirmarZerarDados = true }
                        .padding(vertical = 4.dp),
                ) {
                    Icon(
                        MaterialSymbols.Rounded.Refresh,
                        contentDescription = stringResource(
                            MR.strings.ink_zerar_contador,
                        ),
                        tint = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(Modifier.width(8.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_zerar_contador,
                        ),
                        style = MaterialTheme.typography.bodyLarge,
                    )
                }
            }
            // INKVERSE pacote 80: apagar de uma vez os
            // baixados ja assistidos, so com confirmacao
            // mostrando quantos e quanto espaco libera.
            val vistos = baixadosAssistidos
            if (vistos != null && vistos.episodios > 0) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { paraApagarVistos = vistos }
                        .padding(vertical = 4.dp),
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_apagar_vistos,
                            ),
                            style = MaterialTheme.typography.bodyLarge,
                        )
                        Text(
                            text = vistos.episodios.toString() +
                                " " +
                                stringResource(
                                    MR.strings.ink_episodios,
                                ).lowercase() +
                                " - " +
                                formatarBytesDownload(vistos.bytes),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                    Spacer(Modifier.width(12.dp))
                    Icon(
                        MaterialSymbols.Rounded.Delete,
                        contentDescription = stringResource(
                            MR.strings.ink_apagar_vistos,
                        ),
                        tint = MaterialTheme.colorScheme
                            .onSurfaceVariant,
                    )
                }
            }
        }
        if (itens.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Icon(
                        MaterialSymbols.Rounded.Download,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.size(48.dp),
                    )
                    Spacer(Modifier.height(12.dp))
                    Text(
                        text = stringResource(MR.strings.ink_nenhum_episodio_baixado_ainda_abra),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        } else {
            val grupos = agruparDownloads(itens)
            LazyColumn(
                contentPadding = PaddingValues(
                    start = 12.dp,
                    end = 12.dp,
                    top = 4.dp,
                    bottom = 16.dp,
                ),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                modifier = Modifier.fillMaxSize(),
            ) {
                if (espacosPorAnime.isNotEmpty()) {
                    item(key = "titulo-espaco-por-anime") {
                        Column {
                            Text(
                                text = stringResource(
                                    MR.strings.ink_espaco_por_anime,
                                ),
                                style = MaterialTheme.typography.titleSmall,
                                fontWeight = FontWeight.Bold,
                                color = MaterialTheme.colorScheme.primary,
                                modifier = Modifier.padding(
                                    start = 4.dp,
                                    top = 6.dp,
                                ),
                            )
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_espaco_por_anime_explicacao,
                                ),
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme
                                    .colorScheme.onSurfaceVariant,
                                modifier = Modifier.padding(start = 4.dp),
                            )
                        }
                    }
                    items(
                        espacosPorAnime,
                        key = { espaco ->
                            "espaco-" + espaco.fonteId + "-" +
                                espaco.animeUrl.ifBlank {
                                    espaco.animeTitulo
                                }
                        },
                    ) { espaco ->
                        LinhaEspacoAnimeDownload(
                            espaco = espaco,
                            espacoUsado = espacoUsado,
                            onApagar = { paraApagarAnime = espaco },
                        )
                    }
                }
                grupos.forEach { (tituloGrupo, itensGrupo) ->
                    item(key = "grupo-" + tituloGrupo) {
                        Text(
                            text = tituloGrupo,
                            style = MaterialTheme.typography.titleSmall,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.padding(
                                start = 4.dp,
                                top = 6.dp,
                            ),
                        )
                    }
                    items(itensGrupo, key = { it.id }) { item ->
                        LinhaDownloadAnime(
                            item = item,
                            onPausar = {
                                AnimeDownloads.pausar(context, item.id)
                            },
                            onRetomar = {
                                AnimeDownloads.retomar(context, item.id)
                            },
                            onCancelar = {
                                AnimeDownloads.cancelar(context, item.id)
                            },
                            onTentarDeNovo = {
                                AnimeDownloads.tentarDeNovo(
                                    context,
                                    item.id,
                                )
                            },
                            onAssistir = { assistir(item) },
                            onExportar = { exportar(item) },
                            onApagar = { paraApagar = item },
                            onMoverTopo = {
                                AnimeDownloads.moverNaFila(
                                    context,
                                    item.id,
                                    paraTopo = true,
                                )
                            },
                            onMoverFim = {
                                AnimeDownloads.moverNaFila(
                                    context,
                                    item.id,
                                    paraTopo = false,
                                )
                            },
                            onMoverAnimeTopo = {
                                AnimeDownloads.moverAnimeNaFila(
                                    context,
                                    item.id,
                                    paraTopo = true,
                                )
                            },
                            onMoverAnimeFim = {
                                AnimeDownloads.moverAnimeNaFila(
                                    context,
                                    item.id,
                                    paraTopo = false,
                                )
                            },
                        )
                    }
                }
            }
        }
    }
}

// INKVERSE pacote 79 (item 34 do PDF de sugestoes): linha
// do espaco por anime - capa, titulo, tamanho, episodios e
// fatia do espaco usado, com apagar tudo daquele anime.
@Composable
private fun LinhaEspacoAnimeDownload(
    espaco: EspacoAnimeDownload,
    espacoUsado: Long,
    onApagar: () -> Unit,
) {
    val fracao = if (espacoUsado > 0) {
        (espaco.bytes.toFloat() / espacoUsado.toFloat())
            .coerceIn(0f, 1f)
    } else {
        0f
    }
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(
                RoundedCornerShape(
                    LocalAppLayout.current.cantoCartao,
                ),
            )
            .background(MaterialTheme.colorScheme.surfaceContainerLow)
            .padding(10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(
                modifier = Modifier
                    .size(width = 52.dp, height = 76.dp)
                    .clip(
                        RoundedCornerShape(
                            LocalAppLayout.current.cantoCapa,
                        ),
                    )
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                if (!espaco.capa.isNullOrBlank()) {
                    AsyncImage(
                        // INKVERSE pacote 353: capa com a fonte
                        // junto, nao a URL crua (340).
                        model = CapaFonteAnime(
                            fonteId = espaco.fonteId,
                            url = espaco.capa.orEmpty(),
                            naBiblioteca = true,
                        ),
                        contentDescription = espaco.animeTitulo,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Text(
                        text = espaco.animeTitulo.take(1).uppercase(),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = TraducaoAutomatica.textoTraduzido(
                        espaco.animeTitulo,
                    ),
                    style = MaterialTheme.typography.bodyLarge,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                val contagemEpisodios =
                    if (espaco.concluidos == espaco.episodios) {
                        espaco.episodios.toString()
                    } else {
                        espaco.concluidos.toString() + "/" +
                            espaco.episodios.toString()
                    }
                Text(
                    text = formatarBytesDownload(espaco.bytes) +
                        " - " + contagemEpisodios + " " +
                        stringResource(MR.strings.ink_episodios)
                            .lowercase(),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.primary,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                if (espacoUsado > 0) {
                    Text(
                        text = (fracao * 100).toInt().toString() +
                            "% " +
                            stringResource(
                                MR.strings.ink_do_espaco_usado,
                            ),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme
                            .colorScheme.onSurfaceVariant,
                    )
                }
            }
            IconButton(onClick = onApagar) {
                Icon(
                    MaterialSymbols.Rounded.Delete,
                    contentDescription = stringResource(
                        MR.strings.ink_apagar_downloads_do_anime,
                    ),
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        if (espacoUsado > 0) {
            Spacer(Modifier.height(8.dp))
            LinearProgressIndicator(
                progress = { fracao },
                modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}

@Composable
private fun LinhaOpcaoDownload(
    titulo: String,
    subtitulo: String,
    marcado: Boolean,
    onMudar: (Boolean) -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = titulo,
                style = MaterialTheme.typography.bodyLarge,
            )
            Text(
                text = subtitulo,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Spacer(Modifier.width(12.dp))
        Switch(checked = marcado, onCheckedChange = onMudar)
    }
}

// INKVERSE pacote 158 (item 37 do PDF): hora da
// janela de madrugada; tocar avanca uma hora, igual a
// linha do limite de velocidade.
@Composable
private fun LinhaHoraJanela(
    titulo: String,
    hora: Int,
    onMudar: (Int) -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onMudar((hora + 1) % 24) }
            .padding(vertical = 4.dp),
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = titulo + " " +
                    hora.toString().padStart(2, '0') + ":00",
                style = MaterialTheme.typography.bodyLarge,
            )
            Text(
                text = stringResource(
                    MR.strings.ink_toque_pra_mudar_hora,
                ),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

@Composable
private fun LinhaDownloadAnime(
    item: DownloadAnimeItem,
    onPausar: () -> Unit,
    onRetomar: () -> Unit,
    onCancelar: () -> Unit,
    onTentarDeNovo: () -> Unit,
    onAssistir: () -> Unit,
    onExportar: () -> Unit,
    onApagar: () -> Unit,
    onMoverTopo: () -> Unit,
    onMoverFim: () -> Unit,
    onMoverAnimeTopo: () -> Unit,
    onMoverAnimeFim: () -> Unit,
) {
    // INKVERSE pacote 204: menu de reordenar a fila,
    // igual ao manga. Quem esta baixando ou ja baixou
    // nao se move.
    var menuAberto by remember { mutableStateOf(false) }
    val movivel = item.estado != EstadoDownloadAnime.BAIXANDO &&
        item.estado != EstadoDownloadAnime.CONCLUIDO
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceContainerLow)
            .padding(10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(
                modifier = Modifier
                    .size(width = 52.dp, height = 76.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                if (!item.capa.isNullOrBlank()) {
                    AsyncImage(
                        // INKVERSE pacote 353: capa com a fonte
                        // junto, nao a URL crua (340).
                        model = CapaFonteAnime(
                            fonteId = item.fonteId,
                            url = item.capa.orEmpty(),
                            naBiblioteca = true,
                        ),
                        contentDescription = item.animeTitulo,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Text(
                        text = item.animeTitulo.take(1).uppercase(),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = TraducaoAutomatica.textoTraduzido(
                        item.animeTitulo,
                    ),
                    style = MaterialTheme.typography.bodyLarge,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    text = rotuloEpisodioDownload(item),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.primary,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                val servidorQualidade = listOfNotNull(
                    item.servidor.takeIf { it.isNotBlank() },
                    item.qualidade?.takeIf { it > 0 }?.let { it.toString() + "p" },
                ).joinToString(" • ")
                if (servidorQualidade.isNotBlank()) {
                    Text(
                        text = servidorQualidade,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Text(
                    text = rotuloEstadoDownload(item),
                    style = MaterialTheme.typography.bodySmall,
                    color = if (item.estado == EstadoDownloadAnime.ERRO) {
                        MaterialTheme.colorScheme.error
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }
            Column {
                when (item.estado) {
                    EstadoDownloadAnime.BAIXANDO,
                    EstadoDownloadAnime.NA_FILA,
                    EstadoDownloadAnime.AGUARDANDO_WIFI,
                    EstadoDownloadAnime.AGUARDANDO_HORARIO,
                    EstadoDownloadAnime.AGUARDANDO_ESPACO,
                    EstadoDownloadAnime.AGUARDANDO_CARREGADOR,
                    -> {
                        IconButton(onClick = onPausar) {
                            Icon(
                                MaterialSymbols.RoundedFilled.Pause,
                                contentDescription = stringResource(MR.strings.ink_pausar_download),
                            )
                        }
                        IconButton(onClick = onCancelar) {
                            Icon(
                                MaterialSymbols.Rounded.Close,
                                contentDescription = stringResource(MR.strings.ink_cancelar_download),
                                tint = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                    EstadoDownloadAnime.PAUSADO -> {
                        IconButton(onClick = onRetomar) {
                            Icon(
                                MaterialSymbols.RoundedFilled.PlayArrow,
                                contentDescription = stringResource(MR.strings.ink_retomar_download),
                                tint = MaterialTheme.colorScheme.primary,
                            )
                        }
                        IconButton(onClick = onCancelar) {
                            Icon(
                                MaterialSymbols.Rounded.Close,
                                contentDescription = stringResource(MR.strings.ink_cancelar_download),
                                tint = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                    EstadoDownloadAnime.ERRO -> {
                        IconButton(onClick = onTentarDeNovo) {
                            Icon(
                                MaterialSymbols.Rounded.Refresh,
                                contentDescription = stringResource(MR.strings.ink_tentar_de_novo),
                                tint = MaterialTheme.colorScheme.primary,
                            )
                        }
                        IconButton(onClick = onCancelar) {
                            Icon(
                                MaterialSymbols.Rounded.Close,
                                contentDescription = stringResource(MR.strings.ink_cancelar_download),
                                tint = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                    EstadoDownloadAnime.CONCLUIDO -> {
                        IconButton(onClick = onAssistir) {
                            Icon(
                                MaterialSymbols.RoundedFilled.PlayArrow,
                                contentDescription = stringResource(MR.strings.ink_assistir_offline),
                                tint = MaterialTheme.colorScheme.primary,
                            )
                        }
                        IconButton(onClick = onApagar) {
                            Icon(
                                MaterialSymbols.Rounded.Delete,
                                contentDescription = stringResource(MR.strings.ink_apagar_download),
                                tint = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                    }
                }
                if (movivel) {
                    Box {
                        IconButton(
                            onClick = { menuAberto = true },
                        ) {
                            Icon(
                                MaterialSymbols.Rounded.MoreVert,
                                contentDescription = stringResource(
                                    MR.strings.ink_reordenar_fila,
                                ),
                                tint = MaterialTheme.colorScheme
                                    .onSurfaceVariant,
                            )
                        }
                        DropdownMenu(
                            expanded = menuAberto,
                            onDismissRequest = {
                                menuAberto = false
                            },
                        ) {
                            DropdownMenuItem(
                                text = {
                                    Text(
                                        stringResource(
                                            MR.strings
                                                .ink_mover_pro_topo,
                                        ),
                                    )
                                },
                                onClick = {
                                    menuAberto = false
                                    onMoverTopo()
                                },
                            )
                            DropdownMenuItem(
                                text = {
                                    Text(
                                        stringResource(
                                            MR.strings
                                                .ink_mover_pro_fim,
                                        ),
                                    )
                                },
                                onClick = {
                                    menuAberto = false
                                    onMoverFim()
                                },
                            )
                            DropdownMenuItem(
                                text = {
                                    Text(
                                        stringResource(
                                            MR.strings
                                                .ink_mover_anime_pro_topo,
                                        ),
                                    )
                                },
                                onClick = {
                                    menuAberto = false
                                    onMoverAnimeTopo()
                                },
                            )
                            DropdownMenuItem(
                                text = {
                                    Text(
                                        stringResource(
                                            MR.strings
                                                .ink_mover_anime_pro_fim,
                                        ),
                                    )
                                },
                                onClick = {
                                    menuAberto = false
                                    onMoverAnimeFim()
                                },
                            )
                        }
                    }
                }
            }
        }
        if (item.estado == EstadoDownloadAnime.CONCLUIDO) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.End,
            ) {
                TextButton(onClick = onExportar) {
                    Icon(
                        MaterialSymbols.Rounded.Share,
                        contentDescription = null,
                        modifier = Modifier.size(18.dp),
                    )
                    Spacer(Modifier.width(6.dp))
                    Text(
                        stringResource(
                            MR.strings.ink_exportar_episodio,
                        ),
                    )
                }
            }
        }
        if (item.estado == EstadoDownloadAnime.BAIXANDO ||
            item.estado == EstadoDownloadAnime.PAUSADO
        ) {
            Spacer(Modifier.height(8.dp))
            if (item.progresso > 0f) {
                LinearProgressIndicator(
                    progress = { item.progresso.coerceIn(0f, 1f) },
                    modifier = Modifier.fillMaxWidth(),
                )
            } else if (item.estado == EstadoDownloadAnime.BAIXANDO) {
                LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
            } else {
                LinearProgressIndicator(
                    progress = { 0f },
                    modifier = Modifier.fillMaxWidth(),
                )
            }
        }
        val textoBytes = textoBytesDownload(item)
        if (textoBytes != null) {
            Spacer(Modifier.height(4.dp))
            Text(
                text = textoBytes,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        if (!item.erro.isNullOrBlank()) {
            Spacer(Modifier.height(4.dp))
            Text(
                text = item.erro,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.error,
            )
        }
    }
}

private fun agruparDownloads(
    itens: List<DownloadAnimeItem>,
): List<Pair<String, List<DownloadAnimeItem>>> {
    val ordem = listOf(
        EstadoDownloadAnime.BAIXANDO to "Baixando agora",
        EstadoDownloadAnime.NA_FILA to "Na fila",
        EstadoDownloadAnime.AGUARDANDO_WIFI to "Aguardando Wi-Fi",
        EstadoDownloadAnime.AGUARDANDO_HORARIO to "Aguardando o horário",
        EstadoDownloadAnime.AGUARDANDO_ESPACO to "Aguardando espaço",
        EstadoDownloadAnime.AGUARDANDO_CARREGADOR to
            "Aguardando o carregador",
        EstadoDownloadAnime.PAUSADO to "Pausados",
        EstadoDownloadAnime.ERRO to "Com erro",
        EstadoDownloadAnime.CONCLUIDO to "Baixados",
    )
    return ordem.mapNotNull { (estado, titulo) ->
        val doGrupo = itens.filter { it.estado == estado }
        if (doGrupo.isEmpty()) {
            null
        } else {
            val ordenados = if (estado == EstadoDownloadAnime.CONCLUIDO) {
                doGrupo.sortedByDescending { it.criadoEm }
            } else {
                // INKVERSE pacote 204: a tela mostra a
                // ordem da fila que ele escolheu.
                doGrupo.sortedWith(
                    compareBy<DownloadAnimeItem> { it.ordemFila }
                        .thenBy { it.criadoEm },
                )
            }
            titulo to ordenados
        }
    }
}

private fun rotuloEpisodioDownload(item: DownloadAnimeItem): String {
    if (item.episodioNome.isNotBlank()) return item.episodioNome
    if (item.episodioNumero > 0) {
        val numero = if (item.episodioNumero % 1.0 == 0.0) {
            item.episodioNumero.toInt().toString()
        } else {
            item.episodioNumero.toString()
        }
        return "Episódio " + numero
    }
    return "Episódio"
}

private fun rotuloEstadoDownload(item: DownloadAnimeItem): String {
    val base = when (item.estado) {
        EstadoDownloadAnime.NA_FILA -> "Na fila"
        EstadoDownloadAnime.BAIXANDO -> "Baixando"
        EstadoDownloadAnime.PAUSADO -> "Pausado"
        EstadoDownloadAnime.AGUARDANDO_WIFI -> "Aguardando Wi-Fi"
        EstadoDownloadAnime.AGUARDANDO_HORARIO -> "Aguardando o horário"
        EstadoDownloadAnime.AGUARDANDO_ESPACO -> "Aguardando espaço"
        EstadoDownloadAnime.AGUARDANDO_CARREGADOR ->
            "Aguardando o carregador"
        EstadoDownloadAnime.CONCLUIDO -> "Baixado"
        EstadoDownloadAnime.ERRO -> "Erro"
    }
    val mostraPorcentagem = item.estado == EstadoDownloadAnime.BAIXANDO ||
        item.estado == EstadoDownloadAnime.PAUSADO
    return if (mostraPorcentagem && item.progresso > 0f) {
        base + " • " +
            (item.progresso.coerceIn(0f, 1f) * 100).toInt() + "%"
    } else {
        base
    }
}

private fun textoBytesDownload(item: DownloadAnimeItem): String? {
    val baixados = item.baixadosBytes
    val total = item.totalBytes
    return when {
        total > 0 && baixados > 0 && item.estado !=
            EstadoDownloadAnime.CONCLUIDO ->
            formatarBytesDownload(baixados) + " de " +
                formatarBytesDownload(total)
        item.estado == EstadoDownloadAnime.CONCLUIDO &&
            maxOf(baixados, total) > 0 ->
            "Tamanho: " + formatarBytesDownload(maxOf(baixados, total))
        baixados > 0 -> formatarBytesDownload(baixados) + " baixados"
        total > 0 -> "Tamanho: " + formatarBytesDownload(total)
        else -> null
    }
}

private fun formatarBytesDownload(bytes: Long): String {
    if (bytes <= 0) return "0 MB"
    val kb = 1024.0
    val mb = kb * 1024.0
    val gb = mb * 1024.0
    val locale = Locale("pt", "BR")
    return when {
        bytes >= gb -> String.format(locale, "%.2f GB", bytes / gb)
        bytes >= mb -> String.format(locale, "%.1f MB", bytes / mb)
        else -> String.format(locale, "%.0f KB", bytes / kb)
    }
}

private fun uriLegendaLocal(url: String): String {
    val limpa = url.trim()
    return if (limpa.startsWith("http://") ||
        limpa.startsWith("https://") ||
        limpa.startsWith("file:") ||
        limpa.startsWith("content:")
    ) {
        limpa
    } else {
        Uri.fromFile(File(limpa)).toString()
    }
}
