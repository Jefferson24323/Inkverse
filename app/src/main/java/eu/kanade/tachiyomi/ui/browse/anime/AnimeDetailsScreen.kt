package eu.kanade.tachiyomi.ui.browse.anime

import android.content.Intent
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import coil3.compose.AsyncImage
import eu.kanade.tachiyomi.animesource.model.FetchType
import eu.kanade.tachiyomi.animesource.model.Hoster
import eu.kanade.tachiyomi.animesource.model.SAnime
import eu.kanade.tachiyomi.animesource.model.SEpisode
import eu.kanade.tachiyomi.animesource.model.Video
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.ui.player.PlayerActivity
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.core.navigation.AnimeDetailsRoute
import mihon.core.navigation.LocalNavigator
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.Favorite
import mihon.icons.materialsymbols.rounded.Refresh
import mihon.icons.materialsymbols.roundedfilled.Favorite
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import org.json.JSONArray
import org.json.JSONObject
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

private data class VideoEscolhivel(
    val servidor: String,
    val video: Video,
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AnimeDetailsScreen(fonteId: Long, animeUrl: String) {
    val context = LocalContext.current
    val navigator = LocalNavigator.current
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
    var carregando by remember { mutableStateOf(true) }
    var erro by remember { mutableStateOf<String?>(null) }
    var ordemCrescente by remember { mutableStateOf(true) }
    var animeIdSalvo by remember { mutableStateOf<Long?>(null) }
    var naBiblioteca by remember { mutableStateOf(false) }
    var episodiosSalvos by remember {
        mutableStateOf<Map<String, EpisodioSalvo>>(emptyMap())
    }

    var episodioEscolhido by remember { mutableStateOf<SEpisode?>(null) }
    var videos by remember { mutableStateOf<List<VideoEscolhivel>>(emptyList()) }
    var carregandoVideos by remember { mutableStateOf(false) }
    var erroVideos by remember { mutableStateOf<String?>(null) }
    // Geracao + Job: resposta velha nao sobrescreve a atual, e
    // video do episodio A nunca aparece nem toca no episodio B.
    var geracao by remember { mutableStateOf(0) }
    var tarefa by remember { mutableStateOf<Job?>(null) }
    var geracaoVideos by remember { mutableStateOf(0) }
    var tarefaVideos by remember { mutableStateOf<Job?>(null) }

    fun carregar() {
        val atual = carregada ?: return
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
                anime = sanitizarAnime(resultado.first, animeUrl)
                episodios = sanitizarEpisodios(resultado.second)
                temporadas = sanitizarTemporadas(resultado.third)
                AnimeFontes.lembrarAnime(fonteId, resultado.first)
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

    fun tocar(video: Video, servidor: String) {
        val atual = carregada ?: return
        val url = video.videoUrl.trim()
        when {
            url.isBlank() || url == "null" -> {
                erroVideos = "Este servidor não devolveu um link de vídeo."
                return
            }
            url.startsWith("magnet:") || url.endsWith(".torrent", ignoreCase = true) -> {
                erroVideos = "Este vídeo é torrent, e o player do INKVERSE ainda " +
                    "não toca torrent. Escolha outro servidor."
                return
            }
            url.contains("localhost:1") || url.contains("127.0.0.1:1") -> {
                erroVideos = "Esta fonte usa um servidor local que o INKVERSE " +
                    "ainda não suporta. Escolha outro servidor."
                return
            }
        }
        val headers = video.headers ?: (atual.fonte as? AnimeHttpSource)?.headers
        val headersJson = JSONObject()
        headers?.forEach { (nome, valor) ->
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
        }
        episodioEscolhido = null
        context.startActivity(intent)
    }

    fun buscarVideos(episodio: SEpisode) {
        val atual = carregada ?: return
        val animeAtual = anime ?: return
        // Episodio novo cancela a busca do anterior: video do
        // episodio A nao aparece (nem toca/grava) no episodio B.
        geracaoVideos++
        tarefaVideos?.cancel()
        val minhaGeracao = geracaoVideos
        episodioEscolhido = episodio
        videos = emptyList()
        erroVideos = null
        carregandoVideos = true
        tarefaVideos = escopo.launch {
            try {
                val encontrados = run {
                    withContext(Dispatchers.IO) {
                        val fonte = atual.fonte
                        val hosters = try {
                            chamarFonte { fonte.getHosterList(animeAtual, episodio) }
                        } catch (e: IllegalStateException) {
                            // Fonte antiga (pré-hoster): vídeos direto
                            // do episódio.
                            listOf(
                                Hoster(
                                    hosterName = atual.nome,
                                    videoList = chamarFonte { fonte.getVideoList(episodio) },
                                ),
                            )
                        }
                        // Servidores em paralelo, cada um com seu
                        // timeout e erro isolado: um servidor lento
                        // ou quebrado nao trava os outros.
                        coroutineScope {
                            hosters.map { hoster ->
                                async {
                                    val doHoster = try {
                                        chamarFonte {
                                            hoster.videoList
                                                ?: fonte.getVideoList(hoster)
                                        }
                                    } catch (e: CancellationException) {
                                        throw e
                                    } catch (e: Throwable) {
                                        emptyList()
                                    }
                                    doHoster.map { video ->
                                        val resolvido = if (!video.initialized &&
                                            fonte is AnimeHttpSource
                                        ) {
                                            try {
                                                chamarFonte {
                                                    fonte.resolveVideo(video)
                                                } ?: video
                                            } catch (e: CancellationException) {
                                                throw e
                                            } catch (e: Throwable) {
                                                video
                                            }
                                        } else {
                                            video
                                        }
                                        VideoEscolhivel(
                                            servidor = hoster.hosterName
                                                .takeIf {
                                                    it.isNotBlank() &&
                                                        it != "no_hoster_list"
                                                } ?: atual.nome,
                                            video = resolvido,
                                        )
                                    }
                                }
                            }.awaitAll().flatten()
                        }
                    }
                }
                if (minhaGeracao != geracaoVideos) return@launch
                videos = encontrados
                if (encontrados.isEmpty()) {
                    erroVideos = "Nenhum servidor devolveu vídeo pra este episódio."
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

    LaunchedEffect(fonteId, animeUrl) {
        if (carregada == null) {
            AnimeFontes.carregar(context)
            carregada = AnimeFontes.fonte(fonteId)
            if (anime == null) anime = AnimeFontes.animeVisto(fonteId, animeUrl)
        }
        if (carregada != null) {
            carregar()
        } else {
            carregando = false
            erro = "Esta fonte não está mais carregada. Volte e abra de novo " +
                "pela aba Fontes."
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

    val episodiosOrdenados = remember(episodios, ordemCrescente) {
        val ordenados = episodios.sortedWith(
            compareBy<SEpisode> { it.episode_number }
                .thenBy { it.date_upload }
                .thenBy { it.name.lowercase() },
        )
        if (ordemCrescente) ordenados else ordenados.reversed()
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
                    contentDescription = "Voltar",
                )
            }
            Text(
                text = anime?.title?.takeIf { it.isNotBlank() } ?: "Anime",
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f),
            )
            IconButton(
                onClick = {
                    val atual = anime ?: return@IconButton
                    escopo.launch {
                        runCatching {
                            naBiblioteca = AnimeBanco.alternarBiblioteca(
                                context,
                                fonteId,
                                atual,
                            )
                        }
                    }
                },
            ) {
                Icon(
                    imageVector = if (naBiblioteca) {
                        MaterialSymbols.RoundedFilled.Favorite
                    } else {
                        MaterialSymbols.Rounded.Favorite
                    },
                    contentDescription = if (naBiblioteca) {
                        "Remover da biblioteca"
                    } else {
                        "Salvar na biblioteca"
                    },
                    tint = if (naBiblioteca) {
                        MaterialTheme.colorScheme.primary
                    } else {
                        MaterialTheme.colorScheme.onSurfaceVariant
                    },
                )
            }
            IconButton(onClick = { carregar() }) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Refresh,
                    contentDescription = "Atualizar",
                )
            }
        }

        when {
            carregando && anime?.title.isNullOrBlank() -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            erro != null && episodios.isEmpty() && temporadas.isEmpty() -> {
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
                    Button(onClick = { carregar() }) {
                        Text("Tentar de novo")
                    }
                }
            }
            else -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    item(key = "cabecalho") {
                        CabecalhoAnime(
                            anime = anime,
                            nomeFonte = carregada?.nome.orEmpty(),
                        )
                        if (anime != null) {
                            Spacer(Modifier.height(12.dp))
                            Button(
                                onClick = {
                                    val atual = anime ?: return@Button
                                    escopo.launch {
                                        runCatching {
                                            naBiblioteca =
                                                AnimeBanco.alternarBiblioteca(
                                                    context,
                                                    fonteId,
                                                    atual,
                                                )
                                        }
                                    }
                                },
                                modifier = Modifier.fillMaxWidth(),
                            ) {
                                Icon(
                                    imageVector = if (naBiblioteca) {
                                        MaterialSymbols.RoundedFilled.Favorite
                                    } else {
                                        MaterialSymbols.Rounded.Favorite
                                    },
                                    contentDescription = null,
                                )
                                Spacer(Modifier.width(8.dp))
                                Text(
                                    if (naBiblioteca) {
                                        "Na biblioteca — toque pra remover"
                                    } else {
                                        "Salvar na biblioteca"
                                    },
                                )
                            }
                        }
                        if (carregando) {
                            Spacer(Modifier.height(12.dp))
                            CircularProgressIndicator()
                        }
                        erro?.let {
                            Spacer(Modifier.height(8.dp))
                            Text(
                                text = it,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.error,
                            )
                        }
                        Spacer(Modifier.height(16.dp))
                    }
                    if (temporadas.isNotEmpty()) {
                        item(key = "titulo-temporadas") {
                            Text(
                                text = "Temporadas",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold,
                            )
                            Spacer(Modifier.height(8.dp))
                        }
                        items(temporadas, key = { it.url }) { temporada ->
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable {
                                        AnimeFontes.lembrarAnime(fonteId, temporada)
                                        navigator.push(
                                            AnimeDetailsRoute(fonteId, temporada.url),
                                        )
                                    }
                                    .padding(vertical = 8.dp),
                            ) {
                                CapaMiniatura(temporada.thumbnail_url, temporada.title)
                                Spacer(Modifier.width(12.dp))
                                Text(
                                    text = temporada.title,
                                    style = MaterialTheme.typography.bodyMedium,
                                    modifier = Modifier.weight(1f),
                                )
                            }
                            HorizontalDivider()
                        }
                    } else {
                        item(key = "titulo-episodios") {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier.fillMaxWidth(),
                            ) {
                                Text(
                                    text = "Episódios (${episodios.size})",
                                    style = MaterialTheme.typography.titleMedium,
                                    fontWeight = FontWeight.Bold,
                                    modifier = Modifier.weight(1f),
                                )
                                TextButton(
                                    onClick = { ordemCrescente = !ordemCrescente },
                                ) {
                                    Text(
                                        if (ordemCrescente) {
                                            "Do primeiro ao último"
                                        } else {
                                            "Do último ao primeiro"
                                        },
                                    )
                                }
                            }
                            if (!carregando && episodios.isEmpty()) {
                                Text(
                                    text = "A fonte não listou nenhum episódio.",
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                            }
                            Spacer(Modifier.height(4.dp))
                        }
                        items(
                            episodiosOrdenados,
                            key = { it.url },
                        ) { episodio ->
                            ItemEpisodio(
                                episodio = episodio,
                                salvo = episodiosSalvos[episodio.url],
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
                                onClick = { buscarVideos(episodio) },
                            )
                            HorizontalDivider()
                        }
                    }
                }
            }
        }
    }

    if (episodioEscolhido != null) {
        ModalBottomSheet(onDismissRequest = { episodioEscolhido = null }) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .verticalScroll(rememberScrollState())
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(
                    text = episodioEscolhido?.name ?: "Episódio",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(4.dp))
                Text(
                    text = "Escolha o servidor e a qualidade:",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(12.dp))
                when {
                    carregandoVideos -> {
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
                    }
                    else -> {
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
                                                tocar(escolhivel.video, servidor)
                                            }
                                            .padding(vertical = 10.dp),
                                    ) {
                                        Icon(
                                            imageVector = MaterialSymbols.RoundedFilled.PlayArrow,
                                            contentDescription = null,
                                            tint = MaterialTheme.colorScheme.primary,
                                        )
                                        Spacer(Modifier.width(12.dp))
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(
                                                text = escolhivel.video.videoTitle
                                                    .ifBlank { "Vídeo" },
                                                style = MaterialTheme.typography.bodyMedium,
                                            )
                                            val extras = listOfNotNull(
                                                escolhivel.video.resolution
                                                    ?.let { it.toString() + "p" },
                                                if (escolhivel.video.subtitleTracks.isNotEmpty()) {
                                                    "com legenda"
                                                } else {
                                                    null
                                                },
                                                if (escolhivel.video.preferred) {
                                                    "recomendado"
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

@Composable
private fun CabecalhoAnime(anime: SAnime?, nomeFonte: String) {
    if (anime == null) return
    Surface(
        shape = RoundedCornerShape(20.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(modifier = Modifier.fillMaxWidth()) {
                Box(
                    modifier = Modifier
                        .width(124.dp)
                        .aspectRatio(0.68f)
                        .clip(RoundedCornerShape(16.dp))
                        .background(MaterialTheme.colorScheme.surfaceVariant),
                    contentAlignment = Alignment.Center,
                ) {
                    val capa = anime.thumbnail_url
                    if (!capa.isNullOrBlank()) {
                        AsyncImage(
                            model = capa,
                            contentDescription = anime.title,
                            contentScale = ContentScale.Crop,
                            modifier = Modifier.fillMaxSize(),
                        )
                    } else {
                        Text(
                            text = anime.title.take(1).uppercase(),
                            style = MaterialTheme.typography.headlineLarge,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
                Spacer(Modifier.width(16.dp))
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = anime.title,
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                    )
                    val autor = listOfNotNull(
                        anime.author?.takeIf { it.isNotBlank() },
                        anime.artist?.takeIf { it.isNotBlank() && it != anime.author },
                    ).joinToString(", ")
                    if (autor.isNotBlank()) {
                        Spacer(Modifier.height(4.dp))
                        Text(
                            text = autor,
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    val selos = listOf(
                        rotuloStatus(anime.status),
                        nomeFonte,
                    ).filter { it.isNotBlank() }
                    if (selos.isNotEmpty()) {
                        Spacer(Modifier.height(10.dp))
                        FlowRow(
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            selos.forEach { selo ->
                                Text(
                                    text = selo,
                                    style = MaterialTheme.typography.labelMedium,
                                    fontWeight = FontWeight.SemiBold,
                                    color = MaterialTheme.colorScheme.onPrimaryContainer,
                                    modifier = Modifier
                                        .background(
                                            color = MaterialTheme.colorScheme
                                                .primaryContainer,
                                            shape = RoundedCornerShape(50),
                                        )
                                        .padding(horizontal = 10.dp, vertical = 4.dp),
                                )
                            }
                        }
                    }
                    val generos = runCatching { anime.getGenres() }
                        .getOrNull().orEmpty()
                    if (generos.isNotEmpty()) {
                        Spacer(Modifier.height(10.dp))
                        FlowRow(
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            generos.forEach { genero ->
                                Text(
                                    text = genero,
                                    style = MaterialTheme.typography.labelMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier
                                        .background(
                                            color = MaterialTheme.colorScheme
                                                .surfaceContainerHighest,
                                            shape = RoundedCornerShape(50),
                                        )
                                        .padding(horizontal = 10.dp, vertical = 4.dp),
                                )
                            }
                        }
                    }
                }
            }
            val descricao = anime.description?.takeIf { it.isNotBlank() }
            if (descricao != null) {
                var expandida by remember(anime.url) { mutableStateOf(false) }
                Spacer(Modifier.height(14.dp))
                Text(
                    text = descricao,
                    style = MaterialTheme.typography.bodyMedium,
                    maxLines = if (expandida) Int.MAX_VALUE else 4,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.clickable { expandida = !expandida },
                )
            }
        }
    }
}

@Composable
private fun CapaMiniatura(capa: String?, titulo: String) {
    Box(
        modifier = Modifier
            .size(width = 48.dp, height = 68.dp)
            .clip(RoundedCornerShape(8.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant),
        contentAlignment = Alignment.Center,
    ) {
        if (!capa.isNullOrBlank()) {
            AsyncImage(
                model = capa,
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
    salvo: EpisodioSalvo?,
    onAlternarAssistido: () -> Unit,
    onClick: () -> Unit,
) {
    val assistido = salvo?.assistido == true
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
        border = BorderStroke(
            width = 1.dp,
            color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.5f),
        ),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick),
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
                        model = miniatura,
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
                            "Episódio"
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
                    if (episodio.fillermark) "filler" else null,
                )
                if (detalhes.isNotEmpty()) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = detalhes.joinToString(" • "),
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                if (assistido) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = "Assistido",
                        style = MaterialTheme.typography.bodySmall,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.primary,
                    )
                } else if (salvo != null && salvo.posicaoMs > 0) {
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = "Continuar de onde parou",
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
            IconButton(onClick = onAlternarAssistido) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Check,
                    contentDescription = if (assistido) {
                        "Marcar como não assistido"
                    } else {
                        "Marcar como assistido"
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
                    contentDescription = "Assistir",
                    tint = MaterialTheme.colorScheme.onPrimaryContainer,
                )
            }
        }
    }
}

private fun rotuloStatus(status: Int): String = when (status) {
    SAnime.ONGOING -> "Em lançamento"
    SAnime.COMPLETED -> "Completo"
    SAnime.LICENSED -> "Licenciado"
    SAnime.PUBLISHING_FINISHED -> "Publicação encerrada"
    SAnime.CANCELLED -> "Cancelado"
    SAnime.ON_HIATUS -> "Em hiato"
    SAnime.UPCOMING -> "Em breve"
    else -> ""
}

private fun formatarNumero(numero: Float): String =
    if (numero % 1f == 0f) numero.toInt().toString() else numero.toString()

private fun formatarData(millis: Long): String =
    SimpleDateFormat("dd/MM/yyyy", Locale("pt", "BR")).format(Date(millis))
