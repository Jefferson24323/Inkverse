package eu.kanade.tachiyomi.ui.player

import android.net.Uri
import android.os.Bundle
import android.view.LayoutInflater
import android.view.TextureView
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.net.toUri
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.media3.common.C
import androidx.media3.common.MediaItem
import androidx.media3.common.MimeTypes
import androidx.media3.common.PlaybackException
import androidx.media3.common.Player
import androidx.media3.common.VideoSize
import androidx.media3.datasource.DefaultDataSource
import androidx.media3.datasource.DefaultHttpDataSource
import androidx.media3.exoplayer.DefaultRenderersFactory
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory
import androidx.media3.exoplayer.trackselection.DefaultTrackSelector
import androidx.media3.ui.PlayerView
import eu.kanade.tachiyomi.R
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject

/**
 * INKVERSE - Player de video (fase 1).
 * Toca video de link direto (mp4, mkv, m3u8) ou arquivo do celular.
 */
class PlayerActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val uriInicial = intent?.getStringExtra(EXTRA_URI)?.toUri()
        // INKVERSE fase 2b: video vindo de fonte de anime traz titulo,
        // headers exigidos pela fonte e legendas externas.
        val tituloInicial = intent?.getStringExtra(EXTRA_TITULO)
        val headersIniciais = lerHeaders(intent?.getStringExtra(EXTRA_HEADERS))
        val legendasIniciais = lerLegendas(intent?.getStringExtra(EXTRA_LEGENDAS))
        val mimeInicial = intent?.getStringExtra(EXTRA_MIME)
        val animeIdInicial = intent?.getLongExtra(EXTRA_ANIME_ID, -1L) ?: -1L
        val episodioIdInicial =
            intent?.getLongExtra(EXTRA_EPISODIO_ID, -1L) ?: -1L
        val posicaoInicial = intent?.getLongExtra(EXTRA_POSICAO_MS, -1L) ?: -1L
        setContent {
            MaterialTheme(
                colorScheme = darkColorScheme(
                    primary = Color(0xFF7C3AED),
                    secondary = Color(0xFF06B6D4),
                    background = Color(0xFF090B12),
                    surface = Color(0xFF171B2B),
                ),
            ) {
                TelaPlayerInkverse(
                    uriInicial = uriInicial,
                    tituloInicial = tituloInicial,
                    headersIniciais = headersIniciais,
                    legendasIniciais = legendasIniciais,
                    mimeInicial = mimeInicial,
                    animeId = animeIdInicial,
                    episodioId = episodioIdInicial,
                    posicaoInicialMs = posicaoInicial,
                    onVoltar = { finish() },
                )
            }
        }
    }

    companion object {
        const val EXTRA_URI = "inkverse_player_uri"
        const val EXTRA_TITULO = "inkverse_player_titulo"
        const val EXTRA_HEADERS = "inkverse_player_headers"
        const val EXTRA_LEGENDAS = "inkverse_player_legendas"
        const val EXTRA_MIME = "inkverse_player_mime"
        const val EXTRA_ANIME_ID = "inkverse_player_anime_id"
        const val EXTRA_EPISODIO_ID = "inkverse_player_episodio_id"
        const val EXTRA_POSICAO_MS = "inkverse_player_posicao_ms"
    }
}

@Composable
private fun TelaPlayerInkverse(
    uriInicial: Uri?,
    tituloInicial: String? = null,
    headersIniciais: Map<String, String> = emptyMap(),
    legendasIniciais: List<Pair<String, String>> = emptyList(),
    mimeInicial: String? = null,
    animeId: Long = -1L,
    episodioId: Long = -1L,
    posicaoInicialMs: Long = -1L,
    onVoltar: () -> Unit,
) {
    var uriVideo by remember { mutableStateOf(uriInicial) }
    val uriAtual = uriVideo

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFF090B12)),
    ) {
        if (uriAtual == null) {
            EscolherVideoInkverse(
                onAssistir = { uriVideo = it },
                onVoltar = onVoltar,
            )
        } else {
            PlayerInkverse(
                uri = uriAtual,
                titulo = tituloInicial,
                headers = headersIniciais,
                legendas = legendasIniciais,
                mime = mimeInicial,
                animeId = animeId,
                episodioId = episodioId,
                posicaoInicialMs = posicaoInicialMs,
                onVoltar = onVoltar,
            )
        }
    }
}

