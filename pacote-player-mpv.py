#!/usr/bin/env python3
"""INKVERSE - player com motor MPV, igual ao AniZen/Aniyomi.

O ExoPlayer nao reconhecia o codec dos episodios das fontes (faixas
video:?/audio:?, sem faixa de video selecionada, tela preta com o
audio tocando). O AniZen/Aniyomi toca com MPV, que decodifica por
software quase tudo. Este pacote troca o motor, mantendo controles
no padrao desses apps (paisagem, tela cheia, gestos), headers,
legendas, posicao salva, historico e assistido da fase 3.
"""
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
PLAYER = RAIZ / "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
CATALOGO = RAIZ / "gradle/libs.versions.toml"
BUILD_APP = RAIZ / "app/build.gradle.kts"
LAYOUT_ANTIGO = RAIZ / "app/src/main/res/layout/inkverse_player_view.xml"
README = RAIZ / "README.md"

NOVO_PLAYER = r'''
// Adapted from https://github.com/salmanbappi/AniZen
// Copyright AniZen/Aniyomi contributors, Apache License 2.0
// Player engine: mpv via aniyomi-mpv-lib (MIT), mpv itself GPL/LGPL.
package eu.kanade.tachiyomi.ui.player

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.content.pm.ActivityInfo
import android.media.AudioManager
import android.net.Uri
import android.os.Bundle
import android.os.ParcelFileDescriptor
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.net.toUri
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import `is`.xyz.mpv.BaseMPVView
import `is`.xyz.mpv.MPV
import `is`.xyz.mpv.Utils
import java.io.File
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import mihon.icons.materialsymbols.MaterialSymbols
import org.json.JSONArray
import org.json.JSONObject

/**
 * INKVERSE - Player de video com motor MPV, no padrao do AniZen/Aniyomi.
 * O MPV decodifica por software quase tudo (HEVC, AV1, VP9, MKV, HLS),
 * entao episodio de fonte toca com imagem mesmo quando o codec nao tem
 * decoder de hardware no aparelho.
 */
class PlayerActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val uriInicial = intent?.getStringExtra(EXTRA_URI)?.toUri()
        val tituloInicial = intent?.getStringExtra(EXTRA_TITULO)
        val headersIniciais = lerHeaders(intent?.getStringExtra(EXTRA_HEADERS))
        val legendasIniciais = lerLegendas(intent?.getStringExtra(EXTRA_LEGENDAS))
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

/** Superficie do MPV com as opcoes que o AniZen usa. */
private class InkverseMPVView(context: Context) : BaseMPVView(context, null) {
    fun iniciar(motor: MPV) {
        mpv = motor
        setVo("gpu")
        motor.setOptionString("profile", "fast")
        motor.setOptionString("hwdec", "auto-copy")
        motor.setOptionString("idle", "yes")
        motor.setOptionString("ytdl", "no")
        motor.setOptionString("keep-open", "yes")
        motor.setOptionString("demuxer-max-bytes", "${64 * 1024 * 1024}")
        motor.setOptionString("demuxer-max-back-bytes", "${64 * 1024 * 1024}")
        motor.setOptionString("alang", "pt,por,pob,en")
        motor.setOptionString("slang", "pt,por,pob,en")
        motor.setOptionString("sub-auto", "fuzzy")
        motor.setOptionString("vd-lavc-film-grain", "cpu")
        val certificado = File(context.filesDir, "mpv/cacert.pem")
        if (!certificado.exists()) {
            runCatching {
                certificado.parentFile?.mkdirs()
                context.assets.open("cacert.pem").use { entrada ->
                    certificado.outputStream().use { saida -> entrada.copyTo(saida) }
                }
            }
        }
        if (certificado.exists()) {
            motor.setOptionString("tls-verify", "yes")
            motor.setOptionString("tls-ca-file", certificado.path)
        }
    }
}

@Composable
private fun PlayerInkverse(
    uri: Uri,
    titulo: String? = null,
    headers: Map<String, String> = emptyMap(),
    legendas: List<Pair<String, String>> = emptyList(),
    animeId: Long = -1L,
    episodioId: Long = -1L,
    posicaoInicialMs: Long = -1L,
    onVoltar: () -> Unit,
) {
    val context = LocalContext.current
    val activity = remember(context) { context.encontrarActivity() }

    var pausado by remember { mutableStateOf(true) }
    var carregando by remember { mutableStateOf(true) }
    var posicaoMs by remember { mutableLongStateOf(0L) }
    var duracaoMs by remember { mutableLongStateOf(0L) }
    var velocidade by remember { mutableFloatStateOf(1f) }
    var controlesVisiveis by remember { mutableStateOf(true) }
    var aviso by remember { mutableStateOf<String?>(null) }
    var erroPlayer by remember { mutableStateOf<String?>(null) }
    var arrastandoBarra by remember { mutableStateOf(false) }
    var posicaoArrasto by remember { mutableFloatStateOf(0f) }
    var ultimaInteracao by remember { mutableLongStateOf(System.currentTimeMillis()) }

    val motor = remember(uri) {
        MPV(context.applicationContext) { mpv ->
            mpv.setOptionString("config", "no")
            mpv.setOptionString("gpu-shader-cache-dir", context.cacheDir.path)
            mpv.setOptionString("icc-cache-dir", context.cacheDir.path)
        }
    }
    val visaoMpv = remember(uri) {
        InkverseMPVView(context).also { it.iniciar(motor) }
    }

    fun salvar() {
        salvarPosicao(context, uri, motor, animeId, episodioId)
    }

    fun mostrarControles() {
        controlesVisiveis = true
        ultimaInteracao = System.currentTimeMillis()
    }

    // Paisagem + tela cheia, igual aos outros apps de anime.
    DisposableEffect(activity) {
        val orientacaoAnterior = activity?.requestedOrientation
        activity?.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
        activity?.window?.let { janela ->
            WindowCompat.setDecorFitsSystemWindows(janela, false)
            WindowInsetsControllerCompat(janela, janela.decorView).apply {
                hide(WindowInsetsCompat.Type.systemBars())
                systemBarsBehavior =
                    WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
            }
        }
        onDispose {
            activity?.requestedOrientation =
                orientacaoAnterior ?: ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
            activity?.window?.let { janela ->
                WindowCompat.setDecorFitsSystemWindows(janela, true)
                WindowInsetsControllerCompat(janela, janela.decorView)
                    .show(WindowInsetsCompat.Type.systemBars())
            }
        }
    }

    LaunchedEffect(uri) {
        val caminho = resolverCaminho(context, uri)
        if (caminho == null) {
            erroPlayer = "Não consegui abrir este vídeo. " +
                "Volte e tente outro servidor ou qualidade."
            return@LaunchedEffect
        }
        val posicaoSalva = if (posicaoInicialMs >= 0) {
            posicaoInicialMs
        } else {
            context.getSharedPreferences("inkverse_videos", 0)
                .getLong("ms:$uri", 0L)
        }
        val opcoes = mutableListOf<Pair<String, String>>()
        if (headers.isNotEmpty() && caminho.startsWith("http")) {
            val campos = headers.entries.joinToString(",") { (chave, valor) ->
                "$chave: ${valor.replace(",", "\\,")}"
            }
            opcoes += "http-header-fields" to campos
        }
        if (caminho.contains(".mpd", ignoreCase = true)) {
            opcoes += "demuxer-lavf-format" to "dash"
        }
        if (posicaoSalva > 0) {
            opcoes += "start" to (posicaoSalva / 1000.0).toString()
        }
        legendas.forEach { (urlLegenda, _) ->
            opcoes += "sub-files-append" to urlLegenda
        }
        motor.command("loadfile", caminho, "replace", "0", formatarOpcoes(opcoes))
        motor.setPropertyBoolean("pause", false)
    }

    DisposableEffect(motor) {
        onDispose {
            salvar()
            runCatching { motor.command("stop") }
            runCatching { motor.nativeDestroy() }
            runCatching { motor.destroySession() }
        }
    }

    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {
        salvar()
        motor.setPropertyBoolean("pause", true)
    }

    // Estado do motor + salvamento periodico (historico/continuar).
    LaunchedEffect(motor) {
        var ciclosSalvando = 0
        var ciclosSemDuracao = 0
        while (true) {
            delay(500)
            val duracao = (motor.getPropertyDouble("duration") ?: 0.0)
            val posicao = (motor.getPropertyDouble("time-pos") ?: 0.0)
            duracaoMs = (duracao * 1000).toLong()
            if (!arrastandoBarra) posicaoMs = (posicao * 1000).toLong()
            pausado = motor.getPropertyBoolean("pause") ?: true
            carregando = (motor.getPropertyBoolean("paused-for-cache") ?: false) ||
                (duracaoMs <= 0 && erroPlayer == null)
            if (duracaoMs > 0) {
                ciclosSemDuracao = 0
            } else if (++ciclosSemDuracao > 60 && erroPlayer == null) {
                erroPlayer = "Não consegui tocar este vídeo. " +
                    "Volte e tente outro servidor ou qualidade."
            }
            if (++ciclosSalvando >= 10) {
                ciclosSalvando = 0
                if (!pausado) salvar()
            }
            if (controlesVisiveis && !pausado &&
                System.currentTimeMillis() - ultimaInteracao > 3500
            ) {
                controlesVisiveis = false
            }
        }
    }

    LaunchedEffect(aviso) {
        if (aviso != null) {
            delay(900)
            aviso = null
        }
    }

    fun alternarPausa() {
        val novo = !(motor.getPropertyBoolean("pause") ?: true)
        motor.setPropertyBoolean("pause", novo)
        pausado = novo
        mostrarControles()
    }

    fun pular(segundos: Int) {
        motor.command("seek", segundos.toString(), "relative")
        aviso = if (segundos > 0) "+${segundos}s" else "${segundos}s"
        mostrarControles()
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black),
    ) {
        AndroidView(factory = { visaoMpv }, modifier = Modifier.fillMaxSize())

        // Gestos: toque mostra/esconde, dois toques pulam 10s,
        // segurar acelera pra 2x, arrastar nas laterais ajusta
        // brilho (esquerda) e volume (direita).
        Box(
            modifier = Modifier
                .fillMaxSize()
                .pointerInput(Unit) {
                    detectTapGestures(
                        onTap = {
                            if (controlesVisiveis) {
                                controlesVisiveis = false
                            } else {
                                mostrarControles()
                            }
                        },
                        onDoubleTap = { toque ->
                            if (toque.x < size.width / 2) pular(-10) else pular(10)
                        },
                        onLongPress = {
                            motor.setPropertyDouble("speed", 2.0)
                            aviso = "2x"
                        },
                        onPress = {
                            tryAwaitRelease()
                            motor.setPropertyDouble("speed", velocidade.toDouble())
                        },
                    )
                },
        )
        Row(modifier = Modifier.fillMaxSize()) {
            Box(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxHeight()
                    .pointerInput(Unit) {
                        detectVerticalDragGestures { _, arrasto ->
                            val janela = activity?.window ?: return@detectVerticalDragGestures
                            val atual = janela.attributes.screenBrightness
                                .takeIf { it >= 0f } ?: 0.5f
                            val novo = (atual - arrasto / size.height)
                                .coerceIn(0.01f, 1f)
                            janela.attributes = janela.attributes.apply {
                                screenBrightness = novo
                            }
                            aviso = "Brilho ${(novo * 100).toInt()}%"
                        }
                    },
            )
            Spacer(Modifier.weight(2f))
            Box(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxHeight()
                    .pointerInput(Unit) {
                        detectVerticalDragGestures { _, arrasto ->
                            val audio = context.getSystemService(Context.AUDIO_SERVICE)
                                as AudioManager
                            val maximo = audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC)
                            val atual = audio.getStreamVolume(AudioManager.STREAM_MUSIC)
                            val passo = if (arrasto < 0) 1 else -1
                            val novo = (atual + passo).coerceIn(0, maximo)
                            audio.setStreamVolume(AudioManager.STREAM_MUSIC, novo, 0)
                            aviso = "Volume ${(novo * 100 / maximo.coerceAtLeast(1))}%"
                        }
                    },
            )
        }

        if (carregando && erroPlayer == null) {
            CircularProgressIndicator(
                color = Color(0xFF06B6D4),
                modifier = Modifier.align(Alignment.Center),
            )
        }
        aviso?.let { texto ->
            Box(
                modifier = Modifier
                    .align(Alignment.Center)
                    .background(Color(0xAA000000), RoundedCornerShape(12.dp))
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(text = texto, color = Color.White, fontWeight = FontWeight.Bold)
            }
        }

        if (controlesVisiveis && erroPlayer == null) {
            Column(modifier = Modifier.fillMaxSize()) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            Brush.verticalGradient(
                                listOf(Color(0xCC000000), Color.Transparent),
                            ),
                        )
                        .statusBarsPadding()
                        .padding(8.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    IconButton(onClick = onVoltar) {
                        Icon(
                            imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                            contentDescription = "Voltar",
                            tint = Color.White,
                        )
                    }
                    Text(
                        text = titulo.orEmpty(),
                        color = Color.White,
                        maxLines = 1,
                        modifier = Modifier
                            .weight(1f)
                            .padding(horizontal = 8.dp),
                    )
                    TextButton(
                        onClick = {
                            velocidade = when (velocidade) {
                                1f -> 1.25f
                                1.25f -> 1.5f
                                1.5f -> 2f
                                2f -> 0.5f
                                else -> 1f
                            }
                            motor.setPropertyDouble("speed", velocidade.toDouble())
                            mostrarControles()
                        },
                    ) {
                        Text(text = "${velocidade}x", color = Color.White)
                    }
                }
                Spacer(Modifier.weight(1f))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    TextButton(onClick = { pular(-10) }) {
                        Text(text = "-10s", color = Color.White)
                    }
                    IconButton(onClick = { alternarPausa() }) {
                        Icon(
                            imageVector = if (pausado) {
                                MaterialSymbols.RoundedFilled.PlayArrow
                            } else {
                                MaterialSymbols.RoundedFilled.Pause
                            },
                            contentDescription = if (pausado) "Tocar" else "Pausar",
                            tint = Color.White,
                            modifier = Modifier.size(56.dp),
                        )
                    }
                    TextButton(onClick = { pular(10) }) {
                        Text(text = "+10s", color = Color.White)
                    }
                }
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(
                            Brush.verticalGradient(
                                listOf(Color.Transparent, Color(0xCC000000)),
                            ),
                        )
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                    ) {
                        Text(
                            text = formatarTempo(
                                if (arrastandoBarra) {
                                    (posicaoArrasto * duracaoMs).toLong()
                                } else {
                                    posicaoMs
                                },
                            ),
                            color = Color.White,
                        )
                        Text(text = formatarTempo(duracaoMs), color = Color.White)
                    }
                    Slider(
                        value = if (arrastandoBarra) {
                            posicaoArrasto
                        } else if (duracaoMs > 0) {
                            (posicaoMs.toFloat() / duracaoMs).coerceIn(0f, 1f)
                        } else {
                            0f
                        },
                        onValueChange = { valor ->
                            arrastandoBarra = true
                            posicaoArrasto = valor
                            mostrarControles()
                        },
                        onValueChangeFinished = {
                            if (duracaoMs > 0) {
                                motor.setPropertyDouble(
                                    "time-pos",
                                    posicaoArrasto * duracaoMs / 1000.0,
                                )
                            }
                            arrastandoBarra = false
                            mostrarControles()
                        },
                        colors = SliderDefaults.colors(
                            thumbColor = Color(0xFF06B6D4),
                            activeTrackColor = Color(0xFF7C3AED),
                        ),
                    )
                }
            }
        }

        if (erroPlayer != null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color(0xE6000000))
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
    }
}

private fun Context.encontrarActivity(): Activity? {
    var atual: Context? = this
    while (atual is ContextWrapper) {
        if (atual is Activity) return atual
        atual = atual.baseContext
    }
    return atual as? Activity
}

/** Link, arquivo ou content:// viram caminho que o MPV abre. */
private fun resolverCaminho(context: Context, uri: Uri): String? {
    return when (uri.scheme?.lowercase()) {
        "file" -> uri.path
        "content" -> runCatching {
            context.contentResolver.openFileDescriptor(uri, "r")
                ?.detachFd()?.let { fd ->
                    val caminhoReal = Utils.findRealPath(fd)
                    if (caminhoReal != null && File(caminhoReal).canRead()) {
                        ParcelFileDescriptor.adoptFd(fd).close()
                        caminhoReal
                    } else {
                        "fd://$fd"
                    }
                }
        }.getOrNull()
        else -> uri.toString()
    }
}

/** Opcoes do loadfile com escape por tamanho, igual ao AniZen. */
private fun formatarOpcoes(opcoes: List<Pair<String, String>>): String {
    val simples = Regex("^[a-zA-Z0-9_.:/+-]*$")
    return opcoes.joinToString(",") { (nome, valor) ->
        if (simples.matches(valor)) {
            "$nome=$valor"
        } else {
            "$nome=%${valor.toByteArray().size}%$valor"
        }
    }
}

private fun formatarTempo(ms: Long): String {
    if (ms <= 0) return "00:00"
    val totalSegundos = ms / 1000
    val horas = totalSegundos / 3600
    val minutos = (totalSegundos % 3600) / 60
    val segundos = totalSegundos % 60
    return if (horas > 0) {
        "%d:%02d:%02d".format(horas, minutos, segundos)
    } else {
        "%02d:%02d".format(minutos, segundos)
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
    context: Context,
    uri: Uri,
    motor: MPV,
    animeId: Long = -1L,
    episodioId: Long = -1L,
) {
    val posicaoMs = ((motor.getPropertyDouble("time-pos") ?: 0.0) * 1000).toLong()
    val duracaoMs = ((motor.getPropertyDouble("duration") ?: 0.0) * 1000).toLong()
    if (duracaoMs <= 0) return
    val terminou = posicaoMs >= duracaoMs - 5000
    context.getSharedPreferences("inkverse_videos", 0).edit()
        .putLong("ms:$uri", if (terminou) 0L else posicaoMs)
        .apply()
    if (animeId >= 0 && episodioId >= 0) {
        val appContext = context.applicationContext
        CoroutineScope(Dispatchers.IO).launch {
            runCatching {
                AnimeBanco.salvarProgresso(
                    context = appContext,
                    animeId = animeId,
                    episodioId = episodioId,
                    posicaoMs = posicaoMs,
                    duracaoMs = duracaoMs,
                )
            }
        }
    }
}
'''.lstrip("\n")


