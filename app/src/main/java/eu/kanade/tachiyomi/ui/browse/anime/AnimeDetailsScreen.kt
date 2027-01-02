package eu.kanade.tachiyomi.ui.browse.anime

import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import android.widget.Toast
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LocalMinimumInteractiveComponentSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.SuggestionChip
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.core.content.FileProvider
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.navigation3.runtime.result.LocalResultEventBus
import coil3.asDrawable
import coil3.compose.AsyncImage
import coil3.imageLoader
import coil3.request.ImageRequest
import coil3.size.Size
import eu.kanade.presentation.manga.components.MangaCover
import eu.kanade.tachiyomi.animesource.model.FetchType
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.data.coil.CapaFonteAnime
import eu.kanade.tachiyomi.data.library.MedicoesDesempenho
import eu.kanade.tachiyomi.ui.home.TabEvent
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import eu.kanade.tachiyomi.util.TraducaoAutomatica
import eu.kanade.tachiyomi.util.system.copyToClipboard
import eu.kanade.tachiyomi.util.system.getBitmapOrNull
import eu.kanade.tachiyomi.util.system.toast
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.designsystem.utils.LarguraConteudoDetalhes
import mihon.core.designsystem.utils.isExpandedWidthWindow
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.AnimeDownloadsRoute
import mihon.core.navigation.AnimeSourcePreferencesRoute
import mihon.core.navigation.AnimeSourceRoute
import mihon.core.navigation.LocalNavigator
import mihon.core.navigation.WebViewRoute
import mihon.icons.custommaterialsymbols.CustomMaterialSymbols
import mihon.icons.custommaterialsymbols.rounded.DownloadCircle
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.automirroredrounded.FormatListBulleted
import mihon.icons.materialsymbols.rounded.AttachMoney
import mihon.icons.materialsymbols.rounded.Block
import mihon.icons.materialsymbols.rounded.BookmarkAdd
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Close
import mihon.icons.materialsymbols.rounded.Delete
import mihon.icons.materialsymbols.rounded.DoneAll
import mihon.icons.materialsymbols.rounded.Download
import mihon.icons.materialsymbols.rounded.Edit
import mihon.icons.materialsymbols.rounded.Error
import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.rounded.FilterList
import mihon.icons.materialsymbols.rounded.Folder
import mihon.icons.materialsymbols.rounded.HourglassEmpty
import mihon.icons.materialsymbols.rounded.Image
import mihon.icons.materialsymbols.rounded.Info
import mihon.icons.materialsymbols.rounded.KeyboardArrowDown
import mihon.icons.materialsymbols.rounded.KeyboardArrowUp
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Person
import mihon.icons.materialsymbols.rounded.Public
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.rounded.Save
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.Settings
import mihon.icons.materialsymbols.rounded.Share
import mihon.icons.materialsymbols.rounded.SwapCalls
import mihon.icons.materialsymbols.rounded.Sync
import mihon.icons.materialsymbols.roundedfilled.Bookmark
import mihon.icons.materialsymbols.roundedfilled.Brush
import mihon.icons.materialsymbols.roundedfilled.CheckCircle
import mihon.icons.materialsymbols.roundedfilled.Favorite
import mihon.icons.materialsymbols.roundedfilled.Pause
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import org.json.JSONArray
import org.json.JSONObject
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import tachiyomi.presentation.core.util.secondaryItemAlpha
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * INKVERSE - Detalhes do anime, episódios e escolha de vídeo (fase 2b).
 *
 * Abre o anime na fonte, lista temporadas (quando a fonte usa seasons)
 * ou episódios, e ao tocar num episódio busca os servidores/qualidades
 * (hosters) pra tocar no player da fase 1 com os headers que a fonte
 * exigir. Sem banco: tudo em memória. Torrent/magnet e servidor HTTP
 * local da fonte não tocam nesta versão — a tela avisa em vez de travar.
 */

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AnimeDetailsScreen(fonteId: Long, animeUrl: String) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    // INKVERSE pacote 100: voltar pra raiz e abrir
    // a busca global ao tocar num item da ordem.
    val resultEventBus = LocalResultEventBus.current
    val escopo = rememberCoroutineScope()

    var carregada by remember { mutableStateOf(AnimeFontes.fonte(fonteId)) }
    var anime by remember {
        mutableStateOf(
            AnimeFontes.animeVisto(fonteId, animeUrl)
                ?.let { sanitizarAnime(it, animeUrl) },
        )
    }
    var episodios by remember { mutableStateOf<List<SEpisode>>(emptyList()) }
    var temporadas by remember { mutableStateOf<List<SAnime>>(emptyList()) }
    // INKVERSE (auditoria 39): relacionados opcionais,
    // buscados a parte; vazio = secao nao aparece.
    var relacionados by remember {
        mutableStateOf<List<Pair<String, List<SAnime>>>>(emptyList())
    }
    var relacionadosBuscados by remember { mutableStateOf(false) }
    // INKVERSE pacote 355: Relations no menu dos
    // detalhes; folha propria com carregando e
    // vazio dito na tela, reusando a mesma busca
    // e os mesmos grupos da secao do fim (39).
    var relacionadosCarregando by remember {
        mutableStateOf(false)
    }
    var mostrarRelacionados by remember {
        mutableStateOf(false)
    }
    var geracaoRelacionados by remember { mutableStateOf(0) }
    var tarefaRelacionados by remember { mutableStateOf<Job?>(null) }
    var carregando by remember { mutableStateOf(true) }
    var erro by remember { mutableStateOf<String?>(null) }
    // INKVERSE pacote 203: filtros e ordenacao de
    // episodios salvos por anime (e como padrao),
    // igual aos capitulos do manga.
    val filtrosIniciais = remember {
        lerFiltrosEpisodios(context, fonteId, animeUrl)
    }
    var ordemCrescente by remember {
        mutableStateOf(filtrosIniciais.ordemCrescente)
    }
    var mostrarFolhaEpisodios by remember { mutableStateOf(false) }
    var somenteNaoVistos by remember {
        mutableStateOf(filtrosIniciais.somenteNaoVistos)
    }
    var somenteFiller by remember {
        mutableStateOf(filtrosIniciais.somenteFiller)
    }
    var scannerFiltro by remember {
        mutableStateOf(filtrosIniciais.scanner)
    }
    var listaSimples by remember {
        mutableStateOf(filtrosIniciais.listaSimples)
    }
    var confirmarRemoverBiblioteca by remember {
        mutableStateOf(false)
    }
    var apagarDownloadsAoRemover by remember {
        mutableStateOf(false)
    }
    var mostrarIntervalo by remember { mutableStateOf(false) }
    var repetidoParaMigrar by remember {
        mutableStateOf<AnimeRepetido?>(null)
    }
    LaunchedEffect(
        ordemCrescente,
        somenteNaoVistos,
        somenteFiller,
        scannerFiltro,
        listaSimples,
    ) {
        salvarFiltrosEpisodios(
            context,
            fonteId,
            animeUrl,
            FiltrosEpisodiosAnime(
                ordemCrescente = ordemCrescente,
                somenteNaoVistos = somenteNaoVistos,
                somenteFiller = somenteFiller,
                scanner = scannerFiltro,
                listaSimples = listaSimples,
            ),
        )
    }
    var animeIdSalvo by remember { mutableStateOf<Long?>(null) }
    var naBiblioteca by remember { mutableStateOf(false) }
    // INKVERSE pacote 91: marcado pra assistir depois.
    var assistirDepois by remember { mutableStateOf(false) }
    // INKVERSE pacote 93: fontes onde o mesmo anime
    // ja esta na biblioteca (aviso de repetido).
    var repetidos by remember {
        mutableStateOf<List<AnimeRepetido>>(emptyList())
    }
    // INKVERSE pacote 94: anotacao livre do anime.
    var anotacao by remember { mutableStateOf<String?>(null) }
    var mostrarAnotacao by remember { mutableStateOf(false) }
    var textoAnotacao by remember { mutableStateOf("") }
    // INKVERSE pacote 99: trailer oficial do anime,
    // buscado no AniList ao tocar no botao.
    var buscandoTrailer by remember { mutableStateOf(false) }
    var trailerUrl by remember { mutableStateOf<String?>(null) }
    var mostrarCategorias by remember { mutableStateOf(false) }
    var mostrarMigracao by remember { mutableStateOf(false) }
    var mostrarMonitoramento by remember {
        mutableStateOf(false)
    }
    // INKVERSE (auditoria 55): capa ampliada igual ao manga.
    var mostrarCapa by remember { mutableStateOf(false) }
    var categoriasIniciais by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    // INKVERSE pacote 71: pastas e capa personalizada.
    var mostrarPastas by remember { mutableStateOf(false) }
    var pastasIniciais by remember {
        mutableStateOf<Set<Long>>(emptySet())
    }
    var mostrarTrocarCapa by remember { mutableStateOf(false) }
    var capaPersonalizada by remember {
        mutableStateOf<String?>(null)
    }

    fun abrirCategorias() {
        val atual = anime ?: return
        escopo.launch {
            runCatching {
                val id = AnimeBanco.sincronizar(
                    context,
                    fonteId,
                    atual,
                    emptyList(),
                )
                categoriasIniciais = if (id >= 0) {
                    AnimeBanco.categoriasDoAnime(context, id)
                } else {
                    emptySet()
                }
                mostrarCategorias = true
            }
        }
    }

    fun abrirPastas() {
        val atual = anime ?: return
        escopo.launch {
            runCatching {
                val id = AnimeBanco.sincronizar(
                    context,
                    fonteId,
                    atual,
                    emptyList(),
                )
                pastasIniciais = if (id >= 0) {
                    AnimeBanco.pastasDoAnime(context, id)
                } else {
                    emptySet()
                }
                mostrarPastas = true
            }
        }
    }

    // Capa personalizada guardada no banco; sem ela, a
    // tela usa a capa da fonte como antes.
    // INKVERSE pacote 91: estado da lista "quero
    // assistir depois" ao abrir os detalhes.
    LaunchedEffect(fonteId, animeUrl) {
        assistirDepois = runCatching {
            AnimeBanco.estaAssistirDepois(context, fonteId, animeUrl)
        }.getOrDefault(false)
    }

    // INKVERSE pacote 94: anotacao guardada ao abrir
    // os detalhes.
    LaunchedEffect(fonteId, animeUrl) {
        anotacao = runCatching {
            AnimeBanco.anotacao(context, fonteId, animeUrl)
        }.getOrDefault(null)
    }

    // INKVERSE pacote 93: se o mesmo anime ja esta
    // na biblioteca por outra fonte, avisa nos
    // detalhes sem bloquear salvar nesta. Ja salvo
    // nesta fonte: sem aviso.
    val tituloAtual = anime?.title
    LaunchedEffect(tituloAtual, naBiblioteca) {
        repetidos = if (tituloAtual.isNullOrBlank() ||
            naBiblioteca
        ) {
            emptyList()
        } else {
            runCatching {
                AnimeBanco.repetidosEmOutraFonte(
                    context,
                    fonteId,
                    tituloAtual,
                )
            }.getOrDefault(emptyList())
        }
    }

    LaunchedEffect(fonteId, animeUrl) {
        capaPersonalizada = try {
            AnimeBanco.capaPersonalizada(context, fonteId, animeUrl)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }
    var episodiosSalvos by remember {
        mutableStateOf<Map<String, EpisodioSalvo>>(emptyMap())
    }

    val downloads by AnimeDownloads.itens.collectAsState()
    var modoFolhaBaixar by remember { mutableStateOf(false) }
    var dialogoBaixado by remember {
        mutableStateOf<Pair<SEpisode, DownloadAnimeItem>?>(null)
    }
    var baixandoProximos by remember { mutableStateOf(false) }
    // INKVERSE pacote 195 (paridade manga x anime):
    // selecao em lote de episodios nos detalhes, igual
    // aos capitulos do manga: segurar entra, tocar
    // alterna, segurar de novo marca o intervalo.
    var episodiosSelecionados by remember {
        mutableStateOf<Set<String>>(emptySet())
    }
    var ultimoEpisodioSelecionado by remember {
        mutableStateOf<String?>(null)
    }
    var processandoEpisodiosLote by remember {
        mutableStateOf(false)
    }
    var mostrarBaixarProximos by remember {
        mutableStateOf(false)
    }
    var confirmarApagarDownloadsEpisodios by remember {
        mutableStateOf(false)
    }
    var episodioEscolhido by remember { mutableStateOf<SEpisode?>(null) }
    var videos by remember { mutableStateOf<List<VideoEscolhivel>>(emptyList()) }
    var carregandoVideos by remember { mutableStateOf(false) }
    // INKVERSE pacote 320: o que a tela de
    // carregando do toque direto esta dizendo.
    var servidoresResponderam by remember {
        mutableStateOf(0)
    }
    var fonteDemorandoBusca by remember {
        mutableStateOf(false)
    }
    var erroVideos by remember { mutableStateOf<String?>(null) }
    // Geracao + Job: resposta velha nao sobrescreve a atual, e
    // video do episodio A nunca aparece nem toca no episodio B.
    var geracao by remember { mutableStateOf(0) }
    var tarefa by remember { mutableStateOf<Job?>(null) }
    var geracaoVideos by remember { mutableStateOf(0) }
    var tarefaVideos by remember { mutableStateOf<Job?>(null) }

    fun carregar() {
        val atual = carregada
        if (atual == null) {
            // INKVERSE (auditoria 69): detalhes salvos
            // sem a fonte; recarregar pede a extensao.
            context.toast(
                "Fonte não instalada: instale a extensão " +
                    "pra recarregar, ou migre pra outra " +
                    "fonte no menu.",
            )
            return
        }
        geracao++
        tarefa?.cancel()
        val minhaGeracao = geracao
        carregando = true
        erro = null
        tarefa = escopo.launch {
            try {
                val base = anime ?: SAnime.create().apply {
                    url = animeUrl
                    title = ""
                }
                val resultado: Triple<SAnime, List<SEpisode>, List<SAnime>> =
                    chamarFonte {
                        withContext(Dispatchers.IO) {
                            val fonte = atual.fonte
                            if (base.fetch_type == FetchType.Seasons) {
                                val atualizacao = fonte.getAnimeSeasonUpdate(
                                    anime = base,
                                    seasons = emptyList(),
                                    fetchDetails = true,
                                    fetchSeasons = true,
                                )
                                Triple(atualizacao.anime, emptyList<SEpisode>(), atualizacao.seasons)
                            } else {
                                val atualizacao = fonte.getAnimeEpisodeUpdate(
                                    anime = base,
                                    episodes = emptyList(),
                                    fetchDetails = true,
                                    fetchEpisodes = true,
                                )
                                // Fonte pode revelar só nos detalhes que usa seasons.
                                if (atualizacao.anime.fetch_type == FetchType.Seasons &&
                                    atualizacao.episodes.isEmpty()
                                ) {
                                    val comTemporadas = fonte.getAnimeSeasonUpdate(
                                        anime = atualizacao.anime,
                                        seasons = emptyList(),
                                        fetchDetails = false,
                                        fetchSeasons = true,
                                    )
                                    Triple(comTemporadas.anime, emptyList<SEpisode>(), comTemporadas.seasons)
                                } else {
                                    Triple(atualizacao.anime, atualizacao.episodes, emptyList<SAnime>())
                                }
                            }
                        }
                    }
                if (minhaGeracao != geracao) return@launch
                // INKVERSE pacote 301: detalhes em
                // branco nao apagam nome/capa/autor/
                // estado que a lista ja tinha.
                anime = mesclarDetalhesAnime(
                    base,
                    resultado.first,
                    animeUrl,
                    resultado.second,
                )
                episodios = sanitizarEpisodios(resultado.second)
                temporadas = sanitizarTemporadas(resultado.third)
                AnimeFontes.lembrarAnime(
                    fonteId,
                    anime ?: resultado.first,
                )
                // Fase 3a: grava no banco (preserva favorito,
                // assistidos e posições) pra biblioteca/histórico.
                runCatching {
                    animeIdSalvo = AnimeBanco.sincronizar(
                        context = context,
                        fonteId = fonteId,
                        anime = anime ?: resultado.first,
                        episodios = episodios,
                    )
                    naBiblioteca = AnimeBanco.naBiblioteca(
                        context,
                        fonteId,
                        resultado.first.url,
                    )
                    episodiosSalvos = AnimeBanco.episodiosSalvos(
                        context,
                        animeIdSalvo ?: -1L,
                    )
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                if (minhaGeracao == geracao) {
                    erro = mensagemErroFonte(e)
                }
            } finally {
                if (minhaGeracao == geracao) {
                    carregando = false
                }
            }
        }
    }

    // INKVERSE (auditoria 39): relacionados em tarefa
    // separada, depois dos detalhes, sem travar a tela.
    // Erro/timeout/sem dados = secao some, sem aviso.
    fun carregarRelacionados() {
        val atual = carregada ?: return
        val base = anime ?: return
        relacionadosBuscados = true
        relacionadosCarregando = true
        geracaoRelacionados++
        tarefaRelacionados?.cancel()
        val minhaGeracao = geracaoRelacionados
        tarefaRelacionados = escopo.launch {
            val achados = try {
                buscarRelacionadosDaFonte(atual.fonte, base, animeUrl)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                emptyList()
            }
            if (minhaGeracao == geracaoRelacionados) {
                relacionados = achados
                relacionadosCarregando = false
            }
        }
    }

    fun tocarOffline(episodio: SEpisode, item: DownloadAnimeItem) {
        val arquivo = item.arquivo?.takeIf { it.isNotBlank() }
        if (arquivo == null) {
            context.toast("Este download ainda não tem arquivo pra assistir.")
            return
        }
        val legendasJson = JSONArray()
        item.legendas.forEach { (primeiro, segundo) ->
            // Aceita o par nos dois sentidos: caminho/idioma ou
            // idioma/caminho, e caminho local vira file://.
            val primeiroEhCaminho = primeiro.contains("/") ||
                primeiro.startsWith("http") ||
                primeiro.startsWith("content:")
            val bruto = if (primeiroEhCaminho) primeiro else segundo
            val idioma = if (primeiroEhCaminho) segundo else primeiro
            val urlLegenda = when {
                bruto.startsWith("http") || bruto.startsWith("file:") ||
                    bruto.startsWith("content:") -> bruto
                bruto.isBlank() -> ""
                else -> Uri.fromFile(File(bruto)).toString()
            }
            if (urlLegenda.isNotBlank()) {
                legendasJson.put(
                    JSONObject()
                        .put("url", urlLegenda)
                        .put("lang", idioma.ifBlank { "pt" }),
                )
            }
        }
        val titulo = listOfNotNull(
            anime?.title?.takeIf { it.isNotBlank() },
            episodio.name.takeIf { it.isNotBlank() },
        ).joinToString(" - ")
        val salvo = episodiosSalvos[episodio.url]
        val intent = Intent(context, PlayerActivity::class.java).apply {
            putExtra(
                PlayerActivity.EXTRA_URI,
                Uri.fromFile(File(arquivo)).toString(),
            )
            putExtra(PlayerActivity.EXTRA_TITULO, titulo)
            putExtra(PlayerActivity.EXTRA_HEADERS, JSONObject().toString())
            putExtra(PlayerActivity.EXTRA_LEGENDAS, legendasJson.toString())
            val idAnime = animeIdSalvo ?: item.animeId
            if (idAnime >= 0) {
                putExtra(PlayerActivity.EXTRA_ANIME_ID, idAnime)
            }
            val idEpisodio = salvo?.id ?: item.episodioId
            if (idEpisodio >= 0) {
                putExtra(PlayerActivity.EXTRA_EPISODIO_ID, idEpisodio)
            }
            salvo?.let {
                putExtra(PlayerActivity.EXTRA_POSICAO_MS, it.posicaoMs)
            }
            putExtra(PlayerActivity.EXTRA_FONTE_ID, fonteId)
            putExtra(PlayerActivity.EXTRA_ANIME_URL, item.animeUrl)
            putExtra(
                PlayerActivity.EXTRA_ANIME_TITULO,
                anime?.title?.takeIf { it.isNotBlank() }
                    ?: item.animeTitulo,
            )
            putExtra(PlayerActivity.EXTRA_SERVIDOR, item.servidor)
            putExtra(PlayerActivity.EXTRA_QUALIDADE, item.qualidade ?: -1)
            putExtra(PlayerActivity.EXTRA_ORDEM_CRESCENTE, ordemCrescente)
        }
        context.startActivity(intent)
    }

    fun enfileirarEpisodio(
        episodio: SEpisode,
        escolhivel: VideoEscolhivel,
        lembrar: Boolean = true,
        // INKVERSE pacote 348: so a folha de
        // baixar um episodio passa true; lote
        // continua na fila interna.
        externoSeLigado: Boolean = false,
    ): String? {
        if (lembrar) {
            lembrarEscolhaVideo(
                context = context,
                baixar = true,
                servidor = escolhivel.servidor,
                qualidade = qualidadeDoVideo(escolhivel.video),
            )
        }
        return runCatching {
            AnimeDownloads.enfileirar(
                context = context,
                fonteId = fonteId,
                animeUrl = anime?.url ?: animeUrl,
                animeTitulo = anime?.title.orEmpty(),
                capa = anime?.thumbnail_url,
                episodioUrl = episodio.url,
                episodioNome = episodio.name.ifBlank {
                    if (episodio.episode_number > 0) {
                        "Episódio " + formatarNumero(
                            episodio.episode_number,
                        )
                    } else {
                        "Episódio"
                    }
                },
                episodioNumero = episodio.episode_number.toDouble(),
                animeId = animeIdSalvo ?: -1L,
                episodioId = episodiosSalvos[episodio.url]?.id ?: -1L,
                escolhivel = escolhivel,
                manualExterno = externoSeLigado,
            )
        }.getOrElse {
            "Não deu pra colocar o episódio na fila de download."
        }
    }

    fun tocar(escolhivel: VideoEscolhivel) {
        val video = escolhivel.video
        val servidor = escolhivel.servidor
        carregada ?: return
        val url = video.videoUrl.trim()
        when {
            url.isBlank() || url == "null" -> {
                erroVideos = "Este servidor não devolveu um link de vídeo."
                return
            }
        }
        val headersJson = JSONObject()
        escolhivel.headers.forEach { (nome, valor) ->
            if (!headersJson.has(nome)) headersJson.put(nome, valor)
        }
        val legendasJson = JSONArray()
        video.subtitleTracks.forEach { legenda ->
            legendasJson.put(
                JSONObject().put("url", legenda.url).put("lang", legenda.lang),
            )
        }
        val titulo = listOfNotNull(
            anime?.title?.takeIf { it.isNotBlank() },
            episodioEscolhido?.name?.takeIf { it.isNotBlank() },
        ).joinToString(" - ")
        val intent = Intent(context, PlayerActivity::class.java).apply {
            putExtra(PlayerActivity.EXTRA_URI, url)
            putExtra(PlayerActivity.EXTRA_TITULO, titulo)
            putExtra(PlayerActivity.EXTRA_HEADERS, headersJson.toString())
            putExtra(PlayerActivity.EXTRA_LEGENDAS, legendasJson.toString())
            putExtra(
                PlayerActivity.EXTRA_AUDIOS,
                audiosDoVideoJson(video),
            )
            putExtra(
                PlayerActivity.EXTRA_MPV_ARGS,
                mpvArgsDoVideoJson(video),
            )
            putExtra(
                PlayerActivity.EXTRA_TIMESTAMPS,
                timestampsDoVideoJson(video),
            )
            if (!video.mimeType.isNullOrBlank()) {
                putExtra(PlayerActivity.EXTRA_MIME, video.mimeType)
            }
            // Fase 3a: o player salva posição, assistido e histórico.
            animeIdSalvo?.let { putExtra(PlayerActivity.EXTRA_ANIME_ID, it) }
            episodioEscolhido?.let { episodio ->
                episodiosSalvos[episodio.url]?.let { salvo ->
                    putExtra(PlayerActivity.EXTRA_EPISODIO_ID, salvo.id)
                    putExtra(PlayerActivity.EXTRA_POSICAO_MS, salvo.posicaoMs)
                }
            }
            // Auditoria 6: proximo episodio no player. A lista
            // vem do banco; aqui vao so fonte, anime, servidor e
            // qualidade escolhidos e a ordem exibida. A chave do
            // id da fonte e a mesma do EXTRA_FONTE_ID.
            putExtra("inkverse_player_fonte_id", fonteId)
            putExtra(PlayerActivity.EXTRA_ANIME_URL, anime?.url ?: animeUrl)
            putExtra(PlayerActivity.EXTRA_ANIME_TITULO, anime?.title.orEmpty())
            putExtra(PlayerActivity.EXTRA_SERVIDOR, servidor)
            putExtra(
                PlayerActivity.EXTRA_QUALIDADE,
                qualidadeDoVideo(video) ?: -1,
            )
            putExtra(PlayerActivity.EXTRA_ORDEM_CRESCENTE, ordemCrescente)
            // INKVERSE pacote 259: alternativas do
            // episodio pro botao HQ do player e pra
            // queda automatica se a maior falhar.
            putExtra(
                PlayerActivity.EXTRA_ALTERNATIVAS,
                alternativasVideosJson(videos),
            )
        }
        lembrarEscolhaVideo(
            context = context,
            baixar = false,
            servidor = servidor,
            qualidade = qualidadeDoVideo(video),
        )
        episodioEscolhido = null
        modoFolhaBaixar = false
        context.startActivity(intent)
    }

    fun buscarVideos(episodio: SEpisode, baixar: Boolean = false) {
        val atual = carregada
        if (atual == null) {
            // INKVERSE (auditoria 69): episodio baixado
            // toca offline; online pede a extensao.
            context.toast(
                "Fonte não instalada: instale a extensão " +
                    "pra assistir online, ou migre pra " +
                    "outra fonte no menu.",
            )
            return
        }
        val animeAtual = anime ?: return
        modoFolhaBaixar = baixar
        // Episodio novo cancela a busca do anterior: video do
        // episodio A nao aparece (nem toca/grava) no episodio B.
        geracaoVideos++
        tarefaVideos?.cancel()
        val minhaGeracao = geracaoVideos
        episodioEscolhido = episodio
        videos = emptyList()
        erroVideos = null
        servidoresResponderam = 0
        fonteDemorandoBusca = false
        carregandoVideos = true
        tarefaVideos = escopo.launch {
            try {
                // O rotulo "no_hoster_list" ja vira o nome
                // da fonte dentro do resolver compartilhado.
                // INKVERSE pacote 291: servidores
                // chegando aos poucos na folha de
                // baixar. INKVERSE pacote 320: o
                // toque direto nao espera mais todos
                // os servidores pra entrar na maior
                // qualidade (259); decide numa janela
                // curta e entra no melhor que
                // respondeu, mirando o play em ate
                // uns 10s. Baixar continua esperando
                // a lista inteira pra folha mostrar
                // tudo.
                val aoChegarParciais:
                    (List<VideoEscolhivel>) -> Unit = { parciais ->
                        if (minhaGeracao == geracaoVideos) {
                            servidoresResponderam =
                                parciais.size
                            if (modoFolhaBaixar) {
                                videos = parciais
                            }
                        }
                    }
                suspend fun buscarUmaVez(): ResultadoBuscaVideos {
                    if (baixar) {
                        return buscarVideosEpisodioProgressivoDetalhado(
                            atual,
                            animeAtual,
                            episodio,
                            aoChegarParciais,
                        )
                    }
                    val servidorPref =
                        servidorPreferidoDaFonte(
                            context,
                            atual.pacote,
                        )
                    val qualidadePref =
                        qualidadePreferidaDaFonte(
                            context,
                            atual.pacote,
                        )
                    return buscarVideosEpisodioRapidoDetalhado(
                        atual,
                        animeAtual,
                        episodio,
                        aoChegarParciais,
                    ) { parciais ->
                        // Chegou o que ele prefere, ou
                        // 1080p: entra na hora, sem
                        // esperar servidor lento.
                        (
                            servidorPref != null &&
                                parciais.any {
                                    it.servidor.equals(
                                        servidorPref,
                                        ignoreCase = true,
                                    )
                                }
                            ) ||
                            (
                                qualidadePref != null &&
                                    parciais.any {
                                        (
                                            qualidadeDoVideo(
                                                it.video,
                                            ) ?: 0
                                            ) >= qualidadePref
                                    }
                                ) ||
                            parciais.any {
                                (
                                    qualidadeDoVideo(
                                        it.video,
                                    ) ?: 0
                                    ) >= 1080
                            }
                    }
                }
                var resultado = buscarUmaVez()
                if (minhaGeracao != geracaoVideos) return@launch
                // INKVERSE pacote 306: fonte que
                // respondeu vazia ganha uma nova
                // tentativa automatica; erro ou
                // demora nao, pra nao dobrar a
                // espera de quem ja esperou.
                if (resultado.videos.isEmpty() &&
                    resultado.podeTentarDeNovo
                ) {
                    resultado = buscarUmaVez()
                    if (minhaGeracao != geracaoVideos) {
                        return@launch
                    }
                }
                val encontrados = resultado.videos
                videos = encontrados
                if (encontrados.isEmpty()) {
                    erroVideos = resultado.motivoSemVideo
                        ?: "Nenhum servidor devolveu vídeo pra este episódio."
                } else if (!baixar) {
                    // INKVERSE pacote 259: toque normal
                    // entra direto no play, maior
                    // qualidade primeiro; trocar e na
                    // folha HQ dentro do player.
                    // INKVERSE pacote 298: com servidor
                    // e/ou qualidade preferidos nesta
                    // fonte, a preferencia dele manda;
                    // sem preferencia, maior qualidade.
                    registrarServidoresDaFonte(
                        context,
                        atual.pacote,
                        encontrados,
                    )
                    val direto = ordenarVideosPreferenciaFonte(
                        encontrados,
                        servidorPreferidoDaFonte(
                            context,
                            atual.pacote,
                        ),
                        qualidadePreferidaDaFonte(
                            context,
                            atual.pacote,
                        ),
                    ).firstOrNull()
                    if (direto != null) {
                        tocar(direto)
                        return@launch
                    }
                    erroVideos = resultado.motivoSemVideo
                        ?: "Nenhum servidor devolveu vídeo pra este episódio."
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Throwable) {
                if (minhaGeracao == geracaoVideos) {
                    erroVideos = mensagemErroFonte(e)
                }
            } finally {
                if (minhaGeracao == geracaoVideos) {
                    carregandoVideos = false
                }
            }
        }
    }

    fun abrirEpisodio(episodio: SEpisode) {
        // INKVERSE pacote 366: toque ate o
        // primeiro sinal de video no player.
        MedicoesDesempenho.marcarInicio(
            MedicoesDesempenho.PLAY,
        )
        val baixado = runCatching {
            AnimeDownloads.baixado(
                context,
                fonteId,
                anime?.url ?: animeUrl,
                episodio.url,
            )
        }.getOrNull()
        if (baixado != null && !baixado.arquivo.isNullOrBlank()) {
            tocarOffline(episodio, baixado)
        } else {
            buscarVideos(episodio)
        }
    }

    // INKVERSE pacote 195 (paridade manga x anime):
    // baixar proximos 1/5/10/25 e todos os nao
    // assistidos, igual aos capitulos do manga (antes
    // era so "proximos 5" fixo), e baixar os episodios
    // selecionados em lote. Ja baixado ou ja na fila
    // nao entra de novo. A fila que ja existe respeita
    // Wi-Fi, janela da madrugada, limite de espaco e
    // so carregando: quem nao pode baixar agora entra
    // aguardando, sem apagar nada. Em modo anonimo,
    // baixar continua sendo acao manual dele, igual
    // ao baixar um episodio.
    fun episodiosNaoAssistidosBaixaveis(): List<SEpisode> {
        return episodios.sortedWith(
            compareBy<SEpisode> { it.episode_number }
                .thenBy { it.date_upload }
                .thenBy { it.name.lowercase() },
        ).filter { episodio ->
            episodiosSalvos[episodio.url]?.assistido != true &&
                downloads.none { item ->
                    item.fonteId == fonteId &&
                        (
                            item.animeUrl == animeUrl ||
                                item.animeUrl == anime?.url
                            ) &&
                        item.episodioUrl == episodio.url
                }
        }
    }

    fun baixarEpisodiosEmLote(
        lista: List<SEpisode>,
        urlsParaLimpar: Set<String> = emptySet(),
    ) {
        if (baixandoProximos) return
        val atual = carregada
        val animeAtual = anime
        if (atual == null || animeAtual == null) {
            context.toast(
                context.stringResource(
                    MR.strings.ink_espere_anime_carregar_baixar,
                ),
            )
            return
        }
        if (lista.isEmpty()) {
            context.toast(
                context.stringResource(
                    MR.strings.ink_nenhum_episodio_pra_baixar,
                ),
            )
            return
        }
        baixandoProximos = true
        escopo.launch {
            var entraram = 0
            var falharam = 0
            var aguardandoEspaco = false
            try {
                val (servidor, qualidade) =
                    escolhaVideoLembrada(context, atual.pacote)
                for (episodio in lista) {
                    try {
                        val existente = runCatching {
                            AnimeDownloads.itemDe(
                                context,
                                fonteId,
                                animeAtual.url,
                                episodio.url,
                            )
                        }.getOrNull()
                        if (existente != null) {
                            falharam++
                            continue
                        }
                        val encontrados = buscarVideosEpisodio(
                            atual,
                            animeAtual,
                            episodio,
                        )
                        val escolhido = escolherVideoAutomatico(
                            videos = encontrados,
                            servidorPreferido = servidor,
                            qualidadePreferida = qualidade,
                        )
                        if (escolhido == null) {
                            falharam++
                        } else {
                            val erro = enfileirarEpisodio(
                                episodio,
                                escolhido,
                                lembrar = false,
                            )
                            when {
                                erro == null -> entraram++
                                // Entrou na fila aguardando
                                // espaco: conta como entrou,
                                // nao como falha.
                                erro.startsWith("Entrou na fila") -> {
                                    entraram++
                                    aguardandoEspaco = true
                                }
                                else -> falharam++
                            }
                        }
                    } catch (e: CancellationException) {
                        throw e
                    } catch (e: Throwable) {
                        falharam++
                    }
                }
            } catch (e: CancellationException) {
                throw e
            } finally {
                baixandoProximos = false
            }
            if (urlsParaLimpar.isNotEmpty()) {
                episodiosSelecionados =
                    episodiosSelecionados - urlsParaLimpar
                if (episodiosSelecionados.isEmpty()) {
                    ultimoEpisodioSelecionado = null
                }
            }
            var mensagem = when {
                entraram == 1 -> context.stringResource(
                    MR.strings.ink_episodio_entrou_fila,
                )
                entraram > 1 -> context.stringResource(
                    MR.strings.ink_episodios_entraram_fila,
                    entraram.toString(),
                )
                else -> context.stringResource(
                    MR.strings.ink_nenhum_episodio_entrou_fila,
                )
            }
            if (falharam > 0) {
                mensagem += " " + context.stringResource(
                    MR.strings.ink_episodios_nao_baixaram,
                    falharam.toString(),
                )
            }
            if (aguardandoEspaco) {
                mensagem += " " + context.stringResource(
                    MR.strings.ink_downloads_aguardando_espaco,
                )
            }
            context.toast(
                text = mensagem,
                duration = Toast.LENGTH_LONG,
            )
        }
    }

    fun baixarProximos(quantidade: Int?) {
        val baixaveis = episodiosNaoAssistidosBaixaveis()
        val proximos = if (quantidade == null) {
            baixaveis
        } else {
            baixaveis.take(quantidade)
        }
        if (proximos.isEmpty()) {
            context.toast(
                context.stringResource(
                    MR.strings.ink_nenhum_nao_assistido_baixar,
                ),
            )
            return
        }
        baixarEpisodiosEmLote(proximos)
    }

    fun baixarSelecionados() {
        val urls = episodiosSelecionados
        val lista = episodios.filter { it.url in urls }
            .sortedWith(
                compareBy<SEpisode> { it.episode_number }
                    .thenBy { it.date_upload }
                    .thenBy { it.name.lowercase() },
            )
        if (lista.isEmpty()) {
            context.toast(
                context.stringResource(
                    MR.strings.ink_nenhum_episodio_selecionado,
                ),
            )
            return
        }
        baixarEpisodiosEmLote(lista, urls)
    }

    // INKVERSE (auditoria 69): sem a extensao da
    // fonte, os detalhes abrem com os dados salvos no
    // banco (capa, sinopse, episodios, assistidos e
    // posicao). Migrar pra outra fonte funciona pelo
    // menu, sem instalar nada.
    fun carregarSalvo() {
        carregando = true
        escopo.launch {
            try {
                val salvo = withContext(Dispatchers.IO) {
                    AnimeBanco.animeDetalheSalvo(
                        context,
                        fonteId,
                        animeUrl,
                    )
                }
                if (salvo == null) {
                    erro = "Esta fonte não está mais " +
                        "carregada. Volte e abra de novo " +
                        "pela aba Fontes."
                } else {
                    anime = SAnime.create().apply {
                        url = animeUrl
                        title = salvo.titulo
                        thumbnail_url = salvo.capa
                        author = salvo.autor
                        artist = salvo.artista
                        description = salvo.descricao
                        genre = salvo.generos
                        status = salvo.status.toInt()
                        initialized = true
                    }
                    animeIdSalvo = salvo.id
                    naBiblioteca = salvo.naBiblioteca
                    val salvos = withContext(Dispatchers.IO) {
                        AnimeBanco.episodiosSalvos(
                            context,
                            salvo.id,
                        )
                    }
                    episodiosSalvos = salvos
                    episodios = salvos.values.map { episodio ->
                        SEpisode.create().apply {
                            url = episodio.url
                            name = episodio.nome
                            episode_number =
                                episodio.numero.toFloat()
                        }
                    }
                    erro = "Fonte não instalada: mostrando " +
                        "os dados salvos no aparelho. Pra " +
                        "assistir online, instale a " +
                        "extensão ou migre pra outra fonte " +
                        "no menu."
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                erro = "Esta fonte não está mais " +
                    "carregada. Volte e abra de novo " +
                    "pela aba Fontes."
            } finally {
                carregando = false
            }
        }
    }

    LaunchedEffect(fonteId, animeUrl) {
        runCatching { AnimeDownloads.inicializar(context) }
        // Sempre passa pela carga: preferencia da fonte que
        // mudou (dominio/site) recria a instancia antes de
        // buscar episodios e servidores.
        AnimeFontes.carregar(context)
        carregada = AnimeFontes.fonte(fonteId)
        if (anime == null) anime = AnimeFontes.animeVisto(fonteId, animeUrl)
        if (carregada != null) {
            carregar()
        } else {
            carregarSalvo()
        }
    }

    // INKVERSE (auditoria 39): uma busca por abertura,
    // so com os detalhes carregados (titulo/memo prontos
    // pra fonte que busca relacionados pelo nome).
    LaunchedEffect(carregando, anime?.url) {
        if (!carregando && erro == null && anime != null &&
            !relacionadosBuscados
        ) {
            carregarRelacionados()
        }
    }

    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        val id = animeIdSalvo ?: return@LifecycleEventEffect
        escopo.launch {
            runCatching {
                episodiosSalvos = AnimeBanco.episodiosSalvos(context, id)
            }
        }
    }

    val episodiosOrdenados = remember(
        episodios,
        ordemCrescente,
        somenteNaoVistos,
        somenteFiller,
        scannerFiltro,
        episodiosSalvos,
    ) {
        val filtrados = episodios.filter { episodio ->
            (
                !somenteNaoVistos ||
                    episodiosSalvos[episodio.url]?.assistido != true
                ) &&
                (!somenteFiller || episodio.fillermark) &&
                (scannerFiltro == null || episodio.scanlator == scannerFiltro)
        }
        val ordenados = filtrados.sortedWith(
            compareBy<SEpisode> { it.episode_number }
                .thenBy { it.date_upload }
                .thenBy { it.name.lowercase() },
        )
        if (ordemCrescente) ordenados else ordenados.reversed()
    }
    // Botao flutuante Iniciar/Continuar: primeiro nao assistido,
    // na ordem crescente, independente do filtro da lista.
    val proximoEpisodio = remember(episodios, episodiosSalvos) {
        episodios.sortedWith(
            compareBy<SEpisode> { it.episode_number }
                .thenBy { it.date_upload },
        ).firstOrNull { episodiosSalvos[it.url]?.assistido != true }
            ?: episodios.minByOrNull { it.episode_number }
    }
    val temProgresso = proximoEpisodio?.let {
        (episodiosSalvos[it.url]?.posicaoMs ?: 0L) > 0L
    } ?: false
    // Download de cada episodio deste anime, atualizado sozinho
    // quando o motor emite: icone e selo mudam sem recarregar.
    val downloadsPorEpisodio = remember(downloads, fonteId, anime?.url) {
        downloads.filter {
            it.fonteId == fonteId &&
                (it.animeUrl == animeUrl || it.animeUrl == anime?.url)
        }.sortedBy { it.estado == EstadoDownloadAnime.CONCLUIDO }
            .associateBy { it.episodioUrl }
    }

    // INKVERSE pacote 195: selecao em lote de episodios.
    // Intervalo segue a ordem visivel (filtro/ordenacao
    // atuais); selecionar todos/inverter valem pro que
    // esta na lista, igual aos capitulos do manga.
    fun alternarSelecaoEpisodio(episodio: SEpisode) {
        episodiosSelecionados =
            if (episodio.url in episodiosSelecionados) {
                episodiosSelecionados - episodio.url
            } else {
                episodiosSelecionados + episodio.url
            }
        ultimoEpisodioSelecionado = episodio.url
    }

    fun segurarEpisodio(episodio: SEpisode) {
        val ancora = ultimoEpisodioSelecionado
        if (episodiosSelecionados.isEmpty() || ancora == null) {
            episodiosSelecionados =
                episodiosSelecionados + episodio.url
        } else {
            val urlsVisiveis = episodiosOrdenados.map { it.url }
            val de = urlsVisiveis.indexOf(ancora)
            val ate = urlsVisiveis.indexOf(episodio.url)
            episodiosSelecionados = if (de >= 0 && ate >= 0) {
                val intervalo = urlsVisiveis.subList(
                    minOf(de, ate),
                    maxOf(de, ate) + 1,
                )
                episodiosSelecionados + intervalo
            } else {
                episodiosSelecionados + episodio.url
            }
        }
        ultimoEpisodioSelecionado = episodio.url
    }

    fun limparSelecaoEpisodios() {
        episodiosSelecionados = emptySet()
        ultimoEpisodioSelecionado = null
    }

    fun marcarEpisodiosEmLote(
        urls: Set<String>,
        assistido: Boolean,
    ) {
        if (processandoEpisodiosLote || urls.isEmpty()) return
        val selecionados = episodios.filter { it.url in urls }
        if (selecionados.isEmpty()) return
        processandoEpisodiosLote = true
        escopo.launch {
            try {
                val resultado = withContext(Dispatchers.IO) {
                    var id = animeIdSalvo ?: -1L
                    var salvos = episodiosSalvos
                    val atual = anime
                    if (
                        (
                            id < 0 ||
                                selecionados.any {
                                    salvos[it.url] == null
                                }
                            ) &&
                        atual != null
                    ) {
                        id = AnimeBanco.sincronizar(
                            context,
                            fonteId,
                            atual,
                            selecionados,
                        )
                        if (id >= 0) {
                            salvos = AnimeBanco.episodiosSalvos(
                                context,
                                id,
                            )
                        }
                    }
                    val ids = selecionados
                        .mapNotNull { salvos[it.url]?.id }
                        .distinct()
                    if (ids.isNotEmpty()) {
                        AnimeBanco.marcarEpisodiosAssistidos(
                            context,
                            id,
                            ids,
                            assistido,
                        )
                        if (id >= 0) {
                            salvos = AnimeBanco.episodiosSalvos(
                                context,
                                id,
                            )
                        }
                    }
                    Triple(id, salvos, ids)
                }
                if (resultado.first >= 0) {
                    animeIdSalvo = resultado.first
                }
                episodiosSalvos = resultado.second
                if (resultado.third.isEmpty()) {
                    context.toast(
                        context.stringResource(
                            MR.strings
                                .ink_nenhum_episodio_pra_marcar,
                        ),
                    )
                } else {
                    limparSelecaoEpisodios()
                    context.toast(
                        context.stringResource(
                            if (assistido) {
                                MR.strings
                                    .ink_episodios_marcados_assistidos
                            } else {
                                MR.strings
                                    .ink_episodios_marcados_nao_assistidos
                            },
                            resultado.third.size.toString(),
                        ),
                    )
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                context.toast(
                    e.message ?: e.javaClass.simpleName,
                )
            } finally {
                processandoEpisodiosLote = false
            }
        }
    }

    fun marcarAnterioresAssistidos() {
        val url = episodiosSelecionados.singleOrNull() ?: return
        val ordenados = episodios.sortedWith(
            compareBy<SEpisode> { it.episode_number }
                .thenBy { it.date_upload }
                .thenBy { it.name.lowercase() },
        )
        val indice = ordenados.indexOfFirst { it.url == url }
        val anteriores = if (indice > 0) {
            ordenados.take(indice).map { it.url }.toSet()
        } else {
            emptySet()
        }
        if (anteriores.isEmpty()) {
            context.toast(
                context.stringResource(
                    MR.strings.ink_nenhum_episodio_anterior,
                ),
            )
            return
        }
        marcarEpisodiosEmLote(anteriores, true)
    }

    fun abrirConfirmacaoApagarDownloadsEpisodios() {
        val total = downloadsPorEpisodio.count {
            it.key in episodiosSelecionados
        }
        if (total == 0) {
            context.toast(
                context.stringResource(
                    MR.strings.ink_nenhum_download_selecionado,
                ),
            )
        } else {
            confirmarApagarDownloadsEpisodios = true
        }
    }

    fun apagarDownloadsEpisodiosSelecionados() {
        val ids = downloadsPorEpisodio
            .filterKeys { it in episodiosSelecionados }
            .values
            .map { it.id }
            .distinct()
        confirmarApagarDownloadsEpisodios = false
        if (ids.isEmpty()) {
            context.toast(
                context.stringResource(
                    MR.strings.ink_nenhum_download_selecionado,
                ),
            )
            return
        }
        AnimeDownloads.apagarDownloads(context, ids)
        limparSelecaoEpisodios()
        context.toast(
            context.stringResource(
                MR.strings.ink_downloads_apagados_contagem,
                ids.size.toString(),
            ),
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
                .padding(horizontal = 4.dp, vertical = 4.dp),
        ) {
            IconButton(onClick = { navigator.pop() }) {
                Icon(
                    imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                    contentDescription = stringResource(MR.strings.ink_voltar),
                )
            }
            Text(
                text = anime?.title?.takeIf { it.isNotBlank() } ?: stringResource(MR.strings.ink_anime),
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            var menuDetalhesAberto by remember { mutableStateOf(false) }
            // INKVERSE pacote 294: automacao por
            // obra do Moku, ligada nos detalhes
            // so pra este anime.
            var automacaoBaixarAnime by remember(animeIdSalvo) {
                mutableStateOf(
                    animeIdSalvo?.let {
                        AnimeDownloads.automacaoBaixarAnime(
                            context,
                            it,
                        )
                    } ?: false,
                )
            }
            Box {
                IconButton(onClick = { menuDetalhesAberto = true }) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.MoreVert,
                        contentDescription = stringResource(MR.strings.ink_mais_opcoes),
                    )
                }
                DropdownMenu(
                    expanded = menuDetalhesAberto,
                    onDismissRequest = { menuDetalhesAberto = false },
                ) {
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_recarregar)) },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Refresh,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuDetalhesAberto = false
                            carregar()
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_compartilhar)) },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols.Rounded.Share,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuDetalhesAberto = false
                            val atual = anime
                            if (atual != null) {
                                // INKVERSE pacote 205: compartilha
                                // o endereco da pagina na fonte
                                // (getAnimeUrl), igual ao manga;
                                // antes URL relativa ia sem link
                                // e quem recebia nao abria nada.
                                val endereco = (
                                    carregada?.fonte as? AnimeHttpSource
                                    )?.let { fonteHttp ->
                                    urlWebDoAnime(fonteHttp, atual)
                                }
                                val texto = atual.title +
                                    (endereco?.let { "\n" + it } ?: "")
                                val intent = Intent(Intent.ACTION_SEND).apply {
                                    type = "text/plain"
                                    putExtra(Intent.EXTRA_TEXT, texto)
                                }
                                runCatching {
                                    context.startActivity(
                                        Intent.createChooser(
                                            intent,
                                            "Compartilhar anime",
                                        ),
                                    )
                                }
                            }
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_baixar_proximos_episodios)) },
                        leadingIcon = {
                            if (baixandoProximos) {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(20.dp),
                                    strokeWidth = 2.dp,
                                )
                            } else {
                                Icon(
                                    imageVector = MaterialSymbols
                                        .Rounded.Download,
                                    contentDescription = null,
                                )
                            }
                        },
                        enabled = !baixandoProximos &&
                            episodios.isNotEmpty(),
                        onClick = {
                            menuDetalhesAberto = false
                            mostrarBaixarProximos = true
                        },
                    )
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_downloads_de_anime)) },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols
                                    .Rounded.Download,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuDetalhesAberto = false
                            navigator.push(AnimeDownloadsRoute)
                        },
                    )
                    if (naBiblioteca) {
                        DropdownMenuItem(
                            text = { Text(stringResource(MR.strings.ink_categorias)) },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Edit,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                abrirCategorias()
                            },
                        )
                        DropdownMenuItem(
                            text = { Text(stringResource(MR.strings.ink_pastas)) },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Folder,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                abrirPastas()
                            },
                        )
                        DropdownMenuItem(
                            text = { Text(stringResource(MR.strings.ink_trocar_capa)) },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols.Rounded.Image,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                mostrarTrocarCapa = true
                            },
                        )
                        DropdownMenuItem(
                            text = {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_intervalo_atualizacao,
                                    ),
                                )
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols
                                        .Rounded.Schedule,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                mostrarIntervalo = true
                            },
                        )
                        DropdownMenuItem(
                            text = { Text(stringResource(MR.strings.ink_migrar_pra_outra_fonte)) },
                            leadingIcon = {
                                Icon(
                                    imageVector = MaterialSymbols
                                        .Rounded.SwapCalls,
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                mostrarMigracao = true
                            },
                        )
                    }
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_monitoramento)) },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols
                                    .Rounded.Schedule,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuDetalhesAberto = false
                            mostrarMonitoramento = true
                        },
                    )
                    // INKVERSE pacote 355: Relations no
                    // menu, sem precisar rolar ate o fim
                    // da lista de episodios pra achar a
                    // secao de relacionados (39).
                    DropdownMenuItem(
                        text = {
                            Text(
                                stringResource(
                                    MR.strings.ink_relacionados,
                                ),
                            )
                        },
                        leadingIcon = {
                            Icon(
                                imageVector = MaterialSymbols
                                    .AutoMirroredRounded
                                    .FormatListBulleted,
                                contentDescription = null,
                            )
                        },
                        onClick = {
                            menuDetalhesAberto = false
                            if (!relacionadosBuscados) {
                                carregarRelacionados()
                            }
                            mostrarRelacionados = true
                        },
                    )
                    // INKVERSE pacote 294: automacao
                    // por obra do Moku. So aparece com
                    // o anime salvo; ligar aqui nao
                    // liga o automatico geral.
                    if (animeIdSalvo != null) {
                        DropdownMenuItem(
                            text = {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_baixar_proximos_3_automatico,
                                    ),
                                )
                            },
                            leadingIcon = {
                                Icon(
                                    imageVector = if (
                                        automacaoBaixarAnime
                                    ) {
                                        MaterialSymbols
                                            .Rounded.Check
                                    } else {
                                        MaterialSymbols
                                            .Rounded.Download
                                    },
                                    contentDescription = null,
                                )
                            },
                            onClick = {
                                menuDetalhesAberto = false
                                val id = animeIdSalvo
                                if (id != null) {
                                    automacaoBaixarAnime =
                                        !automacaoBaixarAnime
                                    AnimeDownloads
                                        .definirAutomacaoBaixarAnime(
                                            context,
                                            id,
                                            automacaoBaixarAnime,
                                        )
                                }
                            },
                        )
                    }
                    // INKVERSE (auditoria 54): configuracoes
                    // sempre no menu, com tela do INKVERSE
                    // quando a fonte nao tem a propria.
                    DropdownMenuItem(
                        text = { Text(stringResource(MR.strings.ink_configuracoes_da_fonte)) },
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
                }
            }
        }

        if (episodiosSelecionados.isNotEmpty()) {
            // INKVERSE pacote 195: barra da selecao em
            // lote de episodios, com as acoes dos
            // capitulos do manga. Apagar downloads pede
            // confirmacao antes.
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState())
                    .padding(horizontal = 8.dp, vertical = 4.dp),
            ) {
                val ocupado = processandoEpisodiosLote ||
                    baixandoProximos
                IconButton(
                    onClick = { limparSelecaoEpisodios() },
                    enabled = !ocupado,
                ) {
                    Icon(
                        MaterialSymbols.Rounded.Close,
                        contentDescription = stringResource(
                            MR.strings.ink_limpar_selecao,
                        ),
                    )
                }
                Text(
                    text = stringResource(
                        MR.strings.ink_selecionados_contagem,
                        episodiosSelecionados.size,
                    ),
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold,
                )
                TextButton(
                    onClick = {
                        episodiosSelecionados =
                            episodiosOrdenados
                                .map { it.url }
                                .toSet()
                    },
                    enabled = !ocupado,
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_selecionar_todos,
                        ),
                    )
                }
                TextButton(
                    onClick = {
                        val visiveis = episodiosOrdenados
                            .map { it.url }
                            .toSet()
                        episodiosSelecionados =
                            visiveis - episodiosSelecionados
                    },
                    enabled = !ocupado,
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_inverter_selecao,
                        ),
                    )
                }
                TextButton(
                    onClick = {
                        marcarEpisodiosEmLote(
                            episodiosSelecionados,
                            true,
                        )
                    },
                    enabled = !ocupado,
                ) {
                    Text(
                        stringResource(
                            MR.strings.ink_marcar_como_assistido,
                        ),
                    )
                }
                TextButton(
                    onClick = {
                        marcarEpisodiosEmLote(
                            episodiosSelecionados,
                            false,
                        )
                    },
                    enabled = !ocupado,
                ) {
                    Text(
                        stringResource(
                            MR.strings
                                .ink_marcar_como_nao_assistido,
                        ),
                    )
                }
                TextButton(
                    onClick = { marcarAnterioresAssistidos() },
                    enabled = !ocupado &&
                        episodiosSelecionados.size == 1,
                ) {
                    Text(
                        stringResource(
                            MR.strings
                                .ink_marcar_anteriores_assistidos,
                        ),
                    )
                }
                TextButton(
                    onClick = { baixarSelecionados() },
                    enabled = !ocupado,
                ) {
                    Text(stringResource(MR.strings.ink_baixar))
                }
                TextButton(
                    onClick = {
                        abrirConfirmacaoApagarDownloadsEpisodios()
                    },
                    enabled = !ocupado,
                ) {
                    Text(
                        stringResource(
                            MR.strings
                                .ink_apagar_downloads_selecionados,
                        ),
                    )
                }
            }
        }

        if (baixandoProximos) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                CircularProgressIndicator(
                    modifier = Modifier.size(20.dp),
                    strokeWidth = 2.dp,
                )
                Spacer(Modifier.width(12.dp))
                Text(
                    text = stringResource(MR.strings.ink_buscando_servidores_pra_baixar),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }

        if (mostrarCategorias) {
            DialogoCategoriasAnime(
                iniciais = categoriasIniciais,
                onSalvar = { escolhidas ->
                    val atual = anime
                    if (atual != null) {
                        escopo.launch {
                            runCatching {
                                val id = AnimeBanco.sincronizar(
                                    context,
                                    fonteId,
                                    atual,
                                    emptyList(),
                                )
                                if (id >= 0) {
                                    AnimeBanco.definirCategorias(
                                        context,
                                        id,
                                        escolhidas,
                                    )
                                }
                            }
                        }
                    }
                },
                onFechar = { mostrarCategorias = false },
            )
        }

        if (mostrarPastas) {
            DialogoPastasAnime(
                iniciais = pastasIniciais,
                onSalvar = { escolhidas ->
                    val atual = anime
                    if (atual != null) {
                        escopo.launch {
                            runCatching {
                                val id = AnimeBanco.sincronizar(
                                    context,
                                    fonteId,
                                    atual,
                                    emptyList(),
                                )
                                if (id >= 0) {
                                    AnimeBanco.definirPastas(
                                        context,
                                        id,
                                        escolhidas,
                                    )
                                }
                            }
                        }
                    }
                },
                onFechar = { mostrarPastas = false },
            )
        }

        if (mostrarTrocarCapa) {
            DialogoTrocarCapaAnime(
                capaAtualPersonalizada = capaPersonalizada,
                onEscolher = { escolhida ->
                    val atual = anime
                    if (atual != null) {
                        escopo.launch {
                            runCatching {
                                val id = AnimeBanco.sincronizar(
                                    context,
                                    fonteId,
                                    atual,
                                    emptyList(),
                                )
                                if (id >= 0) {
                                    AnimeBanco.definirCapaPersonalizada(
                                        context,
                                        id,
                                        escolhida,
                                    )
                                    capaPersonalizada = escolhida
                                    context.toast(
                                        if (escolhida == null) {
                                            "Capa original de volta."
                                        } else {
                                            "Capa trocada."
                                        },
                                    )
                                }
                            }
                        }
                    }
                },
                onFechar = { mostrarTrocarCapa = false },
            )
        }

        repetidoParaMigrar?.let { repetido ->
            DialogoMigracaoAnime(
                fonteAtualId = repetido.fonteId,
                fonteAtualNome = AnimeFontes.fonte(repetido.fonteId)
                    ?.nome
                    ?: stringResource(
                        MR.strings.ink_fonte_nao_instalada,
                    ),
                animeAtual = SAnime.create().apply {
                    url = repetido.url
                    title = repetido.titulo
                },
                animeAtualId = repetido.animeId,
                onFechar = { repetidoParaMigrar = null },
                onConcluido = { _, _ ->
                    repetidoParaMigrar = null
                    repetidos = emptyList()
                    naBiblioteca = true
                },
                onAbrirDestino = { fonteDestinoId, urlDestino ->
                    repetidoParaMigrar = null
                    navigator.push(
                        AnimeDetailsRoute(fonteDestinoId, urlDestino),
                    )
                },
            )
        }

        if (mostrarMigracao) {
            val atualMigracao = anime
            if (atualMigracao != null) {
                DialogoMigracaoAnime(
                    fonteAtualId = fonteId,
                    fonteAtualNome = carregada?.nome
                        ?: stringResource(MR.strings.ink_fonte_nao_instalada),
                    animeAtual = atualMigracao,
                    animeAtualId = animeIdSalvo ?: -1L,
                    onFechar = { mostrarMigracao = false },
                    onConcluido = { _, _ -> naBiblioteca = false },
                    onAbrirDestino = { fonteDestinoId, urlDestino ->
                        mostrarMigracao = false
                        navigator.push(
                            AnimeDetailsRoute(fonteDestinoId, urlDestino),
                        )
                    },
                )
            }
        }

        if (confirmarRemoverBiblioteca) {
            val baixados = downloadsPorEpisodio.values
            AlertDialog(
                onDismissRequest = {
                    confirmarRemoverBiblioteca = false
                },
                title = {
                    Text(
                        stringResource(
                            MR.strings.ink_remover_da_biblioteca,
                        ),
                    )
                },
                text = {
                    Column {
                        Text(
                            stringResource(
                                MR.strings
                                    .ink_remover_da_biblioteca_confirmar,
                                "1",
                            ),
                        )
                        if (baixados.isNotEmpty()) {
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                            ) {
                                Checkbox(
                                    checked =
                                    apagarDownloadsAoRemover,
                                    onCheckedChange = {
                                        apagarDownloadsAoRemover =
                                            it
                                    },
                                )
                                Text(
                                    text = stringResource(
                                        MR.strings
                                            .ink_apagar_downloads_do_anime,
                                    ) + " (" + baixados.size + ")",
                                )
                            }
                        }
                    }
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            confirmarRemoverBiblioteca = false
                            val atual = anime
                            if (atual != null) {
                                escopo.launch {
                                    runCatching {
                                        naBiblioteca = AnimeBanco
                                            .alternarBiblioteca(
                                                context,
                                                fonteId,
                                                atual,
                                            )
                                        if (
                                            apagarDownloadsAoRemover
                                        ) {
                                            AnimeDownloads
                                                .apagarDownloads(
                                                    context,
                                                    baixados.map {
                                                        it.id
                                                    },
                                                )
                                        }
                                    }
                                }
                            }
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings.ink_remover_da_biblioteca,
                            ),
                            color = MaterialTheme.colorScheme.error,
                        )
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = {
                            confirmarRemoverBiblioteca = false
                        },
                    ) {
                        Text(stringResource(MR.strings.ink_cancelar))
                    }
                },
            )
        }

        if (mostrarIntervalo) {
            val atualIntervalo = remember {
                lerIntervaloAnime(context, fonteId, animeUrl)
            }
            AlertDialog(
                onDismissRequest = { mostrarIntervalo = false },
                title = {
                    Text(
                        stringResource(
                            MR.strings.ink_intervalo_atualizacao,
                        ),
                    )
                },
                text = {
                    Column {
                        Text(
                            stringResource(
                                MR.strings
                                    .ink_intervalo_atualizacao_explicacao,
                            ),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                        Spacer(Modifier.height(8.dp))
                        listOf(0, 1, 3, 7, 14, 30).forEach { dias ->
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        salvarIntervaloAnime(
                                            context,
                                            fonteId,
                                            animeUrl,
                                            dias,
                                        )
                                        mostrarIntervalo = false
                                    }
                                    .padding(vertical = 6.dp),
                            ) {
                                RadioButton(
                                    selected =
                                    atualIntervalo == dias,
                                    onClick = {
                                        salvarIntervaloAnime(
                                            context,
                                            fonteId,
                                            animeUrl,
                                            dias,
                                        )
                                        mostrarIntervalo = false
                                    },
                                )
                                Text(
                                    text = if (dias == 0) {
                                        stringResource(
                                            MR.strings.ink_padrao,
                                        )
                                    } else {
                                        stringResource(
                                            MR.strings.ink_dias_intervalo,
                                            dias.toString(),
                                        )
                                    },
                                )
                            }
                        }
                    }
                },
                confirmButton = {},
                dismissButton = {
                    TextButton(
                        onClick = { mostrarIntervalo = false },
                    ) {
                        Text(stringResource(MR.strings.ink_cancelar))
                    }
                },
            )
        }

        if (mostrarMonitoramento) {
            DialogoMonitoramentoAnime(
                fonteId = fonteId,
                animeUrl = animeUrl,
                titulo = anime?.title.orEmpty()
                    .ifBlank { stringResource(MR.strings.ink_anime) },
                episodiosVistos = episodiosSalvos.values
                    .count { it.assistido },
                episodiosTotal = episodios.size,
                onFechar = { mostrarMonitoramento = false },
            )
        }

        if (mostrarCapa) {
            anime?.let { atual ->
                DialogoCapaAnime(
                    anime = atual,
                    fonteId = fonteId,
                    capaPersonalizada = capaPersonalizada,
                    onFechar = { mostrarCapa = false },
                )
            }
        }

        when {
            carregando && anime?.title.isNullOrBlank() -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            erro != null && episodios.isEmpty() &&
                temporadas.isEmpty() &&
                anime?.title.isNullOrBlank() -> {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center,
                ) {
                    Text(
                        text = erro.orEmpty(),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.error,
                    )
                    Spacer(Modifier.height(16.dp))
                    Button(
                        onClick = {
                            carregar()
                            relacionadosBuscados = false
                        },
                    ) {
                        Text(stringResource(MR.strings.ink_tentar_de_novo))
                    }
                }
            }
            else -> {
                LazyColumn(
                    // INKVERSE pacote 167: em tablet a lista de
                    // episodios para na largura util e centraliza,
                    // sem esticar ate a borda.
                    modifier = Modifier
                        .align(Alignment.CenterHorizontally)
                        .widthIn(max = LarguraConteudoDetalhes)
                        .fillMaxSize(),
                    // INKVERSE (auditoria 55): sem margem
                    // lateral, igual ao manga - o fundo do
                    // cabecalho sangra ate a borda e cada
                    // secao poe o proprio respiro de 16dp.
                    contentPadding = androidx.compose.foundation
                        .layout.PaddingValues(bottom = 16.dp),
                ) {
                    item(key = "cabecalho") {
                        CabecalhoAnime(
                            anime = anime,
                            fonteId = fonteId,
                            naBiblioteca = naBiblioteca,
                            nomeFonte = carregada?.nome
                                ?: stringResource(MR.strings.ink_fonte_nao_instalada),
                            idiomaFonte = carregada?.idioma.orEmpty(),
                            capaPersonalizada = capaPersonalizada,
                            onCapaClick = {
                                if (!capaPersonalizada.isNullOrBlank() ||
                                    !anime?.thumbnail_url
                                        .isNullOrBlank()
                                ) {
                                    mostrarCapa = true
                                }
                            },
                        )
                        if (anime != null) {
                            // INKVERSE (auditoria 55): fileira
                            // de acoes igual a do manga (coracao
                            // da biblioteca, monitoramento e
                            // WebView; intervalo por obra nao
                            // existe no anime, fica de fora).
                            // Segurar na biblioteca escolhe as
                            // categorias, igual ao manga.
                            Row(
                                modifier = Modifier.padding(
                                    start = 16.dp,
                                    top = 8.dp,
                                    end = 16.dp,
                                ),
                            ) {
                                AcaoDetalhesAnime(
                                    rotulo = if (naBiblioteca) {
                                        stringResource(MR.strings.ink_na_biblioteca)
                                    } else {
                                        stringResource(MR.strings.ink_adicionar_a_biblioteca)
                                    },
                                    icone = if (naBiblioteca) {
                                        MaterialSymbols
                                            .RoundedFilled.Favorite
                                    } else {
                                        MaterialSymbols.Rounded.Favorite
                                    },
                                    ativo = naBiblioteca,
                                    onClick = {
                                        val atual = anime
                                            ?: return@AcaoDetalhesAnime
                                        if (naBiblioteca) {
                                            // INKVERSE pacote 203:
                                            // remover pede
                                            // confirmacao, igual
                                            // ao manga.
                                            apagarDownloadsAoRemover =
                                                false
                                            confirmarRemoverBiblioteca =
                                                true
                                            return@AcaoDetalhesAnime
                                        }
                                        escopo.launch {
                                            runCatching {
                                                val entrou = AnimeBanco
                                                    .alternarBiblioteca(
                                                        context,
                                                        fonteId,
                                                        atual,
                                                    )
                                                naBiblioteca = entrou
                                                if (entrou &&
                                                    AnimeBanco
                                                        .categorias(context)
                                                        .isNotEmpty()
                                                ) {
                                                    abrirCategorias()
                                                }
                                            }
                                        }
                                    },
                                    onLongClick = if (naBiblioteca) {
                                        { abrirCategorias() }
                                    } else {
                                        null
                                    },
                                )
                                // INKVERSE pacote 91: marcar
                                // pra assistir depois, sem
                                // por nem tirar da biblioteca.
                                AcaoDetalhesAnime(
                                    rotulo = if (assistirDepois) {
                                        stringResource(
                                            MR.strings
                                                .ink_na_lista_assistir_depois,
                                        )
                                    } else {
                                        stringResource(
                                            MR.strings.ink_assistir_depois,
                                        )
                                    },
                                    icone = if (assistirDepois) {
                                        MaterialSymbols
                                            .RoundedFilled.Bookmark
                                    } else {
                                        MaterialSymbols
                                            .Rounded.BookmarkAdd
                                    },
                                    ativo = assistirDepois,
                                    onClick = {
                                        val atual = anime
                                            ?: return@AcaoDetalhesAnime
                                        escopo.launch {
                                            runCatching {
                                                val marcado = AnimeBanco
                                                    .alternarAssistirDepois(
                                                        context,
                                                        fonteId,
                                                        atual,
                                                    )
                                                assistirDepois = marcado
                                                context.toast(
                                                    if (marcado) {
                                                        "Adicionado a " +
                                                            "Quero assistir " +
                                                            "depois"
                                                    } else {
                                                        "Tirado de Quero " +
                                                            "assistir depois"
                                                    },
                                                )
                                            }
                                        }
                                    },
                                )
                                AcaoDetalhesAnime(
                                    rotulo = stringResource(MR.strings.ink_monitoramento),
                                    icone = MaterialSymbols.Rounded.Sync,
                                    ativo = false,
                                    onClick = {
                                        mostrarMonitoramento = true
                                    },
                                )
                                // INKVERSE pacote 99: trailer
                                // oficial (AniList publico),
                                // abre no YouTube/navegador.
                                val trailerSemTexto = stringResource(
                                    MR.strings.ink_trailer_sem,
                                )
                                val trailerErroTexto = stringResource(
                                    MR.strings.ink_trailer_erro,
                                )
                                AcaoDetalhesAnime(
                                    rotulo = if (buscandoTrailer) {
                                        stringResource(
                                            MR.strings
                                                .ink_trailer_buscando,
                                        )
                                    } else {
                                        stringResource(
                                            MR.strings.ink_trailer,
                                        )
                                    },
                                    icone = MaterialSymbols
                                        .RoundedFilled.PlayArrow,
                                    ativo = trailerUrl != null,
                                    onClick = {
                                        val atual = anime
                                            ?: return@AcaoDetalhesAnime
                                        val conhecida = trailerUrl
                                        if (conhecida != null) {
                                            abrirTrailer(
                                                context,
                                                conhecida,
                                                trailerErroTexto,
                                            )
                                            return@AcaoDetalhesAnime
                                        }
                                        if (buscandoTrailer) {
                                            return@AcaoDetalhesAnime
                                        }
                                        buscandoTrailer = true
                                        escopo.launch {
                                            val resultado =
                                                withContext(
                                                    Dispatchers.IO,
                                                ) {
                                                    runCatching {
                                                        TrailerAnime.buscar(
                                                            context,
                                                            fonteId,
                                                            animeUrl,
                                                            atual.title,
                                                        )
                                                    }.getOrNull()
                                                }
                                            buscandoTrailer = false
                                            when {
                                                resultado == null ->
                                                    context.toast(
                                                        trailerErroTexto,
                                                    )
                                                resultado.isBlank() ->
                                                    context.toast(
                                                        trailerSemTexto,
                                                    )
                                                else -> {
                                                    trailerUrl = resultado
                                                    abrirTrailer(
                                                        context,
                                                        resultado,
                                                        trailerErroTexto,
                                                    )
                                                }
                                            }
                                        }
                                    },
                                )
                                // INKVERSE (auditoria 56): igual ao
                                // manga - a URL vem da fonte
                                // (getAnimeUrl) e abre na WebView
                                // de dentro do app. Antes montava
                                // baseUrl + caminho e abria
                                // ACTION_VIEW externo; URL sem
                                // esquema valido virava busca no
                                // navegador e caia no Google.
                                val fonteHttp =
                                    carregada?.fonte as? AnimeHttpSource
                                if (fonteHttp != null) {
                                    AcaoDetalhesAnime(
                                        rotulo = stringResource(MR.strings.ink_webview),
                                        icone = MaterialSymbols.Rounded.Public,
                                        ativo = false,
                                        onClick = {
                                            val atual = anime
                                                ?: return@AcaoDetalhesAnime
                                            val urlWeb = urlWebDoAnime(
                                                fonteHttp,
                                                atual,
                                            )
                                            if (urlWeb == null) {
                                                context.toast(
                                                    "Esta fonte não deu o " +
                                                        "endereço da página " +
                                                        "deste anime.",
                                                )
                                            } else {
                                                navigator.push(
                                                    WebViewRoute(
                                                        url = urlWeb,
                                                        initialTitle =
                                                        atual.title,
                                                        animeSourceId = fonteId,
                                                    ),
                                                )
                                            }
                                        },
                                        onLongClick = {
                                            val atual = anime
                                                ?: return@AcaoDetalhesAnime
                                            val urlWeb = urlWebDoAnime(
                                                fonteHttp,
                                                atual,
                                            )
                                            if (urlWeb == null) {
                                                context.toast(
                                                    "Esta fonte não deu o " +
                                                        "endereço da página " +
                                                        "deste anime.",
                                                )
                                            } else {
                                                context.copyToClipboard(
                                                    urlWeb,
                                                    urlWeb,
                                                )
                                            }
                                        },
                                    )
                                }
                            }
                            // INKVERSE pacote 93: aviso de
                            // repetido entre fontes, sem
                            // bloquear salvar nesta fonte.
                            if (repetidos.isNotEmpty()) {
                                val nomeDesconhecida = stringResource(
                                    MR.strings.ink_fonte_nao_instalada,
                                )
                                val nomes = repetidos.map { rep ->
                                    AnimeFontes.fonte(rep.fonteId)?.nome
                                        ?: nomeDesconhecida
                                }.distinct()
                                Surface(
                                    modifier = Modifier.padding(
                                        start = 16.dp,
                                        top = 12.dp,
                                        end = 16.dp,
                                    ),
                                    shape = MaterialTheme.shapes.medium,
                                    color = MaterialTheme.colorScheme
                                        .secondaryContainer,
                                ) {
                                    Row(
                                        modifier = Modifier.padding(12.dp),
                                        verticalAlignment =
                                        Alignment.CenterVertically,
                                    ) {
                                        Icon(
                                            imageVector = MaterialSymbols
                                                .Rounded.Info,
                                            contentDescription = null,
                                            modifier = Modifier.size(20.dp),
                                            tint = MaterialTheme.colorScheme
                                                .onSecondaryContainer,
                                        )
                                        Spacer(Modifier.width(8.dp))
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_repetido_outra_fonte,
                                            ) + " " +
                                                nomes.joinToString(", "),
                                            style = MaterialTheme.typography
                                                .bodyMedium,
                                            color = MaterialTheme.colorScheme
                                                .onSecondaryContainer,
                                            modifier =
                                            Modifier.weight(1f),
                                        )
                                        // INKVERSE pacote 203:
                                        // duplicado com acao de
                                        // migrar pra esta fonte,
                                        // sem salvar duplicado.
                                        TextButton(
                                            onClick = {
                                                repetidoParaMigrar =
                                                    repetidos.first()
                                            },
                                        ) {
                                            Text(
                                                stringResource(
                                                    MR.strings.ink_migrar,
                                                ),
                                            )
                                        }
                                    }
                                }
                            }
                            // INKVERSE pacote 104: aviso de
                            // continuacao ainda nao salva,
                            // so pra anime da biblioteca;
                            // tocar busca nas fontes.
                            FaixaContinuacaoAnime(
                                fonteId = fonteId,
                                animeUrl = animeUrl,
                                titulo = anime?.title.orEmpty(),
                                mostrar = naBiblioteca,
                                onBuscar = { tituloBusca ->
                                    navigator.popToRoot()
                                    resultEventBus
                                        .sendResult<TabEvent>(
                                            TabEvent
                                                .AnimeSearchQuery(
                                                    tituloBusca,
                                                ),
                                        )
                                },
                            )
                            anime?.let { DescricaoAnime(it, fonteId) }
                            // INKVERSE pacote 94: anotacao
                            // livre do anime, editavel e
                            // apagavel, guardada no banco.
                            // Tocar abre o editor.
                            Surface(
                                modifier = Modifier
                                    .padding(
                                        start = 16.dp,
                                        top = 12.dp,
                                        end = 16.dp,
                                    )
                                    .clickable {
                                        textoAnotacao = anotacao ?: ""
                                        mostrarAnotacao = true
                                    },
                                shape = MaterialTheme.shapes.medium,
                                color = MaterialTheme.colorScheme
                                    .surfaceVariant,
                            ) {
                                Row(
                                    modifier = Modifier.padding(12.dp),
                                    verticalAlignment =
                                    Alignment.CenterVertically,
                                ) {
                                    Icon(
                                        imageVector = MaterialSymbols
                                            .Rounded.Edit,
                                        contentDescription = null,
                                        modifier = Modifier.size(20.dp),
                                        tint = MaterialTheme.colorScheme
                                            .onSurfaceVariant,
                                    )
                                    Spacer(Modifier.width(8.dp))
                                    Column {
                                        Text(
                                            text = stringResource(
                                                MR.strings
                                                    .ink_minha_anotacao,
                                            ),
                                            style = MaterialTheme
                                                .typography.titleSmall,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                        Text(
                                            text = anotacao
                                                ?: stringResource(
                                                    MR.strings
                                                        .ink_anotacao_dica,
                                                ),
                                            style = MaterialTheme
                                                .typography.bodyMedium,
                                            color = MaterialTheme
                                                .colorScheme
                                                .onSurfaceVariant,
                                        )
                                    }
                                }
                            }
                        }
                        if (carregando) {
                            Spacer(Modifier.height(12.dp))
                            CircularProgressIndicator(
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                        }
                        erro?.let {
                            Spacer(Modifier.height(8.dp))
                            Text(
                                text = it,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.error,
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                        }
                        Spacer(Modifier.height(16.dp))
                    }
                    if (temporadas.isNotEmpty()) {
                        item(key = "titulo-temporadas") {
                            // Temporadas como abas rolaveis, igual ao
                            // print (Specials/Extras). INKVERSE
                            // (auditoria 39): titulo com contagem e
                            // a temporada atual destacada; tocar
                            // nela nao empilha a mesma tela.
                            Text(
                                text = "Temporadas (" + temporadas.size + ")",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                            Spacer(Modifier.height(8.dp))
                            Row(
                                modifier = Modifier
                                    .horizontalScroll(
                                        rememberScrollState(),
                                    )
                                    .padding(horizontal = 16.dp),
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                            ) {
                                temporadas.forEach { temporada ->
                                    val atual = temporada.url == animeUrl
                                    FilterChip(
                                        selected = atual,
                                        onClick = {
                                            if (!atual) {
                                                AnimeFontes.lembrarAnime(
                                                    fonteId,
                                                    temporada,
                                                )
                                                navigator.push(
                                                    AnimeDetailsRoute(
                                                        fonteId,
                                                        temporada.url,
                                                    ),
                                                )
                                            }
                                        },
                                        label = { Text(temporada.title) },
                                    )
                                }
                            }
                            Spacer(Modifier.height(8.dp))
                        }
                    } else {
                        item(key = "titulo-episodios") {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(
                                        horizontal = 16.dp,
                                        vertical = 4.dp,
                                    ),
                            ) {
                                Text(
                                    text = episodios.size.toString() +
                                        if (episodios.size == 1) {
                                            " episódio"
                                        } else {
                                            " episódios"
                                        },
                                    style = MaterialTheme.typography.titleMedium,
                                    color = MaterialTheme.colorScheme
                                        .onBackground,
                                    modifier = Modifier.weight(1f),
                                )
                                IconButton(
                                    onClick = {
                                        mostrarFolhaEpisodios = true
                                    },
                                ) {
                                    Icon(
                                        imageVector = MaterialSymbols
                                            .Rounded.FilterList,
                                        contentDescription =
                                        stringResource(MR.strings.ink_filtrar_ordenar_e_visualizar_episodios),
                                    )
                                }
                            }
                            if (!carregando && episodios.isEmpty()) {
                                Text(
                                    text = stringResource(MR.strings.ink_a_fonte_nao_listou_nenhum),
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier.padding(
                                        horizontal = 16.dp,
                                    ),
                                )
                            }
                            Spacer(Modifier.height(4.dp))
                        }
                        items(
                            episodiosOrdenados,
                            key = { it.url },
                        ) { episodio ->
                            Box(
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            ) {
                                SwipeEpisodioAnime(
                                    assistido =
                                    episodiosSalvos[episodio.url]
                                        ?.assistido == true,
                                    onAlternarAssistido = {
                                        val salvo =
                                            episodiosSalvos[episodio.url]
                                        if (salvo != null) {
                                            escopo.launch {
                                                runCatching {
                                                    AnimeBanco
                                                        .marcarAssistido(
                                                            context,
                                                            salvo.id,
                                                            !salvo.assistido,
                                                        )
                                                    episodiosSalvos =
                                                        AnimeBanco
                                                            .episodiosSalvos(
                                                                context,
                                                                animeIdSalvo
                                                                    ?: -1L,
                                                            )
                                                }
                                            }
                                        }
                                    },
                                    onBaixar = {
                                        val item = downloadsPorEpisodio[
                                            episodio.url,
                                        ]
                                        when {
                                            item == null -> buscarVideos(
                                                episodio,
                                                baixar = true,
                                            )
                                            item.estado ==
                                                EstadoDownloadAnime
                                                    .CONCLUIDO ->
                                                dialogoBaixado =
                                                    episodio to item
                                            else -> navigator.push(
                                                AnimeDownloadsRoute,
                                            )
                                        }
                                    },
                                ) {
                                    ItemEpisodio(
                                        episodio = episodio,
                                        fonteId = fonteId,
                                        simples = listaSimples,
                                        salvo = episodiosSalvos[episodio.url],
                                        download = downloadsPorEpisodio[episodio.url],
                                        selecionado = episodio.url in
                                            episodiosSelecionados,
                                        selecaoAtiva =
                                        episodiosSelecionados.isNotEmpty(),
                                        onDownload = {
                                            val item = downloadsPorEpisodio[
                                                episodio.url,
                                            ]
                                            when {
                                                item == null ->
                                                    buscarVideos(
                                                        episodio,
                                                        baixar = true,
                                                    )
                                                item.estado ==
                                                    EstadoDownloadAnime.CONCLUIDO ->
                                                    dialogoBaixado =
                                                        episodio to item
                                                else -> navigator.push(
                                                    AnimeDownloadsRoute,
                                                )
                                            }
                                        },
                                        onAlternarAssistido = {
                                            val salvo = episodiosSalvos[episodio.url]
                                            if (salvo != null) {
                                                escopo.launch {
                                                    runCatching {
                                                        AnimeBanco.marcarAssistido(
                                                            context,
                                                            salvo.id,
                                                            !salvo.assistido,
                                                        )
                                                        episodiosSalvos =
                                                            AnimeBanco.episodiosSalvos(
                                                                context,
                                                                animeIdSalvo ?: -1L,
                                                            )
                                                    }
                                                }
                                            }
                                        },
                                        onClick = {
                                            if (
                                                episodiosSelecionados
                                                    .isEmpty()
                                            ) {
                                                abrirEpisodio(episodio)
                                            } else {
                                                alternarSelecaoEpisodio(
                                                    episodio,
                                                )
                                            }
                                        },
                                        onLongClick = {
                                            segurarEpisodio(episodio)
                                        },
                                    )
                                }
                            }
                            HorizontalDivider(
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                        }
                    }
                    if (relacionados.isNotEmpty()) {
                        item(key = "relacionados") {
                            Spacer(Modifier.height(16.dp))
                            Text(
                                text = stringResource(MR.strings.ink_relacionados),
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                                modifier = Modifier.padding(
                                    horizontal = 16.dp,
                                ),
                            )
                            relacionados.forEach { (nomeGrupo, itens) ->
                                GrupoRelacionados(
                                    fonteId = fonteId,
                                    nome = nomeGrupo,
                                    itens = itens,
                                ) { relacionado ->
                                    AnimeFontes.lembrarAnime(
                                        fonteId,
                                        relacionado,
                                    )
                                    navigator.push(
                                        AnimeDetailsRoute(
                                            fonteId,
                                            relacionado.url,
                                        ),
                                    )
                                }
                            }
                            Spacer(Modifier.height(8.dp))
                        }
                    }
                    // INKVERSE pacote 100: franquia em
                    // ordem de lancamento (AniList),
                    // atual marcado; tocar num outro
                    // busca ele nas fontes instaladas.
                    item(key = "ordem-assistir") {
                        SecaoOrdemAnime(
                            fonteId = fonteId,
                            animeUrl = animeUrl,
                            titulo = anime?.title.orEmpty(),
                            onBuscar = { tituloBusca ->
                                navigator.popToRoot()
                                resultEventBus
                                    .sendResult<TabEvent>(
                                        TabEvent
                                            .AnimeSearchQuery(
                                                tituloBusca,
                                            ),
                                    )
                            },
                        )
                    }
                    // INKVERSE pacote 101: elenco e
                    // personagens (AniList), com foto,
                    // papel e dublador japones.
                    item(key = "elenco-anime") {
                        SecaoElencoAnime(
                            fonteId = fonteId,
                            animeUrl = animeUrl,
                            titulo = anime?.title.orEmpty(),
                        )
                    }
                    // INKVERSE pacote 287: aberturas e
                    // encerramentos (AnimeThemes).
                    item(key = "temas-anime") {
                        SecaoTemasAnime(
                            fonteId = fonteId,
                            animeUrl = animeUrl,
                            titulo = anime?.title.orEmpty(),
                        )
                    }
                }
            }
        }
    }

    // INKVERSE (auditoria 62): botao flutuante dividido
    // igual ao print de referencia, na identidade
    // roxo/ciano: metade esquerda abre a folha de
    // filtrar/ordenar/visualizar episodios (a fonte nao
    // expoe comentarios, entao nada de botao morto) e
    // metade direita e o Iniciar/Continuar.
    if (proximoEpisodio != null && temporadas.isEmpty()) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(16.dp),
            contentAlignment = Alignment.BottomEnd,
        ) {
            Surface(
                shape = RoundedCornerShape(50),
                color = MaterialTheme.colorScheme.surfaceContainerHigh,
                shadowElevation = 6.dp,
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.padding(4.dp),
                ) {
                    IconButton(
                        onClick = { mostrarFolhaEpisodios = true },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.AutoMirroredRounded
                                .FormatListBulleted,
                            contentDescription =
                            stringResource(MR.strings.ink_filtrar_ordenar_e_visualizar_episodios),
                            tint = MaterialTheme.colorScheme
                                .onSurfaceVariant,
                        )
                    }
                    Surface(
                        shape = RoundedCornerShape(50),
                        color = MaterialTheme.colorScheme.primary,
                        modifier = Modifier.clickable {
                            proximoEpisodio?.let { abrirEpisodio(it) }
                        },
                    ) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            modifier = Modifier.padding(
                                horizontal = 20.dp,
                                vertical = 12.dp,
                            ),
                        ) {
                            Icon(
                                imageVector = MaterialSymbols
                                    .RoundedFilled.PlayArrow,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.onPrimary,
                            )
                            Spacer(Modifier.width(8.dp))
                            Text(
                                text = if (temProgresso) {
                                    stringResource(MR.strings.ink_continuar)
                                } else {
                                    stringResource(MR.strings.ink_iniciar)
                                },
                                color = MaterialTheme.colorScheme.onPrimary,
                                fontWeight = FontWeight.SemiBold,
                            )
                        }
                    }
                }
            }
        }
    }

    // INKVERSE pacote 94: escrever, editar ou apagar
    // a anotacao livre do anime. Salvar vazio apaga.
    if (mostrarAnotacao) {
        AlertDialog(
            onDismissRequest = { mostrarAnotacao = false },
            title = {
                Text(stringResource(MR.strings.ink_minha_anotacao))
            },
            text = {
                Column {
                    OutlinedTextField(
                        value = textoAnotacao,
                        onValueChange = { textoAnotacao = it },
                        placeholder = {
                            Text(
                                stringResource(
                                    MR.strings.ink_anotacao_exemplo,
                                ),
                            )
                        },
                        minLines = 3,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    if (anotacao != null) {
                        Spacer(Modifier.height(8.dp))
                        TextButton(
                            onClick = {
                                val atual = anime
                                mostrarAnotacao = false
                                if (atual != null) {
                                    escopo.launch {
                                        runCatching {
                                            AnimeBanco.salvarAnotacao(
                                                context,
                                                fonteId,
                                                atual,
                                                "",
                                            )
                                        }.onSuccess {
                                            anotacao = null
                                            context.toast(
                                                "Anotação apagada.",
                                            )
                                        }
                                    }
                                }
                            },
                        ) {
                            Icon(
                                imageVector = MaterialSymbols
                                    .Rounded.Delete,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.error,
                                modifier = Modifier.size(18.dp),
                            )
                            Spacer(Modifier.width(6.dp))
                            Text(
                                text = stringResource(
                                    MR.strings.ink_apagar,
                                ),
                                color = MaterialTheme.colorScheme.error,
                            )
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        val atual = anime
                        mostrarAnotacao = false
                        if (atual != null) {
                            escopo.launch {
                                runCatching {
                                    AnimeBanco.salvarAnotacao(
                                        context,
                                        fonteId,
                                        atual,
                                        textoAnotacao,
                                    )
                                }.onSuccess { salva ->
                                    anotacao = salva
                                    context.toast(
                                        if (salva == null) {
                                            "Anotação apagada."
                                        } else {
                                            "Anotação salva."
                                        },
                                    )
                                }
                            }
                        }
                    },
                ) {
                    Text(stringResource(MR.strings.ink_salvar))
                }
            },
            dismissButton = {
                TextButton(
                    onClick = { mostrarAnotacao = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    if (mostrarBaixarProximos) {
        // INKVERSE pacote 195: quantos baixar, com a
        // contagem real de cada opcao (nao assistidos
        // que ainda nao estao baixados nem na fila).
        val baixaveis = episodiosNaoAssistidosBaixaveis()
        AlertDialog(
            onDismissRequest = { mostrarBaixarProximos = false },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_baixar_proximos_episodios,
                    ),
                )
            },
            text = {
                Column {
                    Text(
                        stringResource(
                            MR.strings.ink_baixar_proximos_texto,
                        ),
                    )
                    Spacer(Modifier.height(8.dp))
                    listOf(1, 5, 10, 25).forEach { quantidade ->
                        val contagem = minOf(
                            quantidade,
                            baixaveis.size,
                        )
                        TextButton(
                            onClick = {
                                mostrarBaixarProximos = false
                                baixarProximos(quantidade)
                            },
                            enabled = contagem > 0 &&
                                !baixandoProximos,
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            Text(
                                text = if (quantidade == 1) {
                                    stringResource(
                                        MR.strings
                                            .ink_baixar_proximo_1,
                                        contagem.toString(),
                                    )
                                } else {
                                    stringResource(
                                        MR.strings
                                            .ink_baixar_proximos_quantidade,
                                        quantidade.toString(),
                                        contagem.toString(),
                                    )
                                },
                                modifier = Modifier.fillMaxWidth(),
                            )
                        }
                    }
                    TextButton(
                        onClick = {
                            mostrarBaixarProximos = false
                            baixarProximos(null)
                        },
                        enabled = baixaveis.isNotEmpty() &&
                            !baixandoProximos,
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_baixar_todos_nao_assistidos,
                                baixaveis.size.toString(),
                            ),
                            modifier = Modifier.fillMaxWidth(),
                        )
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = { mostrarBaixarProximos = false },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    if (confirmarApagarDownloadsEpisodios) {
        val totalDownloads = downloadsPorEpisodio.count {
            it.key in episodiosSelecionados
        }
        AlertDialog(
            onDismissRequest = {
                confirmarApagarDownloadsEpisodios = false
            },
            title = {
                Text(
                    stringResource(
                        MR.strings.ink_apagar_downloads_selecionados,
                    ),
                )
            },
            text = {
                Text(
                    stringResource(
                        MR.strings
                            .ink_apagar_downloads_episodios_confirmar,
                        totalDownloads.toString(),
                    ),
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        apagarDownloadsEpisodiosSelecionados()
                    },
                ) {
                    Text(stringResource(MR.strings.ink_apagar))
                }
            },
            dismissButton = {
                TextButton(
                    onClick = {
                        confirmarApagarDownloadsEpisodios = false
                    },
                ) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    dialogoBaixado?.let { (episodio, item) ->
        AlertDialog(
            onDismissRequest = { dialogoBaixado = null },
            title = { Text(stringResource(MR.strings.ink_episodio_baixado)) },
            text = {
                Column {
                    Text(
                        text = episodio.name.ifBlank { "Episódio" } +
                            "\n\nAssistir sem internet ou apagar o " +
                            "download deste aparelho?",
                    )
                    Spacer(Modifier.height(8.dp))
                    TextButton(
                        onClick = {
                            dialogoBaixado = null
                            runCatching {
                                AnimeDownloads.apagar(context, item.id)
                            }
                            context.toast("Download apagado.")
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Delete,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.error,
                            modifier = Modifier.size(18.dp),
                        )
                        Spacer(Modifier.width(6.dp))
                        Text(
                            text = stringResource(MR.strings.ink_apagar_download),
                            color = MaterialTheme.colorScheme.error,
                        )
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        dialogoBaixado = null
                        tocarOffline(episodio, item)
                    },
                ) {
                    Text(stringResource(MR.strings.ink_assistir_offline))
                }
            },
            dismissButton = {
                TextButton(onClick = { dialogoBaixado = null }) {
                    Text(stringResource(MR.strings.ink_cancelar))
                }
            },
        )
    }

    // INKVERSE pacote 355: folha do Relations do
    // menu. Carregando e vazio sao ditos na tela;
    // fonte sem relacionados nao e erro, e a
    // folha oferece tentar de novo.
    if (mostrarRelacionados) {
        ModalBottomSheet(
            onDismissRequest = {
                mostrarRelacionados = false
            },
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .verticalScroll(rememberScrollState())
                    .navigationBarsPadding()
                    .padding(bottom = 16.dp),
            ) {
                Text(
                    text = stringResource(
                        MR.strings.ink_relacionados,
                    ),
                    style = MaterialTheme.typography
                        .titleMedium,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.padding(
                        horizontal = 16.dp,
                    ),
                )
                when {
                    relacionadosCarregando -> {
                        Row(
                            verticalAlignment = Alignment
                                .CenterVertically,
                            modifier = Modifier.padding(
                                horizontal = 16.dp,
                                vertical = 16.dp,
                            ),
                        ) {
                            CircularProgressIndicator(
                                modifier = Modifier
                                    .size(20.dp),
                                strokeWidth = 2.dp,
                            )
                            Spacer(Modifier.width(12.dp))
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_buscando_relacionados,
                                ),
                                style = MaterialTheme
                                    .typography.bodyMedium,
                            )
                        }
                    }
                    relacionados.isEmpty() -> {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_sem_relacionados,
                            ),
                            style = MaterialTheme.typography
                                .bodyMedium,
                            modifier = Modifier.padding(
                                horizontal = 16.dp,
                                vertical = 12.dp,
                            ),
                        )
                        Button(
                            onClick = {
                                carregarRelacionados()
                            },
                            modifier = Modifier.padding(
                                horizontal = 16.dp,
                            ),
                        ) {
                            Text(
                                stringResource(
                                    MR.strings
                                        .ink_tentar_de_novo,
                                ),
                            )
                        }
                    }
                    else -> {
                        relacionados.forEach { (nomeGrupo, itens) ->
                            GrupoRelacionados(
                                fonteId = fonteId,
                                nome = nomeGrupo,
                                itens = itens,
                            ) { relacionado ->
                                mostrarRelacionados = false
                                AnimeFontes.lembrarAnime(
                                    fonteId,
                                    relacionado,
                                )
                                navigator.push(
                                    AnimeDetailsRoute(
                                        fonteId,
                                        relacionado.url,
                                    ),
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    if (mostrarFolhaEpisodios) {
        ModalBottomSheet(
            onDismissRequest = { mostrarFolhaEpisodios = false },
        ) {
            var abaFolha by remember { mutableStateOf(0) }
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf(
                        stringResource(MR.strings.ink_filtrar),
                        stringResource(MR.strings.ink_ordenar),
                        stringResource(MR.strings.ink_visualizar),
                    )
                        .forEachIndexed { indice, rotulo ->
                            FilterChip(
                                selected = abaFolha == indice,
                                onClick = { abaFolha = indice },
                                label = { Text(rotulo) },
                            )
                        }
                }
                Spacer(Modifier.height(12.dp))
                when (abaFolha) {
                    0 -> {
                        // So opcoes com acao real: offline e favorito
                        // de episodio nao existem ainda.
                        LinhaAlternarEpisodios(
                            rotulo = stringResource(MR.strings.ink_nao_visto),
                            marcado = somenteNaoVistos,
                            onAlternar = { somenteNaoVistos = it },
                        )
                        LinhaAlternarEpisodios(
                            rotulo = stringResource(MR.strings.ink_preenchido),
                            marcado = somenteFiller,
                            onAlternar = { somenteFiller = it },
                        )
                        val scanners = episodios
                            .mapNotNull {
                                it.scanlator?.takeIf { s ->
                                    s.isNotBlank()
                                }
                            }
                            .distinct()
                        if (scanners.isNotEmpty()) {
                            Spacer(Modifier.height(8.dp))
                            Text(
                                text = stringResource(MR.strings.ink_scanner),
                                style = MaterialTheme.typography.titleSmall,
                                fontWeight = FontWeight.Bold,
                            )
                            Spacer(Modifier.height(8.dp))
                            Row(
                                modifier = Modifier.horizontalScroll(
                                    rememberScrollState(),
                                ),
                                horizontalArrangement =
                                Arrangement.spacedBy(8.dp),
                            ) {
                                FilterChip(
                                    selected = scannerFiltro == null,
                                    onClick = { scannerFiltro = null },
                                    label = { Text(stringResource(MR.strings.ink_todos)) },
                                )
                                scanners.forEach { scanner ->
                                    FilterChip(
                                        selected = scannerFiltro == scanner,
                                        onClick = { scannerFiltro = scanner },
                                        label = { Text(scanner) },
                                    )
                                }
                            }
                        }
                    }
                    1 -> {
                        LinhaOrdemEpisodios(
                            rotulo = stringResource(MR.strings.ink_do_primeiro_ao_ultimo),
                            selecionado = ordemCrescente,
                            onClick = { ordemCrescente = true },
                        )
                        LinhaOrdemEpisodios(
                            rotulo = stringResource(MR.strings.ink_do_ultimo_ao_primeiro),
                            selecionado = !ordemCrescente,
                            onClick = { ordemCrescente = false },
                        )
                    }
                    else -> {
                        LinhaOrdemEpisodios(
                            rotulo = stringResource(MR.strings.ink_lista_simples),
                            selecionado = listaSimples,
                            onClick = { listaSimples = true },
                        )
                        LinhaOrdemEpisodios(
                            rotulo = stringResource(MR.strings.ink_com_miniatura),
                            selecionado = !listaSimples,
                            onClick = { listaSimples = false },
                        )
                    }
                }
                // INKVERSE pacote 203: a escolha fica salva
                // neste anime; aqui da pra virar o padrao
                // dos outros ou voltar este pro padrao.
                Spacer(Modifier.height(12.dp))
                Row(
                    horizontalArrangement =
                    Arrangement.spacedBy(8.dp),
                ) {
                    TextButton(
                        onClick = {
                            salvarFiltrosPadrao(
                                context,
                                FiltrosEpisodiosAnime(
                                    ordemCrescente = ordemCrescente,
                                    somenteNaoVistos =
                                    somenteNaoVistos,
                                    somenteFiller = somenteFiller,
                                    scanner = scannerFiltro,
                                    listaSimples = listaSimples,
                                ),
                            )
                            context.toast(
                                "Filtro salvo como padrão.",
                            )
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings.ink_usar_como_padrao,
                            ),
                        )
                    }
                    TextButton(
                        onClick = {
                            val padrao = limparFiltrosEpisodios(
                                context,
                                fonteId,
                                animeUrl,
                            )
                            ordemCrescente = padrao.ordemCrescente
                            somenteNaoVistos =
                                padrao.somenteNaoVistos
                            somenteFiller = padrao.somenteFiller
                            scannerFiltro = padrao.scanner
                            listaSimples = padrao.listaSimples
                        },
                    ) {
                        Text(
                            stringResource(
                                MR.strings.ink_voltar_ao_padrao,
                            ),
                        )
                    }
                }
                Spacer(Modifier.height(24.dp))
            }
        }
    }

    // INKVERSE pacote 320: passou de 6s sem
    // servidor responder, a tela diz que a fonte
    // esta demorando, sem ficar muda.
    LaunchedEffect(carregandoVideos, modoFolhaBaixar) {
        if (carregandoVideos && !modoFolhaBaixar) {
            delay(6_000)
            if (servidoresResponderam == 0) {
                fonteDemorandoBusca = true
            }
        }
    }

    // INKVERSE pacote 259: buscando servidores pro
    // toque direto, sem folha no caminho.
    if (carregandoVideos && !modoFolhaBaixar) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(Color(0x99000000)),
            contentAlignment = Alignment.Center,
        ) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                CircularProgressIndicator()
                Spacer(Modifier.height(12.dp))
                Text(
                    text = stringResource(
                        when {
                            servidoresResponderam > 0 ->
                                MR.strings
                                    .ink_servidor_respondeu_entrando
                            fonteDemorandoBusca ->
                                MR.strings
                                    .ink_fonte_demorando_busca
                            else ->
                                MR.strings.ink_buscando_episodio
                        },
                    ),
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
    }

    if (
        episodioEscolhido != null &&
        (modoFolhaBaixar || erroVideos != null)
    ) {
        ModalBottomSheet(
            onDismissRequest = {
                episodioEscolhido = null
                modoFolhaBaixar = false
            },
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .verticalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(
                    text = if (modoFolhaBaixar) {
                        "Baixar " + (episodioEscolhido?.name ?: "episódio")
                    } else {
                        episodioEscolhido?.name ?: stringResource(MR.strings.ink_episodio)
                    },
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(4.dp))
                Text(
                    text = if (modoFolhaBaixar) {
                        stringResource(MR.strings.ink_escolha_servidor_qualidade_pra_baixar)
                    } else {
                        stringResource(MR.strings.ink_escolha_o_servidor_e_a_qualidade)
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(12.dp))
                when {
                    carregandoVideos && videos.isEmpty() -> {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(24.dp),
                            contentAlignment = Alignment.Center,
                        ) {
                            CircularProgressIndicator()
                        }
                    }
                    erroVideos != null && videos.isEmpty() -> {
                        Text(
                            text = erroVideos.orEmpty(),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.error,
                        )
                        // INKVERSE pacote 306: sem
                        // servidor nao e beco sem
                        // saida: tentar de novo, abrir
                        // a pagina na WebView (login
                        // ou trava da fonte se resolve
                        // la) ou procurar o titulo em
                        // outra fonte instalada.
                        Spacer(Modifier.height(8.dp))
                        FlowRow(
                            horizontalArrangement =
                            Arrangement.spacedBy(8.dp),
                        ) {
                            TextButton(
                                onClick = {
                                    episodioEscolhido?.let {
                                        buscarVideos(
                                            it,
                                            modoFolhaBaixar,
                                        )
                                    }
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings.ink_tentar_de_novo,
                                    ),
                                )
                            }
                            val fonteHttp =
                                carregada?.fonte as? AnimeHttpSource
                            val atual = anime
                            if (fonteHttp != null && atual != null) {
                                TextButton(
                                    onClick = {
                                        val urlWeb = urlWebDoAnime(
                                            fonteHttp,
                                            atual,
                                        )
                                        if (urlWeb == null) {
                                            context.toast(
                                                "Esta fonte não deu o " +
                                                    "endereço da página " +
                                                    "deste anime.",
                                            )
                                        } else {
                                            episodioEscolhido = null
                                            modoFolhaBaixar = false
                                            navigator.push(
                                                WebViewRoute(
                                                    url = urlWeb,
                                                    initialTitle =
                                                    atual.title,
                                                    animeSourceId = fonteId,
                                                ),
                                            )
                                        }
                                    },
                                ) {
                                    Text(
                                        stringResource(
                                            MR.strings
                                                .action_open_in_web_view,
                                        ),
                                    )
                                }
                            }
                            TextButton(
                                onClick = {
                                    val tituloBusca =
                                        anime?.title.orEmpty()
                                    episodioEscolhido = null
                                    modoFolhaBaixar = false
                                    navigator.popToRoot()
                                    resultEventBus
                                        .sendResult<TabEvent>(
                                            TabEvent
                                                .AnimeSearchQuery(
                                                    tituloBusca,
                                                ),
                                        )
                                },
                            ) {
                                Text(
                                    stringResource(
                                        MR.strings
                                            .ink_procurar_outra_fonte,
                                    ),
                                )
                            }
                        }
                    }
                    else -> {
                        // INKVERSE pacote 291: ja da pra
                        // escolher; o resto continua
                        // chegando em segundo plano.
                        if (carregandoVideos) {
                            Row(
                                verticalAlignment =
                                Alignment.CenterVertically,
                            ) {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(16.dp),
                                    strokeWidth = 2.dp,
                                )
                                Spacer(Modifier.width(8.dp))
                                Text(
                                    text = stringResource(
                                        MR.strings
                                            .ink_buscando_mais_servidores,
                                    ),
                                    style = MaterialTheme
                                        .typography.bodySmall,
                                    color = MaterialTheme
                                        .colorScheme
                                        .onSurfaceVariant,
                                )
                            }
                            Spacer(Modifier.height(8.dp))
                        }
                        erroVideos?.let {
                            Text(
                                text = it,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.error,
                            )
                            Spacer(Modifier.height(8.dp))
                        }
                        videos
                            .sortedByDescending { it.video.preferred }
                            .groupBy { it.servidor }
                            .forEach { (servidor, doServidor) ->
                                Text(
                                    text = servidor,
                                    style = MaterialTheme.typography.titleSmall,
                                    fontWeight = FontWeight.Bold,
                                    modifier = Modifier.padding(vertical = 6.dp),
                                )
                                doServidor.forEach { escolhivel ->
                                    Row(
                                        verticalAlignment = Alignment.CenterVertically,
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clickable {
                                                if (modoFolhaBaixar) {
                                                    val episodio =
                                                        episodioEscolhido
                                                    if (episodio != null) {
                                                        val erro =
                                                            enfileirarEpisodio(
                                                                episodio,
                                                                escolhivel,
                                                                externoSeLigado = true,
                                                            )
                                                        episodioEscolhido =
                                                            null
                                                        modoFolhaBaixar =
                                                            false
                                                        context.toast(
                                                            erro
                                                                ?: "Episódio " +
                                                                "entrou na " +
                                                                "fila de " +
                                                                "download.",
                                                        )
                                                    }
                                                } else {
                                                    tocar(escolhivel)
                                                }
                                            }
                                            .padding(vertical = 10.dp),
                                    ) {
                                        Icon(
                                            imageVector = if (
                                                modoFolhaBaixar
                                            ) {
                                                MaterialSymbols.Rounded
                                                    .Download
                                            } else {
                                                MaterialSymbols.RoundedFilled
                                                    .PlayArrow
                                            },
                                            contentDescription = null,
                                            tint = MaterialTheme.colorScheme.primary,
                                        )
                                        Spacer(Modifier.width(12.dp))
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(
                                                text = escolhivel.video.videoTitle
                                                    .ifBlank { stringResource(MR.strings.ink_video) },
                                                style = MaterialTheme.typography.bodyMedium,
                                            )
                                            val extras = listOfNotNull(
                                                escolhivel.video.resolution
                                                    ?.let { it.toString() + "p" },
                                                if (escolhivel.video.subtitleTracks.isNotEmpty()) {
                                                    stringResource(MR.strings.ink_com_legenda)
                                                } else {
                                                    null
                                                },
                                                if (escolhivel.video.preferred) {
                                                    stringResource(MR.strings.ink_recomendado)
                                                } else {
                                                    null
                                                },
                                            )
                                            if (extras.isNotEmpty()) {
                                                Text(
                                                    text = extras.joinToString(" • "),
                                                    style = MaterialTheme.typography.bodySmall,
                                                    color = MaterialTheme.colorScheme
                                                        .onSurfaceVariant,
                                                )
                                            }
                                        }
                                    }
                                    HorizontalDivider()
                                }
                            }
                    }
                }
                Spacer(Modifier.height(24.dp))
            }
        }
    }
}

// INKVERSE (auditoria 56): endereco da pagina do anime
// na fonte, do mesmo jeito que o manga pede o dele
// (getMangaUrl). Devolve null quando a fonte nao da uma
// URL http/https com host, pra tela avisar em portugues
// em vez de abrir busca no navegador.
private fun urlWebDoAnime(
    fonte: AnimeHttpSource,
    anime: SAnime,
): String? {
    val url = runCatching { fonte.getAnimeUrl(anime) }
        .getOrNull()
        ?.trim()
        .orEmpty()
    val uri = runCatching { Uri.parse(url) }.getOrNull()
        ?: return null
    val esquemaOk = uri.scheme == "http" || uri.scheme == "https"
    return if (esquemaOk && !uri.host.isNullOrBlank()) url else null
}

// INKVERSE (auditoria 39): grupo de relacionados com
// nome da fonte (quando ela manda) e fileira rolavel de
// capas, no mesmo padrao da busca global.
@Composable
private fun GrupoRelacionados(
    fonteId: Long,
    nome: String,
    itens: List<SAnime>,
    onAbrir: (SAnime) -> Unit,
) {
    val urlsBiblioteca = urlsNaBibliotecaAnime(
        fonteId = fonteId,
        animes = itens,
    )
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp),
    ) {
        if (nome.isNotBlank()) {
            Spacer(Modifier.height(10.dp))
            Text(
                text = TraducaoAutomatica.textoTraduzido(nome),
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.primary,
            )
        }
        Spacer(Modifier.height(8.dp))
        Row(
            modifier = Modifier.horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            itens.forEach { relacionado ->
                CapaRelacionado(
                    anime = relacionado,
                    fonteId = fonteId,
                    naBiblioteca = relacionado.url in urlsBiblioteca,
                ) { onAbrir(relacionado) }
            }
        }
    }
}

@Composable
private fun CapaRelacionado(
    anime: SAnime,
    fonteId: Long,
    naBiblioteca: Boolean,
    onClick: () -> Unit,
) {
    val degradeTitulo = Brush.verticalGradient(
        colors = listOf(
            Color.Transparent,
            Color.Black.copy(alpha = 0.85f),
        ),
    )
    Box(
        modifier = Modifier
            .width(104.dp)
            .aspectRatio(0.68f)
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        val capa = runCatching { anime.thumbnail_url }.getOrNull()
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                // INKVERSE pacote 353: capa com a fonte
                // junto, nao a URL crua (340).
                model = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capa,
                    naBiblioteca = naBiblioteca,
                ),
                contentDescription = anime.title,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .alpha(if (naBiblioteca) 0.34f else 1f),
            )
        } else {
            Text(
                text = anime.title.take(1).uppercase(),
                style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(72.dp)
                .align(Alignment.BottomCenter)
                .background(degradeTitulo),
        )
        Text(
            text = TraducaoAutomatica.textoTraduzido(anime.title),
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.Bold,
            color = Color.White,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .align(Alignment.BottomStart)
                .padding(horizontal = 8.dp, vertical = 8.dp),
        )
        if (naBiblioteca) {
            SeloNaBibliotecaAnime(
                modifier = Modifier.align(Alignment.TopStart),
            )
        }
    }
}