@Composable
private fun EscolherVideoInkverse(onAssistir: (Uri) -> Unit, onVoltar: () -> Unit) {
    var link by remember { mutableStateOf("") }
    val seletorArquivo = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocument(),
    ) { uri ->
        if (uri != null) onAssistir(uri)
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        verticalArrangement = Arrangement.Center,
    ) {
        Text(
            text = "Player de vídeo",
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold,
            color = Color.White,
        )
        Text(
            text = "Cole o link direto de um vídeo ou abra um arquivo do celular.",
            style = MaterialTheme.typography.bodyMedium,
            color = Color(0xFFB9BED6),
        )
        Spacer(Modifier.height(24.dp))
        OutlinedTextField(
            value = link,
            onValueChange = { link = it },
            label = { Text("Link do vídeo") },
            placeholder = { Text("https://.../video.mp4") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth(),
        )
        Spacer(Modifier.height(16.dp))
        Button(
            onClick = { if (link.isNotBlank()) onAssistir(link.trim().toUri()) },
            enabled = link.isNotBlank(),
            colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
            modifier = Modifier
                .fillMaxWidth()
                .background(
                    brush = Brush.horizontalGradient(
                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                    ),
                    shape = RoundedCornerShape(50),
                ),
        ) {
            Text(text = "Assistir", color = Color.White)
        }
        Spacer(Modifier.height(8.dp))
        TextButton(
            onClick = { seletorArquivo.launch(arrayOf("video/*")) },
            modifier = Modifier.fillMaxWidth(),
        ) {
            Text(text = "Abrir arquivo do celular")
        }
        TextButton(onClick = onVoltar, modifier = Modifier.fillMaxWidth()) {
            Text(text = "Voltar")
        }
    }
}