def editar(caminho, trocas):
    texto = caminho.read_text(encoding="utf-8")
    original = texto
    for antigo, novo in trocas:
        if novo in texto:
            continue
        if antigo not in texto:
            print(f"AVISO: trecho nao encontrado em {caminho.name}: {antigo[:60]!r}")
            continue
        texto = texto.replace(antigo, novo, 1)
    if texto != original:
        caminho.write_text(texto, encoding="utf-8")
        print(f"editado: {caminho.relative_to(RAIZ)}")


def main():
    if not PLAYER.exists():
        print("PlayerActivity.kt nao encontrado; rode na raiz do repositorio.")
        return 1

    # 1. Dependencia do MPV (mesma lib/versao do AniZen, via JitPack,
    #    que o settings.gradle.kts ja tem como repositorio).
    editar(CATALOGO, [(
        'androidx-media3-ui = { module = "androidx.media3:media3-ui", version.ref = "androidx-media3" }',
        'androidx-media3-ui = { module = "androidx.media3:media3-ui", version.ref = "androidx-media3" }\n'
        '# INKVERSE: motor MPV do player, igual ao AniZen/Aniyomi\n'
        'aniyomi-mpv = { module = "com.github.salmanbappi:aniyomi-mpv-lib", version = "v0.2.3" }',
    )])
    editar(BUILD_APP, [(
        "    implementation(libs.androidx.media3.ui)",
        "    implementation(libs.androidx.media3.ui)\n"
        "    // INKVERSE: motor MPV do player (AniZen/Aniyomi)\n"
        "    implementation(libs.aniyomi.mpv)",
    )])

    # 2. Player novo (motor MPV + controles/gestos no padrao AniZen).
    atual = PLAYER.read_text(encoding="utf-8")
    if atual != NOVO_PLAYER:
        PLAYER.write_text(NOVO_PLAYER, encoding="utf-8")
        print(f"editado: {PLAYER.relative_to(RAIZ)}")

    # 3. Layout do PlayerView antigo nao e mais usado.
    if LAYOUT_ANTIGO.exists():
        LAYOUT_ANTIGO.unlink()
        print(f"removido: {LAYOUT_ANTIGO.relative_to(RAIZ)}")

    # 4. Credito do motor no README.
    if README.exists():
        texto = README.read_text(encoding="utf-8")
        credito = (
            " O player de video usa o motor [MPV](https://mpv.io) atraves da "
            "[aniyomi-mpv-lib](https://github.com/salmanbappi/aniyomi-mpv-lib) "
            "(MIT; o MPV e distribuido sob GPL/LGPL), o mesmo motor do AniZen/Aniyomi."
        )
        if "aniyomi-mpv-lib" not in texto and "Licença Apache 2.0" in texto:
            texto = texto.replace(
                " Distribuído sob a [Licença Apache 2.0](LICENSE).",
                credito + " Distribuído sob a [Licença Apache 2.0](LICENSE).",
                1,
            )
            README.write_text(texto, encoding="utf-8")
            print("editado: README.md")

    print("Player MPV aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