// INKVERSE (auditoria 55): cabecalho igual ao do manga
// (MangaInfoBox): fundo com a capa borrada e degrade, capa
// de 100dp no formato livro clicavel pra ampliar, titulo,
// autor, artista e status - fonte com os mesmos icones e
// tamanhos. A descricao e os generos sairam daqui pra
// depois da fileira de acoes, igual ao manga.
@Composable
private fun CabecalhoAnime(
    anime: SAnime?,
    // INKVERSE pacote 353: fonte do anime
    // pra capa baixar com o acesso dela.
    fonteId: Long,
    naBiblioteca: Boolean = false,
    nomeFonte: String,
    idiomaFonte: String = "",
    capaPersonalizada: String? = null,
    onCapaClick: () -> Unit,
) {
    if (anime == null) return
    // INKVERSE pacote 167: capa maior e respiro maior em
    // tablet/celular deitado, capa e informacoes lado a lado.
    val telaLarga = isExpandedWidthWindow()
    Box(modifier = Modifier.fillMaxWidth()) {
        // A personalizada manda; a da fonte fica guardada
        // no SAnime e no banco, sem ser sobrescrita.
        val capa = capaPersonalizada ?: anime.thumbnail_url
        if (!capa.isNullOrBlank()) {
            val coresDegrade = listOf(
                Color.Transparent,
                MaterialTheme.colorScheme.background,
            )
            AsyncImage(
                // INKVERSE pacote 353: capa com a fonte
                // junto, nao a URL crua (340).
                model = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capa,
                    naBiblioteca = naBiblioteca && capaPersonalizada == null,
                ),
                contentDescription = null,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .matchParentSize()
                    .drawWithContent {
                        drawContent()
                        drawRect(
                            brush = Brush.verticalGradient(
                                colors = coresDegrade,
                            ),
                        )
                    }
                    .blur(4.dp)
                    .alpha(0.2f),
            )
        }
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(
                    start = if (telaLarga) 24.dp else 16.dp,
                    top = 16.dp,
                    end = if (telaLarga) 24.dp else 16.dp,
                ),
            horizontalArrangement = Arrangement.spacedBy(16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            MangaCover.Book(
                modifier = Modifier
                    .sizeIn(
                        maxWidth = if (telaLarga) 160.dp else 100.dp,
                    )
                    .align(Alignment.Top),
                // INKVERSE pacote 353: capa com a
                // fonte junto, nao a URL crua.
                data = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capa.orEmpty(),
                    naBiblioteca = naBiblioteca &&
                        capaPersonalizada == null,
                ),
                contentDescription = stringResource(MR.strings.ink_capa_do_anime),
                onClick = onCapaClick,
            )
            Column(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(2.dp),
            ) {
                Text(
                    text = anime.title.ifBlank { stringResource(MR.strings.ink_anime) },
                    style = MaterialTheme.typography.titleLarge,
                )
                Spacer(Modifier.height(2.dp))
                Row(
                    modifier = Modifier.secondaryItemAlpha(),
                    horizontalArrangement = Arrangement.spacedBy(4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Person,
                        contentDescription = null,
                        modifier = Modifier.size(16.dp),
                    )
                    Text(
                        text = anime.author?.takeIf { it.isNotBlank() }
                            ?: stringResource(MR.strings.ink_autor_desconhecido),
                        style = MaterialTheme.typography.titleSmall,
                    )
                }
                anime.artist?.takeIf {
                    it.isNotBlank() && it != anime.author
                }?.let { artista ->
                    Row(
                        modifier = Modifier.secondaryItemAlpha(),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.RoundedFilled.Brush,
                            contentDescription = null,
                            modifier = Modifier.size(16.dp),
                        )
                        Text(
                            text = artista,
                            style = MaterialTheme.typography.titleSmall,
                        )
                    }
                }
                Spacer(Modifier.height(2.dp))
                Row(
                    modifier = Modifier.secondaryItemAlpha(),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = iconeStatusAnime(anime.status),
                        contentDescription = null,
                        modifier = Modifier
                            .padding(end = 4.dp)
                            .size(16.dp),
                    )
                    Text(
                        text = rotuloStatus(anime.status),
                        style = MaterialTheme.typography.bodyMedium,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    val fonteRotulo = nomeFonte +
                        idiomaFonte.takeIf { it.isNotBlank() }
                            ?.let { " (" + it.uppercase() + ")" }
                            .orEmpty()
                    if (fonteRotulo.isNotBlank()) {
                        Text(
                            text = " \u2022 ",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text(
                            text = fonteRotulo,
                            style = MaterialTheme.typography.bodyMedium,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
                // INKVERSE pacote 229 (Etapa 5): a ficha
                // mostra o tipo do Play declarado pela
                // fonte; biblioteca, historico, downloads
                // e player sao os do anime, reusados.
                Spacer(Modifier.height(4.dp))
                SeloTipoPlay()
            }
        }
    }
}

private fun iconeStatusAnime(
    status: Int,
): androidx.compose.ui.graphics.vector.ImageVector = when (status) {
    SAnime.ONGOING -> MaterialSymbols.Rounded.Schedule
    SAnime.COMPLETED -> MaterialSymbols.Rounded.DoneAll
    SAnime.LICENSED -> MaterialSymbols.Rounded.AttachMoney
    SAnime.PUBLISHING_FINISHED -> MaterialSymbols.Rounded.Check
    SAnime.CANCELLED -> MaterialSymbols.Rounded.Close
    SAnime.ON_HIATUS -> MaterialSymbols.RoundedFilled.Pause
    SAnime.UPCOMING -> MaterialSymbols.Rounded.HourglassEmpty
    else -> MaterialSymbols.Rounded.Block
}

// INKVERSE (auditoria 55): sinopse expansivel e generos
// igual ao manga (ExpandableMangaDescription): 3 linhas
// recolhida com setinha sobre degrade, generos em pilulas
// rolaveis recolhida e quebrando linha expandida.
// Pacote 201: tocar num genero busca o genero na fonte,
// igual ao manga (antes so copiava o genero).
@Composable
private fun DescricaoAnime(anime: SAnime, fonteId: Long) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
    var expandida by remember(anime.url) { mutableStateOf(false) }
    var mostrarOriginal by remember(anime.url) { mutableStateOf(false) }
    val original = anime.description?.takeIf { it.isNotBlank() }
    // INKVERSE pacote 102: sinopse traduzida pelo
    // mesmo tradutor dos titulos (pacote 24). Mostra
    // o original e troca quando a traducao chegar;
    // o botao abaixo volta pro original.
    val traduzida = if (original != null) {
        TraducaoAutomatica.textoLongoTraduzido(original)
    } else {
        null
    }
    val descricao = if (traduzida != null && !mostrarOriginal) {
        traduzida
    } else {
        original ?: stringResource(MR.strings.ink_sem_descricao)
    }
    val generos = runCatching { anime.getGenres() }.getOrNull().orEmpty()
    Column(modifier = Modifier.fillMaxWidth()) {
        Text(
            text = descricao,
            style = MaterialTheme.typography.bodyMedium,
            maxLines = if (expandida) Int.MAX_VALUE else 3,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier
                .padding(top = 8.dp)
                .padding(horizontal = 16.dp)
                .secondaryItemAlpha()
                .clickable { expandida = !expandida },
        )
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(24.dp)
                .background(
                    Brush.verticalGradient(
                        colors = listOf(
                            Color.Transparent,
                            MaterialTheme.colorScheme.background,
                        ),
                    ),
                )
                .clickable { expandida = !expandida },
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                imageVector = if (expandida) {
                    MaterialSymbols.Rounded.KeyboardArrowUp
                } else {
                    MaterialSymbols.Rounded.KeyboardArrowDown
                },
                contentDescription = if (expandida) {
                    stringResource(MR.strings.ink_recolher_sinopse)
                } else {
                    stringResource(MR.strings.ink_expandir_sinopse)
                },
                tint = MaterialTheme.colorScheme.onBackground,
            )
        }
        if (traduzida != null) {
            TextButton(
                onClick = { mostrarOriginal = !mostrarOriginal },
                modifier = Modifier.padding(horizontal = 8.dp),
            ) {
                Text(
                    text = stringResource(
                        if (mostrarOriginal) {
                            MR.strings.ink_ver_sinopse_traduzida
                        } else {
                            MR.strings.ink_ver_sinopse_original
                        },
                    ),
                )
            }
        }
        if (generos.isNotEmpty()) {
            Box(
                modifier = Modifier
                    .padding(top = 8.dp)
                    .padding(vertical = 12.dp)
                    .fillMaxWidth(),
            ) {
                if (expandida) {
                    FlowRow(
                        modifier = Modifier.padding(horizontal = 16.dp),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        generos.forEach { genero ->
                            PilulaGeneroAnime(genero) {
                                navigator.push(
                                    AnimeSourceRoute(
                                        fonteId,
                                        buscaInicial = genero,
                                        generoInicial = true,
                                    ),
                                )
                            }
                        }
                    }
                } else {
                    LazyRow(
                        contentPadding = androidx.compose.foundation
                            .layout.PaddingValues(horizontal = 16.dp),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        items(items = generos) { genero ->
                            PilulaGeneroAnime(genero) {
                                navigator.push(
                                    AnimeSourceRoute(
                                        fonteId,
                                        buscaInicial = genero,
                                        generoInicial = true,
                                    ),
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun PilulaGeneroAnime(genero: String, onClick: () -> Unit) {
    CompositionLocalProvider(
        LocalMinimumInteractiveComponentSize provides 0.dp,
    ) {
        SuggestionChip(
            modifier = Modifier.padding(vertical = 4.dp),
            onClick = onClick,
            label = {
                Text(
                    text = TraducaoAutomatica.textoTraduzido(genero),
                    style = MaterialTheme.typography.bodySmall,
                )
            },
        )
    }
}

// INKVERSE pacote 99: abre o trailer no app do
// YouTube ou no navegador; sem app pra abrir,
// aviso em portugues em vez de fechar.
private fun abrirTrailer(
    context: Context,
    url: String,
    erro: String,
) {
    runCatching {
        context.startActivity(
            Intent(Intent.ACTION_VIEW, Uri.parse(url)),
        )
    }.onFailure { context.toast(erro) }
}

// INKVERSE (auditoria 55): botao da fileira igual ao do
// manga (MangaActionButton): largura igual pra todos,
// icone de 20dp, rotulo de 12sp centralizado e cor apagada
// quando inativo.
@Composable
private fun androidx.compose.foundation.layout.RowScope.AcaoDetalhesAnime(
    rotulo: String,
    icone: androidx.compose.ui.graphics.vector.ImageVector,
    ativo: Boolean,
    onClick: () -> Unit,
    onLongClick: (() -> Unit)? = null,
) {
    val cor = if (ativo) {
        MaterialTheme.colorScheme.primary
    } else {
        MaterialTheme.colorScheme.onSurfaceVariant
    }
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .weight(1f)
            .semantics(mergeDescendants = true) {
                role = Role.Button
                selected = ativo
            }
            .combinedClickable(
                onClick = onClick,
                onLongClick = onLongClick,
            )
            .padding(vertical = 8.dp),
    ) {
        Icon(
            imageVector = icone,
            contentDescription = null,
            tint = cor,
            modifier = Modifier.size(20.dp),
        )
        Spacer(Modifier.height(4.dp))
        Text(
            text = rotulo,
            color = cor,
            fontSize = 12.sp,
            textAlign = TextAlign.Center,
        )
    }
}

// INKVERSE (auditoria 55): capa ampliada igual a do manga
// (MangaCoverDialog): tela cheia, tocar fecha, pilulas
// embaixo com fechar de um lado e compartilhar/salvar do
// outro. Editar capa nao existe no anime, fica de fora.
@Composable
private fun DialogoCapaAnime(
    anime: SAnime,
    fonteId: Long,
    capaPersonalizada: String? = null,
    onFechar: () -> Unit,
) {
    val capaExibida = capaPersonalizada ?: anime.thumbnail_url
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var ocupado by remember { mutableStateOf(false) }
    Dialog(
        onDismissRequest = onFechar,
        properties = DialogProperties(
            usePlatformDefaultWidth = false,
            decorFitsSystemWindows = false,
        ),
    ) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(Color.Black.copy(alpha = 0.92f)),
        ) {
            // INKVERSE pacote 203: zoom de pinca na
            // capa, igual a capa do manga.
            CapaComZoomAnime(
                // INKVERSE pacote 353: capa ampliada
                // com a fonte junto, nao a URL crua.
                modelo = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capaExibida.orEmpty(),
                    naBiblioteca =
                    capaPersonalizada == null,
                ),
                descricao = anime.title,
                onFechar = onFechar,
            )
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .align(Alignment.BottomCenter)
                    .padding(4.dp)
                    .navigationBarsPadding(),
            ) {
                PilulaAcoesCapa {
                    IconButton(onClick = onFechar) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Close,
                            contentDescription = stringResource(MR.strings.ink_fechar),
                        )
                    }
                }
                Spacer(Modifier.weight(1f))
                PilulaAcoesCapa {
                    IconButton(
                        enabled = !ocupado,
                        onClick = {
                            ocupado = true
                            escopo.launch {
                                val ok = compartilharCapaAnime(
                                    context,
                                    anime,
                                    fonteId,
                                    capaExibida,
                                )
                                ocupado = false
                                if (!ok) {
                                    context.toast(
                                        "Não consegui compartilhar a capa.",
                                    )
                                }
                            }
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Share,
                            contentDescription = stringResource(MR.strings.ink_compartilhar_capa),
                        )
                    }
                    IconButton(
                        enabled = !ocupado,
                        onClick = {
                            ocupado = true
                            escopo.launch {
                                val ok = salvarCapaAnime(
                                    context,
                                    anime,
                                    fonteId,
                                    capaExibida,
                                )
                                ocupado = false
                                context.toast(
                                    if (ok) {
                                        "Capa salva na galeria."
                                    } else {
                                        "Não consegui salvar a capa."
                                    },
                                )
                            }
                        },
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.Rounded.Save,
                            contentDescription = stringResource(MR.strings.ink_salvar_capa),
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun PilulaAcoesCapa(
    conteudo: @Composable () -> Unit,
) {
    Row(
        modifier = Modifier
            .clip(MaterialTheme.shapes.extraLarge)
            .background(
                MaterialTheme.colorScheme.background.copy(alpha = 0.95f),
            ),
    ) {
        conteudo()
    }
}

private suspend fun bitmapDaCapa(
    context: Context,
    fonteId: Long,
    capa: String?,
): Bitmap? {
    if (capa.isNullOrBlank()) return null
    return withContext(Dispatchers.IO) {
        runCatching {
            val pedido = ImageRequest.Builder(context)
                // INKVERSE pacote 353: baixar a capa
                // com o acesso da fonte, nao a URL crua.
                .data(
                    CapaFonteAnime(
                        fonteId = fonteId,
                        url = capa,
                    ),
                )
                .size(Size.ORIGINAL)
                .build()
            context.imageLoader.execute(pedido).image
                ?.asDrawable(context.resources)
                ?.getBitmapOrNull()
        }.getOrNull()
    }
}

private fun nomeArquivoCapa(anime: SAnime): String {
    val limpo = anime.title
        .replace(Regex("[^A-Za-z0-9._-]"), "_")
        .trim('_', '.')
        .take(80)
    return limpo.ifBlank { "capa-anime" } + ".png"
}

private suspend fun salvarCapaAnime(
    context: Context,
    anime: SAnime,
    fonteId: Long,
    capa: String?,
): Boolean {
    val bitmap = bitmapDaCapa(context, fonteId, capa)
        ?: return false
    return withContext(Dispatchers.IO) {
        runCatching {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val valores = ContentValues().apply {
                    put(
                        MediaStore.MediaColumns.DISPLAY_NAME,
                        nomeArquivoCapa(anime),
                    )
                    put(MediaStore.MediaColumns.MIME_TYPE, "image/png")
                    put(
                        MediaStore.MediaColumns.RELATIVE_PATH,
                        Environment.DIRECTORY_PICTURES + "/INKVERSE",
                    )
                }
                val destino = context.contentResolver.insert(
                    MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
                    valores,
                ) ?: return@runCatching false
                context.contentResolver.openOutputStream(destino)
                    ?.use { saida ->
                        bitmap.compress(
                            Bitmap.CompressFormat.PNG,
                            100,
                            saida,
                        )
                    } ?: return@runCatching false
                true
            } else {
                val pasta = File(
                    context.getExternalFilesDir(
                        Environment.DIRECTORY_PICTURES,
                    ),
                    "INKVERSE",
                )
                pasta.mkdirs()
                File(pasta, nomeArquivoCapa(anime))
                    .outputStream()
                    .use { saida ->
                        bitmap.compress(
                            Bitmap.CompressFormat.PNG,
                            100,
                            saida,
                        )
                    }
                true
            }
        }.getOrDefault(false)
    }
}

private suspend fun compartilharCapaAnime(
    context: Context,
    anime: SAnime,
    fonteId: Long,
    capa: String?,
): Boolean {
    val bitmap = bitmapDaCapa(context, fonteId, capa)
        ?: return false
    val arquivo = withContext(Dispatchers.IO) {
        runCatching {
            val pasta = File(context.cacheDir, "capas-anime")
            pasta.mkdirs()
            val destino = File(pasta, nomeArquivoCapa(anime))
            destino.outputStream().use { saida ->
                bitmap.compress(Bitmap.CompressFormat.PNG, 100, saida)
            }
            destino
        }.getOrNull()
    } ?: return false
    return runCatching {
        val uri = FileProvider.getUriForFile(
            context,
            context.packageName + ".provider",
            arquivo,
        )
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = "image/png"
            putExtra(Intent.EXTRA_STREAM, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        context.startActivity(
            Intent.createChooser(intent, "Compartilhar capa"),
        )
        true
    }.getOrDefault(false)
}

@Composable
private fun LinhaAlternarEpisodios(
    rotulo: String,
    marcado: Boolean,
    onAlternar: (Boolean) -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onAlternar(!marcado) }
            .padding(vertical = 4.dp),
    ) {
        Checkbox(checked = marcado, onCheckedChange = null)
        Spacer(Modifier.width(8.dp))
        Text(rotulo, style = MaterialTheme.typography.bodyMedium)
    }
}

@Composable
private fun LinhaOrdemEpisodios(
    rotulo: String,
    selecionado: Boolean,
    onClick: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
            .padding(vertical = 4.dp),
    ) {
        RadioButton(selected = selecionado, onClick = null)
        Spacer(Modifier.width(8.dp))
        Text(rotulo, style = MaterialTheme.typography.bodyMedium)
    }
}

@Composable
private fun CapaMiniatura(
    capa: String?,
    titulo: String,
    fonteId: Long,
) {
    Box(
        modifier = Modifier
            .size(width = 48.dp, height = 68.dp)
            .clip(RoundedCornerShape(8.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant),
        contentAlignment = Alignment.Center,
    ) {
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                // INKVERSE pacote 353: capa com a fonte
                // junto, nao a URL crua (340).
                model = CapaFonteAnime(
                    fonteId = fonteId,
                    url = capa,
                    naBiblioteca = false,
                ),
                contentDescription = titulo,
                contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Text(
                text = titulo.take(1).uppercase(),
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

@Composable
private fun ItemEpisodio(
    episodio: SEpisode,
    fonteId: Long,
    simples: Boolean = false,
    salvo: EpisodioSalvo?,
    download: DownloadAnimeItem? = null,
    selecionado: Boolean = false,
    selecaoAtiva: Boolean = false,
    onDownload: () -> Unit = {},
    onAlternarAssistido: () -> Unit,
    onClick: () -> Unit,
    onLongClick: (() -> Unit)? = null,
) {
    val assistido = salvo?.assistido == true
    if (simples) {
        // Lista simples do print: nome + data, sem cartao nem
        // miniatura; baixar e check de assistido a direita.
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    if (selecionado) {
                        MaterialTheme.colorScheme.primaryContainer
                    } else {
                        Color.Transparent
                    },
                )
                .combinedClickable(
                    onClick = onClick,
                    onLongClick = onLongClick,
                )
                .padding(vertical = 10.dp),
        ) {
            Column(
                modifier = Modifier
                    .weight(1f)
                    .alpha(if (assistido) 0.55f else 1f),
            ) {
                Text(
                    text = episodio.name.ifBlank {
                        if (episodio.episode_number > 0) {
                            "Episódio " + formatarNumero(episodio.episode_number)
                        } else {
                            stringResource(MR.strings.ink_episodio)
                        }
                    },
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                val detalhes = listOfNotNull(
                    episodio.date_upload.takeIf { it > 0 }
                        ?.let { formatarData(it) },
                    episodio.scanlator?.takeIf { it.isNotBlank() },
                    if (episodio.fillermark) stringResource(MR.strings.ink_filler) else null,
                    rotuloDownload(download),
                    if (assistido) {
                        stringResource(MR.strings.ink_assistido)
                    } else if (salvo != null && salvo.posicaoMs > 0) {
                        stringResource(MR.strings.ink_continuar_de_onde_parou)
                    } else {
                        null
                    },
                )
                if (detalhes.isNotEmpty()) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = detalhes.joinToString(" \u2022 "),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
            if (selecaoAtiva) {
                Icon(
                    imageVector = if (selecionado) {
                        MaterialSymbols.RoundedFilled.CheckCircle
                    } else {
                        MaterialSymbols.Rounded.Check
                    },
                    contentDescription = stringResource(
                        MR.strings.ink_selecionado,
                    ),
                    tint = if (selecionado) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            } else {
                BotaoDownloadEpisodio(
                    download = download,
                    onClick = onDownload,
                )
                IconButton(onClick = onAlternarAssistido) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Check,
                        contentDescription = if (assistido) {
                            stringResource(MR.strings.ink_marcar_como_nao_assistido)
                        } else {
                            stringResource(MR.strings.ink_marcar_como_assistido)
                        },
                        tint = if (assistido) {
                            MaterialTheme.colorScheme.primary
                        } else {
                            MaterialTheme.colorScheme.onSurfaceVariant
                        },
                    )
                }
            }
        }
        return
    }
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = if (selecionado) {
            MaterialTheme.colorScheme.primaryContainer
        } else {
            MaterialTheme.colorScheme.surfaceContainerLow
        },
        border = BorderStroke(
            width = if (selecionado) 2.dp else 1.dp,
            color = if (selecionado) {
                MaterialTheme.colorScheme.primary
            } else {
                MaterialTheme.colorScheme.outlineVariant
                    .copy(alpha = 0.5f)
            },
        ),
        modifier = Modifier
            .fillMaxWidth()
            .combinedClickable(
                onClick = onClick,
                onLongClick = onLongClick,
            ),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(12.dp),
        ) {
            val miniatura = episodio.preview_url
            Box(
                modifier = Modifier
                    .size(width = 104.dp, height = 60.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentAlignment = Alignment.Center,
            ) {
                if (!miniatura.isNullOrBlank()) {
                    AsyncImage(
                        // INKVERSE pacote 353: capa com a fonte
                        // junto, nao a URL crua (340).
                        model = CapaFonteAnime(
                            fonteId = fonteId,
                            url = miniatura,
                            naBiblioteca = false,
                        ),
                        contentDescription = episodio.name,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(
                modifier = Modifier
                    .weight(1f)
                    .alpha(if (assistido) 0.55f else 1f),
            ) {
                Text(
                    text = episodio.name.ifBlank {
                        if (episodio.episode_number > 0) {
                            "Episódio " + formatarNumero(episodio.episode_number)
                        } else {
                            stringResource(MR.strings.ink_episodio)
                        }
                    },
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                val detalhes = listOfNotNull(
                    episodio.date_upload.takeIf { it > 0 }?.let { formatarData(it) },
                    episodio.scanlator?.takeIf { it.isNotBlank() },
                    if (episodio.fillermark) stringResource(MR.strings.ink_filler) else null,
                )
                if (detalhes.isNotEmpty()) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = detalhes.joinToString(" • "),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                rotuloDownload(download)?.let { rotulo ->
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = rotulo,
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.SemiBold,
                        color = if (
                            download?.estado == EstadoDownloadAnime.ERRO
                        ) {
                            MaterialTheme.colorScheme.error
                        } else {
                            MaterialTheme.colorScheme.primary
                        },
                    )
                }
                if (assistido) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(MR.strings.ink_assistido),
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.primary,
                    )
                } else if (salvo != null && salvo.posicaoMs > 0) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(MR.strings.ink_continuar_de_onde_parou),
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.primary,
                    )
                }
                val resumo = episodio.summary?.takeIf { it.isNotBlank() }
                if (resumo != null) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = resumo,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
            if (selecaoAtiva) {
                Icon(
                    imageVector = if (selecionado) {
                        MaterialSymbols.RoundedFilled.CheckCircle
                    } else {
                        MaterialSymbols.Rounded.Check
                    },
                    contentDescription = stringResource(
                        MR.strings.ink_selecionado,
                    ),
                    tint = if (selecionado) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            } else {
                BotaoDownloadEpisodio(
                    download = download,
                    onClick = onDownload,
                )
                IconButton(onClick = onAlternarAssistido) {
                    Icon(
                        imageVector = MaterialSymbols.Rounded.Check,
                        contentDescription = if (assistido) {
                            stringResource(MR.strings.ink_marcar_como_nao_assistido)
                        } else {
                            stringResource(MR.strings.ink_marcar_como_assistido)
                        },
                        tint = if (assistido) {
                            MaterialTheme.colorScheme.primary
                        } else {
                            MaterialTheme.colorScheme.onSurfaceVariant
                        },
                    )
                }
                Spacer(Modifier.width(2.dp))
                Box(
                    modifier = Modifier
                        .size(40.dp)
                        .clip(CircleShape)
                        .background(MaterialTheme.colorScheme.primaryContainer),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                        contentDescription = stringResource(MR.strings.ink_assistir),
                        tint = MaterialTheme.colorScheme.onPrimaryContainer,
                    )
                }
            }
        }
    }
}

private fun rotuloDownload(download: DownloadAnimeItem?): String? =
    when (download?.estado) {
        null -> null
        EstadoDownloadAnime.NA_FILA -> "Na fila pra baixar"
        EstadoDownloadAnime.BAIXANDO ->
            "Baixando " +
                (download.progresso.coerceIn(0f, 1f) * 100).toInt() + "%"
        EstadoDownloadAnime.PAUSADO -> "Download pausado"
        EstadoDownloadAnime.AGUARDANDO_WIFI -> "Aguardando Wi-Fi"
        EstadoDownloadAnime.AGUARDANDO_HORARIO -> "Aguardando o horário"
        EstadoDownloadAnime.AGUARDANDO_ESPACO -> "Aguardando espaço"
        EstadoDownloadAnime.AGUARDANDO_CARREGADOR ->
            "Aguardando o carregador"
        EstadoDownloadAnime.CONCLUIDO -> "Baixado"
        EstadoDownloadAnime.ERRO -> "Erro no download"
    }

@Composable
private fun BotaoDownloadEpisodio(
    download: DownloadAnimeItem?,
    onClick: () -> Unit,
) {
    IconButton(onClick = onClick) {
        when (download?.estado) {
            // INKVERSE (auditoria 62): baixar em circulo com
            // seta, igual ao print de referencia.
            null -> Icon(
                imageVector = CustomMaterialSymbols.Rounded
                    .DownloadCircle,
                contentDescription = stringResource(MR.strings.ink_baixar_episodio),
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.size(28.dp),
            )
            EstadoDownloadAnime.NA_FILA -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = stringResource(MR.strings.ink_na_fila_pra_baixar_toque),
                tint = MaterialTheme.colorScheme.primary,
            )
            EstadoDownloadAnime.BAIXANDO -> Box(
                contentAlignment = Alignment.Center,
                modifier = Modifier.size(40.dp),
            ) {
                val progresso = download.progresso.coerceIn(0f, 1f)
                if (progresso > 0f) {
                    CircularProgressIndicator(
                        progress = { progresso },
                        modifier = Modifier.size(38.dp),
                        strokeWidth = 3.dp,
                    )
                    Text(
                        text = (progresso * 100).toInt().toString() + "%",
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.primary,
                    )
                } else {
                    CircularProgressIndicator(
                        modifier = Modifier.size(30.dp),
                        strokeWidth = 3.dp,
                    )
                }
            }
            EstadoDownloadAnime.PAUSADO -> Icon(
                imageVector = MaterialSymbols.RoundedFilled.Pause,
                contentDescription = stringResource(MR.strings.ink_download_pausado_toque_pra_ver),
                tint = MaterialTheme.colorScheme.primary,
            )
            EstadoDownloadAnime.AGUARDANDO_WIFI -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = stringResource(MR.strings.ink_aguardando_wi_fi_pra_baixar),
                tint = MaterialTheme.colorScheme.tertiary,
            )
            EstadoDownloadAnime.AGUARDANDO_HORARIO -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando o horário pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )
            EstadoDownloadAnime.AGUARDANDO_ESPACO -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando espaço pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )
            EstadoDownloadAnime.AGUARDANDO_CARREGADOR -> Icon(
                imageVector = MaterialSymbols.Rounded.Schedule,
                contentDescription = "Aguardando o carregador pra baixar",
                tint = MaterialTheme.colorScheme.tertiary,
            )
            EstadoDownloadAnime.CONCLUIDO -> Icon(
                imageVector = MaterialSymbols.RoundedFilled.CheckCircle,
                contentDescription = stringResource(MR.strings.ink_baixado_toque_pra_assistir_offline),
                tint = MaterialTheme.colorScheme.primary,
            )
            EstadoDownloadAnime.ERRO -> Icon(
                imageVector = MaterialSymbols.Rounded.Error,
                contentDescription = stringResource(MR.strings.ink_erro_no_download_toque_pra),
                tint = MaterialTheme.colorScheme.error,
            )
        }
    }
}

// INKVERSE pacote 259: alternativas do episodio em
// JSON pro player (folha HQ e queda automatica).
// Leitura defensiva do outro lado: formato estranho
// vira lista vazia e o episodio toca igual.
private fun alternativasVideosJson(
    lista: List<VideoEscolhivel>,
): String {
    val ordenadas = ordenarVideosMaiorQualidade(lista)
    val resultado = JSONArray()
    ordenadas.forEach { escolhivel ->
        val video = escolhivel.video
        val headersJson = JSONObject()
        escolhivel.headers.forEach { (nome, valor) ->
            if (!headersJson.has(nome)) {
                headersJson.put(nome, valor)
            }
        }
        val legendasJson = JSONArray()
        video.subtitleTracks.forEach { legenda ->
            legendasJson.put(
                JSONObject()
                    .put("url", legenda.url)
                    .put("lang", legenda.lang),
            )
        }
        resultado.put(
            JSONObject()
                .put("servidor", escolhivel.servidor)
                .put("titulo", video.videoTitle)
                .put("url", video.videoUrl.trim())
                .put("resolucao", qualidadeDoVideo(video) ?: -1)
                .put("bitrate", video.bitrate ?: -1)
                .put("preferido", video.preferred)
                .put("headers", headersJson.toString())
                .put("legendas", legendasJson.toString())
                .put("audios", audiosDoVideoJson(video))
                .put("mpvArgs", mpvArgsDoVideoJson(video))
                .put("timestamps", timestampsDoVideoJson(video)),
        )
    }
    return resultado.toString()
}

// Servidor/qualidade lembrados: o de baixar manda, e o de
// assistir entra quando ainda nao baixou nada.
private fun lembrarEscolhaVideo(
    context: Context,
    baixar: Boolean,
    servidor: String,
    qualidade: Int?,
) {
    // Pacote 35: em modo anonimo nao lembra servidor/qualidade.
    if (modoAnonimoAtivo(context)) return
    val prefixo = if (baixar) "download" else "assistir"
    val editor = context
        .getSharedPreferences("inkverse_anime", Context.MODE_PRIVATE)
        .edit()
        .putString(prefixo + "_servidor", servidor)
    if (qualidade != null && qualidade > 0) {
        editor.putInt(prefixo + "_qualidade", qualidade)
    }
    editor.apply()
}

private fun escolhaVideoLembrada(
    context: Context,
    pacoteFonte: String? = null,
): Pair<String?, Int?> {
    val prefs = context.getSharedPreferences(
        "inkverse_anime",
        Context.MODE_PRIVATE,
    )
    // INKVERSE pacote 298: servidor preferido
    // desta fonte manda antes do lembrado geral.
    val servidor = servidorPreferidoDaFonte(context, pacoteFonte)
        ?: prefs.getString("download_servidor", null)
        ?: prefs.getString("assistir_servidor", null)
    // INKVERSE (auditoria 54): qualidade preferida desta
    // fonte (engrenagem) manda na escolha automatica.
    val qualidade = qualidadePreferidaDaFonte(context, pacoteFonte)
        ?: prefs.getInt("download_qualidade", -1)
            .takeIf { it > 0 }
        ?: prefs.getInt("assistir_qualidade", -1).takeIf { it > 0 }
        // INKVERSE (auditoria 48): qualidade preferida
        // padrao (480p/720p/1080p) quando nao ha lembrada.
        ?: context.getSharedPreferences("inkverse_player", 0)
            .getInt("qualidade_preferida_padrao", 0)
            .takeIf { it > 0 }
    return servidor to qualidade
}

private fun rotuloStatus(status: Int): String = when (status) {
    SAnime.ONGOING -> "Em andamento"
    SAnime.COMPLETED -> "Concluído"
    SAnime.LICENSED -> "Licenciado"
    SAnime.PUBLISHING_FINISHED -> "Publicação finalizada"
    SAnime.CANCELLED -> "Cancelado"
    SAnime.ON_HIATUS -> "Em hiato"
    SAnime.UPCOMING -> "Em breve"
    else -> "Desconhecido"
}

private fun formatarNumero(numero: Float): String =
    if (numero % 1f == 0f) numero.toInt().toString() else numero.toString()

private fun formatarData(millis: Long): String =
    SimpleDateFormat("dd/MM/yyyy", Locale("pt", "BR")).format(Date(millis))