@Composable
private fun PlayerInkverse(
    uri: Uri,
    titulo: String? = null,
    headers: Map<String, String> = emptyMap(),
    legendas: List<Pair<String, String>> = emptyList(),
    mime: String? = null,
    animeId: Long = -1L,
    episodioId: Long = -1L,
    posicaoInicialMs: Long = -1L,
    onVoltar: () -> Unit,
) {
    val context = LocalContext.current
    var velocidade by remember { mutableFloatStateOf(1f) }
    var erroPlayer by remember { mutableStateOf<String?>(null) }
    var primeiroFrame by remember { mutableStateOf(false) }
    var semImagem by remember { mutableStateOf<String?>(null) }
    var proporcaoVideo by remember { mutableFloatStateOf(16f / 9f) }
    // Estrategia de mime: 0 = confiavel pelo link, 1 = farejar,
    // 2 = forcar streaming. Retenta sozinho se a imagem nao vier.
    var tentativa by remember(uri) { mutableIntStateOf(0) }

    val player = remember(uri, tentativa) {
        // Fase 2b: headers da fonte (User-Agent, Referer etc.) valem pro
        // manifesto, pros segmentos e pras legendas.
        val fabricaHttp = DefaultHttpDataSource.Factory()
            .setAllowCrossProtocolRedirects(true)
            .setDefaultRequestProperties(headers)
        headers.entries
            .firstOrNull { it.key.equals("User-Agent", ignoreCase = true) }
            ?.let { fabricaHttp.setUserAgent(it.value) }
        val item = MediaItem.Builder()
            .setUri(uri)
            .apply {
                // Nao forca o mime da fonte: o AniZen toca via MPV,
                // que fareja o conteudo; no ExoPlayer, mime errado
                // monta a fonte de midia errada e sobra so o audio.
                val tipo = tipoConfiavel(uri.toString(), mime, tentativa)
                if (tipo != null) setMimeType(tipo)
                if (legendas.isNotEmpty()) {
                    setSubtitleConfigurations(
                        legendas.map { (urlLegenda, idioma) ->
                            MediaItem.SubtitleConfiguration.Builder(urlLegenda.toUri())
                                .setMimeType(
                                    when {
                                        urlLegenda.contains(".srt", ignoreCase = true) ->
                                            MimeTypes.APPLICATION_SUBRIP
                                        urlLegenda.contains(".ass", ignoreCase = true) ||
                                            urlLegenda.contains(".ssa", ignoreCase = true) ->
                                            MimeTypes.TEXT_SSA
                                        else -> MimeTypes.TEXT_VTT
                                    },
                                )
                                .setLanguage(idioma)
                                .setSelectionFlags(C.SELECTION_FLAG_DEFAULT)
                                .build()
                        },
                    )
                }
            }
            .build()
        ExoPlayer.Builder(context)
            .setRenderersFactory(
                DefaultRenderersFactory(context)
                    .setEnableDecoderFallback(true),
            )
            .setTrackSelector(
                DefaultTrackSelector(context).apply {
                    setParameters(
                        buildUponParameters()
                            .setMaxVideoSize(Int.MAX_VALUE, Int.MAX_VALUE)
                            .setMaxVideoBitrate(Int.MAX_VALUE)
                            .setPreferredAudioLanguage("pt")
                            .build(),
                    )
                },
            )
            .setMediaSourceFactory(
                DefaultMediaSourceFactory(
                    DefaultDataSource.Factory(context, fabricaHttp),
                ),
            )
            .build()
            .apply {
                addListener(
                    object : Player.Listener {
                        override fun onPlayerError(error: PlaybackException) {
                            erroPlayer = "Não consegui tocar este vídeo. " +
                                "Volte e tente outro servidor ou qualidade."
                        }

                        override fun onRenderedFirstFrame() {
                            primeiroFrame = true
                            semImagem = null
                        }

                        override fun onPlaybackStateChanged(playbackState: Int) {
                            if (playbackState == Player.STATE_ENDED) {
                                salvarPosicao(
                                    context,
                                    uri,
                                    this@apply,
                                    animeId,
                                    episodioId,
                                )
                            }
                        }

                        override fun onVideoSizeChanged(videoSize: VideoSize) {
                            if (videoSize.width > 0 && videoSize.height > 0) {
                                proporcaoVideo = videoSize.width.toFloat() /
                                    videoSize.height.toFloat()
                            }
                        }
                    },
                )
                setMediaItem(item)
                seekTo(
                    if (posicaoInicialMs >= 0) {
                        posicaoInicialMs
                    } else {
                        context.getSharedPreferences("inkverse_videos", 0)
                            .getLong("ms:$uri", 0L)
                    },
                )
                prepare()
                playWhenReady = true
            }
    }
    DisposableEffect(player) {
        onDispose {
            salvarPosicao(context, uri, player, animeId, episodioId)
            player.release()
        }
    }

    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {
        salvarPosicao(context, uri, player, animeId, episodioId)
        player.pause()
    }

    // Fase 3a: salva o progresso a cada 5s, pra histórico e
    // continuar de onde parou mesmo se o app fechar de repente.
    LaunchedEffect(player) {
        while (true) {
            delay(5000)
            if (player.isPlaying) {
                salvarPosicao(context, uri, player, animeId, episodioId)
            }
        }
    }

    // Se o audio tocar mas o primeiro frame nao chegar, avisa na
    // tela com o formato do video em vez de tela preta silenciosa.
    LaunchedEffect(player) {
        // So conta o prazo depois que o video comeca de fato, pra
        // internet lenta nao disparar a retentativa.
        while (player.playbackState != Player.STATE_READY) delay(500)
        delay(8000)
        if (!primeiroFrame && erroPlayer == null) {
            if (tentativa < 2) {
                // Sem imagem: tenta outra estrategia de mime antes
                // de desistir, mantendo a posicao salva.
                salvarPosicao(context, uri, player, animeId, episodioId)
                tentativa++
            } else {
                val formato = player.videoFormat
                semImagem = "O vídeo está tocando, mas a imagem não chegou. " +
                    "Volte e tente outro servidor ou qualidade." +
                    if (formato != null) {
                        " (${formato.codecs ?: formato.sampleMimeType ?: "codec?"}" +
                            " ${formato.width}x${formato.height})"
                    } else {
                        " (sem faixa de vídeo; mime da fonte: " +
                            "${mime ?: "nenhum"}; faixas: ${descricaoFaixas(player)})"
                    }
            }
        }
    }

    Box(modifier = Modifier.fillMaxSize()) {
        // Imagem num TextureView: compoe como view normal dentro do
        // Compose, sem o buraco do SurfaceView atras do fundo/overlay
        // (era a tela preta com o tempo avancando).
        AndroidView(
            factory = { ctx ->
                TextureView(ctx).also { textura ->
                    player.setVideoTextureView(textura)
                }
            },
            update = { textura ->
                player.setVideoTextureView(textura)
            },
            modifier = Modifier
                .align(Alignment.Center)
                .aspectRatio(proporcaoVideo),
        )
        AndroidView(
            factory = { ctx ->
                val visao = LayoutInflater.from(ctx)
                    .inflate(R.layout.inkverse_player_view, null) as PlayerView
                visao.apply {
                    this.player = player
                    useController = true
                    controllerShowTimeoutMs = 3000
                    setShowNextButton(false)
                    setShowPreviousButton(false)
                }
            },
            update = { visao ->
                if (visao.player !== player) visao.player = player
            },
            modifier = Modifier.fillMaxSize(),
        )
        if (semImagem != null && erroPlayer == null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = semImagem.orEmpty(),
                    color = Color.White,
                    style = MaterialTheme.typography.bodyLarge,
                )
                Spacer(Modifier.height(16.dp))
                Button(onClick = onVoltar) {
                    Text("Voltar e escolher outro servidor")
                }
            }
        }
        if (erroPlayer != null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = erroPlayer.orEmpty(),
                    color = Color.White,
                    style = MaterialTheme.typography.bodyLarge,
                )
                Spacer(Modifier.height(16.dp))
                Button(onClick = onVoltar) {
                    Text("Voltar e escolher outro servidor")
                }
            }
        }
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .statusBarsPadding()
                .padding(8.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            TextButton(onClick = onVoltar) {
                Text(text = "‹ Voltar", color = Color.White)
            }
            if (!titulo.isNullOrBlank()) {
                Text(
                    text = titulo,
                    color = Color.White,
                    maxLines = 1,
                    modifier = Modifier
                        .weight(1f)
                        .padding(horizontal = 8.dp),
                )
            } else {
                Spacer(Modifier.weight(1f))
            }
            TextButton(
                onClick = {
                    velocidade = when (velocidade) {
                        1f -> 1.25f
                        1.25f -> 1.5f
                        1.5f -> 2f
                        2f -> 0.5f
                        else -> 1f
                    }
                    player.setPlaybackSpeed(velocidade)
                },
            ) {
                Text(text = "${velocidade}x", color = Color.White)
            }
        }
    }
}

private fun lerHeaders(json: String?): Map<String, String> {
    if (json.isNullOrBlank()) return emptyMap()
    return try {
        val objeto = JSONObject(json)
        objeto.keys().asSequence().associateWith { objeto.optString(it) }
            .filterValues { it.isNotBlank() }
    } catch (e: Exception) {
        emptyMap()
    }
}

private fun lerLegendas(json: String?): List<Pair<String, String>> {
    if (json.isNullOrBlank()) return emptyList()
    return try {
        val lista = JSONArray(json)
        (0 until lista.length()).mapNotNull { indice ->
            val item = lista.optJSONObject(indice) ?: return@mapNotNull null
            val url = item.optString("url")
            if (url.isBlank()) null else url to item.optString("lang", "pt")
        }
    } catch (e: Exception) {
        emptyList()
    }
}

private fun salvarPosicao(
    context: android.content.Context,
    uri: Uri,
    player: ExoPlayer,
    animeId: Long = -1L,
    episodioId: Long = -1L,
) {
    val terminou = player.duration > 0 && player.currentPosition >= player.duration - 5000
    context.getSharedPreferences("inkverse_videos", 0).edit()
        .putLong("ms:$uri", if (terminou) 0L else player.currentPosition)
        .apply()
    // Fase 3a: episódio de anime grava posição, assistido e
    // histórico no banco (link/arquivo avulso não entra).
    if (animeId >= 0 && episodioId >= 0 && player.duration > 0) {
        val posicao = player.currentPosition
        val duracao = player.duration
        val appContext = context.applicationContext
        CoroutineScope(Dispatchers.IO).launch {
            runCatching {
                AnimeBanco.salvarProgresso(
                    context = appContext,
                    animeId = animeId,
                    episodioId = episodioId,
                    posicaoMs = posicao,
                    duracaoMs = duracao,
                )
            }
        }
    }
}

private fun tipoConfiavel(url: String, mimeFonte: String?, tentativa: Int): String? {
    val link = url.lowercase()
    val mime = mimeFonte?.trim()?.lowercase()?.takeIf { it.isNotBlank() }
    val ehHls = ".m3u8" in link || "playlist" in link
    val ehDash = ".mpd" in link
    val ehArquivo = listOf(".mp4", ".mkv", ".webm", ".mov", ".avi")
        .any { it in link }
    return when (tentativa) {
        // Farejar: nenhum mime forcado, o ExoPlayer decide pelo conteudo.
        1 -> null
        // Forcar streaming quando o link ou a fonte sugerem HLS/DASH.
        2 -> when {
            ehDash || mime == MimeTypes.APPLICATION_MPD -> MimeTypes.APPLICATION_MPD
            ehHls || mime == MimeTypes.APPLICATION_M3U8 -> MimeTypes.APPLICATION_M3U8
            else -> null
        }
        // Quem manda e o link; mime da fonte so vale se for de
        // streaming e o link nao disser nada. Mime generico ou de
        // arquivo forcado num streaming derruba a faixa de video.
        else -> when {
            ehHls -> MimeTypes.APPLICATION_M3U8
            ehDash -> MimeTypes.APPLICATION_MPD
            ehArquivo -> null
            mime == MimeTypes.APPLICATION_M3U8 -> MimeTypes.APPLICATION_M3U8
            mime == MimeTypes.APPLICATION_MPD -> MimeTypes.APPLICATION_MPD
            else -> null
        }
    }
}

private fun descricaoFaixas(player: ExoPlayer): String {
    val faixas = player.currentTracks.groups.flatMap { grupo ->
        (0 until grupo.length).map { indice ->
            val formato = grupo.getTrackFormat(indice)
            val tipo = when (grupo.type) {
                C.TRACK_TYPE_VIDEO -> "video"
                C.TRACK_TYPE_AUDIO -> "audio"
                C.TRACK_TYPE_TEXT -> "legenda"
                else -> "outra"
            }
            "$tipo:${formato.codecs ?: formato.sampleMimeType ?: "?"}"
        }
    }
    return if (faixas.isEmpty()) "nenhuma" else faixas.distinct().joinToString(", ")
}
