// Adapted from https://github.com/salmanbappi/AniZen
// Copyright AniZen/Aniyomi contributors, Apache License 2.0
// Player engine: mpv via aniyomi-mpv-lib (MIT), mpv itself GPL/LGPL.
package eu.kanade.tachiyomi.ui.player

import android.app.Activity
import android.app.PictureInPictureParams
import android.content.ContentValues
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import android.content.pm.ActivityInfo
import android.content.pm.PackageManager
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.os.ParcelFileDescriptor
import android.provider.MediaStore
import android.util.Rational
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.offset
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
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.FileProvider
import androidx.core.net.toUri
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import eu.kanade.tachiyomi.animesource.model.HttpServer
import eu.kanade.tachiyomi.animesource.online.AnimeHttpSource
import eu.kanade.tachiyomi.torrentServer.TorrentServerApi
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloads
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.EpisodioSalvo
import eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.browse.anime.qualidadeDoVideo
import eu.kanade.tachiyomi.ui.browse.anime.resolverEpisodioVizinho
import `is`.xyz.mpv.BaseMPVView
import `is`.xyz.mpv.MPV
import `is`.xyz.mpv.Utils
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.automirroredrounded.FormatListBulleted
import mihon.icons.materialsymbols.rounded.Block
import mihon.icons.materialsymbols.rounded.Check
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.SkipNext
import mihon.icons.materialsymbols.roundedfilled.Pause
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import mihon.icons.materialsymbols.roundedfilled.Warning
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import kotlin.math.cos
import kotlin.math.sin

/**
 * INKVERSE - Player de video com motor MPV, no padrao do AniZen/Aniyomi.
 * O MPV decodifica por software quase tudo (HEVC, AV1, VP9, MKV, HLS),
 * entao episodio de fonte toca com imagem mesmo quando o codec nao tem
 * decoder de hardware no aparelho.
 */
class PlayerActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (PlayerPreferencias.manterTelaLigada(this)) {
            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        } else {
            window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        }
        val uriInicial = intent?.getStringExtra(EXTRA_URI)?.toUri()
        val tituloInicial = intent?.getStringExtra(EXTRA_TITULO)
        val headersIniciais = lerHeaders(intent?.getStringExtra(EXTRA_HEADERS))
        val legendasIniciais = lerLegendas(intent?.getStringExtra(EXTRA_LEGENDAS))
        val audiosIniciais = lerLegendas(intent?.getStringExtra(EXTRA_AUDIOS))
        val mpvArgsIniciais = lerMpvArgs(intent?.getStringExtra(EXTRA_MPV_ARGS))
        val timestampsIniciais =
            lerTimestamps(intent?.getStringExtra(EXTRA_TIMESTAMPS))
        val animeIdInicial = intent?.getLongExtra(EXTRA_ANIME_ID, -1L) ?: -1L
        val episodioIdInicial =
            intent?.getLongExtra(EXTRA_EPISODIO_ID, -1L) ?: -1L
        val posicaoInicial = intent?.getLongExtra(EXTRA_POSICAO_MS, -1L) ?: -1L
        val fonteIdInicial = intent?.getLongExtra(EXTRA_FONTE_ID, -1L) ?: -1L
        val animeUrlInicial = intent?.getStringExtra(EXTRA_ANIME_URL)
        val animeTituloInicial = intent?.getStringExtra(EXTRA_ANIME_TITULO)
        val servidorInicial = intent?.getStringExtra(EXTRA_SERVIDOR)
        val qualidadeInicial =
            intent?.getIntExtra(EXTRA_QUALIDADE, -1)?.takeIf { it > 0 }
        val ordemCrescenteInicial =
            intent?.getBooleanExtra(EXTRA_ORDEM_CRESCENTE, true) ?: true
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
                    audiosIniciais = audiosIniciais,
                    mpvArgsIniciais = mpvArgsIniciais,
                    timestampsIniciais = timestampsIniciais,
                    animeId = animeIdInicial,
                    episodioId = episodioIdInicial,
                    posicaoInicialMs = posicaoInicial,
                    animeUrl = animeUrlInicial,
                    animeTitulo = animeTituloInicial,
                    servidorPreferido = servidorInicial,
                    qualidadePreferida = qualidadeInicial,
                    ordemCrescente = ordemCrescenteInicial,
                    fonteId = fonteIdInicial,
                    onVoltar = { finish() },
                )
            }
        }
    }

    // INKVERSE (auditoria 27): PiP automatico ao sair do app
    // com o episodio tocando, igual ao Aniyomi. Pausado ou com
    // a preferencia desligada, sair do app nao abre janelinha.
    override fun onUserLeaveHint() {
        super.onUserLeaveHint()
        if (!PlayerPreferencias.pipAutomatico(this) || !tocandoAgora ||
            isInPictureInPictureMode
        ) {
            return
        }
        val suporta = runCatching {
            packageManager.hasSystemFeature(
                PackageManager.FEATURE_PICTURE_IN_PICTURE,
            )
        }.getOrDefault(false)
        if (!suporta) return
        runCatching {
            enterPictureInPictureMode(
                PictureInPictureParams.Builder()
                    .setAspectRatio(Rational(16, 9))
                    .build(),
            )
        }
    }

    companion object {
        // Atualizado pelo player a cada meio segundo; o PiP
        // automatico so entra com o episodio tocando.
        @Volatile
        var tocandoAgora: Boolean = false

        const val EXTRA_URI = "inkverse_player_uri"
        const val EXTRA_TITULO = "inkverse_player_titulo"
        const val EXTRA_HEADERS = "inkverse_player_headers"
        const val EXTRA_LEGENDAS = "inkverse_player_legendas"
        const val EXTRA_AUDIOS = "inkverse_player_audios"
        const val EXTRA_MPV_ARGS = "inkverse_player_mpv_args"
        const val EXTRA_TIMESTAMPS = "inkverse_player_timestamps"
        const val EXTRA_MIME = "inkverse_player_mime"
        const val EXTRA_ANIME_ID = "inkverse_player_anime_id"
        const val EXTRA_EPISODIO_ID = "inkverse_player_episodio_id"
        const val EXTRA_POSICAO_MS = "inkverse_player_posicao_ms"
        const val EXTRA_FONTE_ID = "inkverse_player_fonte_id"
        const val EXTRA_ANIME_URL = "inkverse_player_anime_url"
        const val EXTRA_ANIME_TITULO = "inkverse_player_anime_titulo"
        const val EXTRA_SERVIDOR = "inkverse_player_servidor"
        const val EXTRA_QUALIDADE = "inkverse_player_qualidade"
        const val EXTRA_ORDEM_CRESCENTE = "inkverse_player_ordem_crescente"
    }
}

/** Episodio em exibicao no player (auditoria 6). */
private data class EstadoEpisodioPlayer(
    val uri: Uri,
    val titulo: String?,
    val headers: Map<String, String>,
    val legendas: List<Pair<String, String>>,
    val audios: List<Pair<String, String>> = emptyList(),
    val mpvArgs: List<Pair<String, String>> = emptyList(),
    val timestamps: List<Triple<Double, Double, String>> =
        emptyList(),
    val episodioId: Long,
    val posicaoInicialMs: Long,
    val servidorPreferido: String?,
    val qualidadePreferida: Int?,
)

@Composable
private fun TelaPlayerInkverse(
    uriInicial: Uri?,
    tituloInicial: String? = null,
    headersIniciais: Map<String, String> = emptyMap(),
    legendasIniciais: List<Pair<String, String>> = emptyList(),
    audiosIniciais: List<Pair<String, String>> = emptyList(),
    mpvArgsIniciais: List<Pair<String, String>> = emptyList(),
    timestampsIniciais: List<Triple<Double, Double, String>> =
        emptyList(),
    animeId: Long = -1L,
    episodioId: Long = -1L,
    posicaoInicialMs: Long = -1L,
    animeUrl: String? = null,
    animeTitulo: String? = null,
    servidorPreferido: String? = null,
    qualidadePreferida: Int? = null,
    ordemCrescente: Boolean = true,
    fonteId: Long = -1L,
    onVoltar: () -> Unit,
) {
    var uriVideo by remember { mutableStateOf(uriInicial) }
    var estado by remember(uriInicial) {
        mutableStateOf(
            uriVideo?.let { uri ->
                EstadoEpisodioPlayer(
                    uri = uri,
                    titulo = tituloInicial,
                    headers = headersIniciais,
                    legendas = legendasIniciais,
                    audios = audiosIniciais,
                    mpvArgs = mpvArgsIniciais,
                    timestamps = timestampsIniciais,
                    episodioId = episodioId,
                    posicaoInicialMs = posicaoInicialMs,
                    servidorPreferido = servidorPreferido,
                    qualidadePreferida = qualidadePreferida,
                )
            },
        )
    }
    val estadoAtual = estado

    // INKVERSE (auditoria 8): se alguma biblioteca nativa do
    // MPV/FFmpeg faltar no APK, mostra erro em portugues em
    // vez de fechar o app ao dar play.
    val motorDisponivel = remember {
        runCatching {
            System.loadLibrary("avcodec")
            System.loadLibrary("mpv")
            System.loadLibrary("player")
            true
        }.getOrDefault(false)
    }
    if (!motorDisponivel) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(Color(0xFF090B12))
                .padding(24.dp),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text(
                text = "O motor de vídeo não carregou neste " +
                    "aparelho. Atualize o INKVERSE para a " +
                    "versão mais recente e tente de novo.",
                color = Color.White,
                style = MaterialTheme.typography.bodyLarge,
            )
            Spacer(Modifier.height(16.dp))
            Button(onClick = onVoltar) {
                Text("Voltar")
            }
        }
        return
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFF090B12)),
    ) {
        if (estadoAtual == null) {
            EscolherVideoInkverse(
                onAssistir = { uri ->
                    // Link/arquivo avulso: sem anime, sem botao de
                    // proximo episodio e sem avanco automatico.
                    estado = EstadoEpisodioPlayer(
                        uri = uri,
                        titulo = null,
                        headers = emptyMap(),
                        legendas = emptyList(),
                        episodioId = -1L,
                        posicaoInicialMs = -1L,
                        servidorPreferido = null,
                        qualidadePreferida = null,
                    )
                },
                onVoltar = onVoltar,
            )
        } else {
            key(estadoAtual.episodioId, estadoAtual.uri.toString()) {
                PlayerInkverse(
                    uri = estadoAtual.uri,
                    titulo = estadoAtual.titulo,
                    headers = estadoAtual.headers,
                    legendas = estadoAtual.legendas,
                    audios = estadoAtual.audios,
                    mpvArgs = estadoAtual.mpvArgs,
                    timestamps = estadoAtual.timestamps,
                    animeId = animeId,
                    episodioId = estadoAtual.episodioId,
                    posicaoInicialMs = estadoAtual.posicaoInicialMs,
                    animeUrl = animeUrl,
                    animeTitulo = animeTitulo,
                    servidorPreferido = estadoAtual.servidorPreferido,
                    qualidadePreferida = estadoAtual.qualidadePreferida,
                    ordemCrescente = ordemCrescente,
                    onTrocarEpisodio = { estado = it },
                    fonteId = fonteId,
                    onVoltar = onVoltar,
                )
            }
        }
    }
}

@Composable
private fun EscolherVideoInkverse(onAssistir: (Uri) -> Unit, onVoltar: () -> Unit) {
    var link by remember { mutableStateOf("") }
    var erroLink by remember { mutableStateOf<String?>(null) }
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
            onValueChange = {
                link = it
                erroLink = null
            },
            label = { Text("Link do vídeo") },
            placeholder = { Text("https://.../video.mp4") },
            singleLine = true,
            modifier = Modifier.fillMaxWidth(),
        )
        erroLink?.let { mensagem ->
            Spacer(Modifier.height(8.dp))
            Text(
                text = mensagem,
                color = Color(0xFFF87171),
                style = MaterialTheme.typography.bodyMedium,
            )
        }
        Spacer(Modifier.height(16.dp))
        Button(
            onClick = {
                val uriLink = validarLinkVideo(link)
                if (uriLink == null) {
                    erroLink = "Link inválido. Cole um link http:// ou " +
                        "https:// direto do vídeo."
                } else {
                    onAssistir(uriLink)
                }
            },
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

// INKVERSE (auditoria 44): marca de queda carregando.
// Gravada com commit antes do loadfile; se o processo
// morrer no carregamento (crash nativo do decoder),
// a proxima abertura le a marca e usa software.
private fun limparMarcaQueda(context: Context) {
    runCatching {
        context.getSharedPreferences("inkverse_player", 0)
            .edit().putBoolean("caiu_carregando", false)
            .commit()
    }
}

/** Superficie do MPV com as opcoes que o AniZen usa. */
private class InkverseMPVView(context: Context) : BaseMPVView(context, null) {
    fun iniciar(motor: MPV) {
        mpv = motor
        // INKVERSE (auditoria 44): nenhuma opcao derruba
        // a abertura do player; opcao invalida so nao
        // vale, igual as do mpv.conf ja faziam.
        fun opcao(chave: String, valor: String) {
            runCatching { motor.setOptionString(chave, valor) }
        }
        val config = PlayerPreferencias.ler(context)
        // INKVERSE (auditoria 47): gpu-next opcional; se o
        // motor nao aceitar, volta pro gpu de sempre.
        val voOk = runCatching {
            setVo(if (config.gpuNext) "gpu-next" else "gpu")
        }.isSuccess
        if (!voOk) runCatching { setVo("gpu") }
        opcao("profile", "fast")
        // INKVERSE (auditoria 38): decodificador manual pelo
        // hwdec do MPV, igual ao AniZen/Aniyomi. Automatico e
        // o auto-copy de antes; hardware direto nao copia a
        // imagem e pode falhar em alguns videos; software
        // (no) decodifica na CPU e gasta mais bateria. Vale
        // na abertura, por isso fica em Configuracoes.
        // INKVERSE (auditoria 44): se a abertura anterior
        // fechou o app carregando (crash nativo do
        // decoder), esta abertura vai de software pra nao
        // repetir o fechamento em loop.
        val caiuCarregando = runCatching {
            context.getSharedPreferences("inkverse_player", 0)
                .getBoolean("caiu_carregando", false)
        }.getOrDefault(false)
        opcao(
            "hwdec",
            if (caiuCarregando) {
                "no"
            } else {
                when (config.decodificador) {
                    "hardware" -> "mediacodec-copy"
                    "hardware_direto" -> "mediacodec"
                    "software" -> "no"
                    else -> "auto-copy"
                }
            },
        )
        opcao("idle", "yes")
        opcao("ytdl", "no")
        opcao("keep-open", "yes")
        // INKVERSE (auditoria 48): cache/preload dos prints.
        opcao(
            "demuxer-max-bytes",
            "${config.cacheMb * 1024 * 1024}",
        )
        opcao(
            "demuxer-max-back-bytes",
            "${config.cacheMb * 1024 * 1024}",
        )
        if (config.preloadSeg > 0) {
            opcao("cache", "yes")
            opcao(
                "demuxer-readahead-secs",
                config.preloadSeg.toString(),
            )
        }
        opcao("alang", config.idiomaAudio)
        opcao("slang", config.idiomaLegenda)
        opcao("speed", config.velocidadePadrao.toString())
        opcao(
            "sub-scale",
            (config.tamanhoLegendaPercento / 100.0).toString(),
        )
        opcao(
            "sub-delay",
            (config.atrasoLegendaMs / 1000.0).toString(),
        )
        // INKVERSE (auditoria 37): aparencia da legenda pelas
        // propriedades do MPV (sub-color, sub-border-size,
        // sub-back-color, sub-font, sub-pos), igual ao
        // AniZen/Aniyomi. "padrao"/100 nao manda nada e o
        // comportamento fica o de antes. Legenda estilizada
        // (ASS) pode manter o estilo proprio dela.
        when (config.corLegenda) {
            "branco" -> opcao("sub-color", "#FFFFFFFF")
            "amarelo" -> opcao("sub-color", "#FFFFFF00")
            "ciano" -> opcao("sub-color", "#FF00E5FF")
            "verde" -> opcao("sub-color", "#FF69F0AE")
            "rosa" -> opcao("sub-color", "#FFFF80AB")
        }
        when (config.bordaLegenda) {
            "sem" -> opcao("sub-border-size", "0")
            "fina" -> opcao("sub-border-size", "1.5")
            "normal" -> opcao("sub-border-size", "3")
            "grossa" -> opcao("sub-border-size", "5")
            else -> Unit
        }
        if (config.bordaLegenda != "padrao") {
            opcao("sub-border-color", "#FF000000")
        }
        when (config.fundoLegenda) {
            "sem" -> opcao("sub-back-color", "#00000000")
            "fundo" -> opcao("sub-back-color", "#99000000")
            else -> Unit
        }
        when (config.fonteLegenda) {
            "sans" -> opcao("sub-font", "sans-serif")
            "serif" -> opcao("sub-font", "serif")
            "mono" -> opcao("sub-font", "monospace")
            else -> Unit
        }
        if (config.posicaoLegenda != 100) {
            opcao(
                "sub-pos",
                config.posicaoLegenda.toString(),
            )
        }
        // Proporcao lembrada: panscan/keepaspect do MPV.
        when (config.proporcaoTela) {
            "preencher" -> {
                opcao("keepaspect", "yes")
                opcao("panscan", "1")
            }
            "esticar" -> {
                opcao("keepaspect", "no")
                opcao("panscan", "0")
            }
            else -> {
                opcao("keepaspect", "yes")
                opcao("panscan", "0")
            }
        }
        // INKVERSE (auditoria 38): filtros de imagem do MPV
        // (brightness/contrast/saturation/gamma, -100 a 100),
        // igual ao AniZen/Aniyomi. Zero nao manda nada e a
        // imagem fica a original do video.
        if (config.brilhoImagem != 0) {
            opcao(
                "brightness",
                config.brilhoImagem.toString(),
            )
        }
        if (config.contrasteImagem != 0) {
            opcao(
                "contrast",
                config.contrasteImagem.toString(),
            )
        }
        if (config.saturacaoImagem != 0) {
            opcao(
                "saturation",
                config.saturacaoImagem.toString(),
            )
        }
        if (config.gamaImagem != 0) {
            opcao("gamma", config.gamaImagem.toString())
        }
        // INKVERSE (auditoria 47): decodificador avancado,
        // audio e legenda dos prints do AniZen/Aniyomi.
        // Cada opcao em runCatching (opcao()): valor que o
        // MPV nao conhece so nao vale, nunca fecha o app.
        if (config.debandar) opcao("deband", "yes")
        if (config.escalaAltaQualidade) {
            opcao("scale", "ewa_lanczossharp")
            opcao("cscale", "ewa_lanczossoft")
        }
        if (config.suavizarMovimento) {
            opcao("video-sync", "display-resample")
            opcao("interpolation", "yes")
        }
        if (config.yuv420p) opcao("vf", "format=yuv420p")
        opcao(
            "audio-pitch-correction",
            if (config.correcaoTom) "yes" else "no",
        )
        when (config.canaisAudio) {
            "estereo" -> opcao("audio-channels", "stereo")
            "mono" -> opcao("audio-channels", "mono")
            "51" -> opcao("audio-channels", "5.1")
            else -> Unit
        }
        if (config.boostAudio > 0) {
            opcao("volume-max", "250")
            opcao("volume", (100 + config.boostAudio).toString())
        }
        if (config.legendaBarrasPretas) {
            opcao("sub-use-margins", "yes")
            opcao("sub-ass-force-margins", "yes")
        }
        opcao(
            "sub-font-provider",
            if (config.legendaFontesSistema) "fontconfig" else "none",
        )
        // Filtro de linhas da legenda: palavras do usuario
        // escapadas uma a uma; regex invalida so nao vale.
        val bloqueadas = config.legendaBloqueadas.lines()
            .map { it.trim() }.filter { it.isNotEmpty() }
        val permitidas = config.legendaPermitidas.lines()
            .map { it.trim() }.filter { it.isNotEmpty() }
        if (bloqueadas.isNotEmpty() || permitidas.isNotEmpty()) {
            fun escapar(palavra: String): String {
                return palavra.map { letra ->
                    if (letra.isLetterOrDigit() || letra == ' ') {
                        letra.toString()
                    } else {
                        "\\" + letra
                    }
                }.joinToString("")
            }
            val filtro = when {
                bloqueadas.isNotEmpty() && permitidas.isNotEmpty() ->
                    "^(?!.*(" +
                        bloqueadas.joinToString("|") { escapar(it) } +
                        ")).*(" +
                        permitidas.joinToString("|") { escapar(it) } +
                        ").*$"
                bloqueadas.isNotEmpty() ->
                    "^(?!.*(" +
                        bloqueadas.joinToString("|") { escapar(it) } +
                        ")).*$"
                else ->
                    "^.*(" +
                        permitidas.joinToString("|") { escapar(it) } +
                        ").*$"
            }
            runCatching { opcao("sub-filter-regex", filtro) }
        }
        opcao(
            "sub-auto",
            if (config.legendaAutomatica) "fuzzy" else "no",
        )
        opcao("vd-lavc-film-grain", "cpu")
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
            opcao("tls-verify", "yes")
            opcao("tls-ca-file", certificado.path)
        }
        // INKVERSE (auditoria 42): opcoes do editor mpv.conf
        // por ultimo, depois dos padroes do app, pra poder
        // sobrescrever. Cada uma em runCatching: opcao que o
        // MPV nao conhece ou com valor invalido nao derruba
        // o player, so nao vale. O texto ja vem validado de
        // PlayerPreferencias.ler (invalido vira vazio).
        for (itemConf in MpvConf.analisar(config.mpvConf).opcoes) {
            opcao(itemConf.chave, itemConf.valor)
        }
        // INKVERSE (auditoria 66): Anime4K interno por
        // ultimo, depois dos padroes e do mpv.conf do
        // usuario (que continua sem poder mandar
        // glsl-shader). Desligado nao manda nada e a
        // abertura fica a de antes. A escala de alta
        // qualidade acompanha, igual ao preset oficial.
        if (config.anime4k != "desligado") {
            opcao("scale", "ewa_lanczossharp")
            opcao("cscale", "ewa_lanczossoft")
            Anime4k.aplicar(motor, context, config.anime4k)
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun PlayerInkverse(
    uri: Uri,
    titulo: String? = null,
    headers: Map<String, String> = emptyMap(),
    legendas: List<Pair<String, String>> = emptyList(),
    audios: List<Pair<String, String>> = emptyList(),
    mpvArgs: List<Pair<String, String>> = emptyList(),
    timestamps: List<Triple<Double, Double, String>> =
        emptyList(),
    animeId: Long = -1L,
    episodioId: Long = -1L,
    posicaoInicialMs: Long = -1L,
    animeUrl: String? = null,
    animeTitulo: String? = null,
    servidorPreferido: String? = null,
    qualidadePreferida: Int? = null,
    ordemCrescente: Boolean = true,
    onTrocarEpisodio: (EstadoEpisodioPlayer) -> Unit = {},
    fonteId: Long = -1L,
    onVoltar: () -> Unit,
) {
    val context = LocalContext.current
    val activity = remember(context) { context.encontrarActivity() }
    val configPlayer = remember { PlayerPreferencias.ler(context) }
    val textoSegurar = remember(configPlayer) {
        val valor = configPlayer.velocidadeSegurar
        if (valor % 1f == 0f) {
            valor.toInt().toString() + "x"
        } else {
            valor.toString().replace(".", ",") + "x"
        }
    }

    var pausado by remember { mutableStateOf(true) }
    var carregando by remember { mutableStateOf(true) }
    // INKVERSE (auditoria 21): texto do que o player esta
    // preparando antes de tocar (servidor local da fonte).
    var preparando by remember { mutableStateOf<String?>(null) }
    val servidorLocalHolder = remember {
        arrayOfNulls<HttpServer>(1)
    }
    // INKVERSE (auditoria 22): hash do torrent em exibicao, pra
    // remover do motor ao sair do player.
    val hashTorrentHolder = remember { arrayOfNulls<String>(1) }
    var posicaoMs by remember { mutableLongStateOf(0L) }
    var duracaoMs by remember { mutableLongStateOf(0L) }
    var velocidade by remember {
        mutableFloatStateOf(configPlayer.velocidadePadrao)
    }
    var controlesVisiveis by remember { mutableStateOf(true) }
    // INKVERSE (auditoria 44): se a abertura anterior
    // fechou o app carregando, avisa que esta vai de
    // software pra nao repetir o fechamento.
    var aviso by remember {
        mutableStateOf<String?>(
            if (runCatching {
                    context.getSharedPreferences(
                        "inkverse_player",
                        0,
                    ).getBoolean("caiu_carregando", false)
                }.getOrDefault(false)
            ) {
                "O vídeo anterior fechou o app; tocando " +
                    "com decodificação por software"
            } else {
                null
            },
        )
    }
    var erroPlayer by remember { mutableStateOf<String?>(null) }
    var arrastandoBarra by remember { mutableStateOf(false) }
    var posicaoArrasto by remember { mutableFloatStateOf(0f) }
    // INKVERSE (auditoria 65): miniatura do quadro ao
    // arrastar a barra. caminhoPrevia so entra quando
    // o video da pra prever (fora torrent, servidor
    // local e DASH); sem ele, a previa e so o tempo.
    var caminhoPrevia by remember(uri) {
        mutableStateOf<String?>(null)
    }
    var miniaturaArrasto by remember(uri) {
        mutableStateOf<ImageBitmap?>(null)
    }
    val extratorMiniatura = remember(uri) {
        MiniaturaArrasto()
    }
    DisposableEffect(extratorMiniatura) {
        onDispose {
            Thread { extratorMiniatura.liberar() }
                .apply { isDaemon = true }.start()
        }
    }
    var ultimaInteracao by remember { mutableLongStateOf(System.currentTimeMillis()) }
    var destruido by remember { mutableStateOf(false) }
    var menuFaixasAberto by remember { mutableStateOf(false) }
    var menuEpisodiosAberto by remember { mutableStateOf(false) }
    // INKVERSE (auditoria 37): folha Mais opcoes, proporcao
    // atual e temporizador pra dormir.
    var menuMaisAberto by remember { mutableStateOf(false) }
    // INKVERSE (auditoria 46): zoom do pinch-to-zoom.
    var zoomVideo by remember { mutableFloatStateOf(1f) }
    var fillerPuladoIndice by remember { mutableStateOf(-1) }
    var proporcaoTela by remember {
        mutableStateOf(configPlayer.proporcaoTela)
    }
    // INKVERSE (auditoria 66): modo Anime4K atual,
    // trocavel na hora em Mais opcoes sem reiniciar
    // o episodio.
    var modoAnime4k by remember {
        mutableStateOf(configPlayer.anime4k)
    }
    // INKVERSE (auditoria 67): Chromecast. castAtivo
    // ligado = o episodio toca na TV e os controles
    // daqui (play, pausa, pulo, barra) mandam nela;
    // o MPV fica pausado no celular. Ao desconectar,
    // o episodio volta pro celular na mesma posicao.
    var castAtivo by remember { mutableStateOf(false) }
    var castNome by remember { mutableStateOf<String?>(null) }
    val manterCastHolder = remember { booleanArrayOf(false) }
    val controladorCast = remember {
        ControladorChromecast(context)
    }
    DisposableEffect(controladorCast) {
        onDispose { controladorCast.liberar() }
    }
    var dormirAteMs by remember { mutableStateOf<Long?>(null) }
    var dormirFimEpisodio by remember { mutableStateOf(false) }
    var dormirRestanteSeg by remember { mutableLongStateOf(0L) }
    // INKVERSE (auditoria 38): capitulos do episodio e a
    // folha deles. Lista vazia = sem botao de capitulos.
    var menuCapitulosAberto by remember { mutableStateOf(false) }
    var capitulos by remember {
        mutableStateOf<List<CapituloPlayer>>(emptyList())
    }
    // INKVERSE (auditoria 41): intervalos da AniSkip do
    // episodio e a guarda da busca unica (episodio + numero
    // + duracao arredondada). Lista vazia = sem AniSkip, o
    // botao usa capitulo ou avanco configurado.
    var intervalosAniSkip by remember {
        mutableStateOf<List<IntervaloAniSkip>>(emptyList())
    }
    val buscasAniSkip = remember { mutableSetOf<String>() }
    var rotacaoLivre by remember {
        mutableStateOf(configPlayer.orientacao == "livre")
    }
    var videoDesligado by remember { mutableStateOf(false) }
    var controlesTravados by remember { mutableStateOf(false) }
    var mostrarDesbloquear by remember { mutableStateOf(false) }
    var faixasAudio by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }
    var faixasLegenda by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }
    var legendaDesligada by remember { mutableStateOf(false) }
    var emPip by remember { mutableStateOf(false) }
    var estavaTocandoAntesDeParar by remember { mutableStateOf(false) }
    var retomarAoGanharFoco by remember { mutableStateOf(false) }
    var episodiosLista by remember {
        mutableStateOf<List<EpisodioSalvo>>(emptyList())
    }
    var trocandoEpisodio by remember { mutableStateOf(false) }
    var erroTroca by remember { mutableStateOf<String?>(null) }
    var contagemProximo by remember { mutableStateOf<Int?>(null) }
    // INKVERSE (auditoria 45): pulo pedido enquanto o
    // episodio ainda carrega (toque duplo no inicio).
    // O seek do MPV antes da duracao conhecida se perde,
    // entao o pulo fica guardado e vale assim que a
    // duracao chega, no ciclo de estado abaixo.
    var puloPendenteSeg by remember { mutableStateOf(0) }
    var avancoCancelado by remember { mutableStateOf(false) }
    // Pacote 35: indicador do modo anonimo no topo do player.
    var modoAnonimo by remember { mutableStateOf(modoAnonimoAtivo(context)) }
    val escopoTroca = rememberCoroutineScope()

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
        if (destruido) return
        if (castAtivo) {
            // INKVERSE (auditoria 67): transmitindo, a
            // posicao e a da TV, nao a do MPV pausado.
            runCatching {
                salvarPosicaoValores(
                    context,
                    uri,
                    posicaoMs,
                    duracaoMs,
                    animeId,
                    episodioId,
                )
            }
        } else {
            runCatching {
                salvarPosicao(context, uri, motor, animeId, episodioId)
            }
        }
    }

    fun mostrarControles() {
        controlesVisiveis = true
        ultimaInteracao = System.currentTimeMillis()
    }

    // INKVERSE (auditoria 67): comecar a transmitir o
    // episodio atual pra TV conectada, na posicao em
    // que ele esta no celular. Formato que a TV nao
    // toca (torrent, servidor local, DASH, link
    // protegido, arquivo baixado) avisa em portugues
    // e desconecta, sem quebrar o player.
    fun iniciarTransmissao(nome: String?) {
        if (destruido || castAtivo) return
        val motivo = motivoNaoTransmite(uri.toString(), headers)
        if (motivo != null) {
            aviso = motivo
            mostrarControles()
            controladorCast.encerrarSessao()
            return
        }
        val estavaTocando = !pausado
        runCatching { motor.setPropertyBoolean("pause", true) }
        aviso = "Mandando pra TV..."
        mostrarControles()
        controladorCast.transmitir(
            url = uri.toString(),
            titulo = animeTitulo?.takeIf { it.isNotBlank() }
                ?: titulo,
            subtitulo = titulo?.takeIf {
                it.isNotBlank() && it != animeTitulo
            },
            legendas = legendas,
            posicaoMs = posicaoMs,
        ) { ok, erro ->
            if (destruido) return@transmitir
            if (ok) {
                castAtivo = true
                castNome = nome ?: controladorCast.nomeAparelho()
                pausado = false
                PlayerActivity.tocandoAgora = true
                aviso = "Transmitindo pra " +
                    (castNome ?: "TV")
            } else {
                aviso = erro
                if (estavaTocando) {
                    runCatching {
                        motor.setPropertyBoolean("pause", false)
                    }
                }
            }
            mostrarControles()
        }
    }

    // Desconectou da TV: salva a posicao dela e o
    // episodio volta pro celular no mesmo ponto.
    fun encerrarTransmissaoLocal() {
        if (!castAtivo) return
        salvar()
        castAtivo = false
        castNome = null
        if (!destruido) {
            runCatching {
                motor.setPropertyDouble(
                    "time-pos",
                    posicaoMs / 1000.0,
                )
                if (!pausado) {
                    motor.setPropertyBoolean("pause", false)
                }
            }
        }
        aviso = "Transmissão encerrada; voltou pro celular"
        mostrarControles()
    }

    // Buscar pra um tempo em segundos, na TV ou no
    // celular, conforme onde o episodio esta tocando.
    fun buscarParaSegundos(segundos: Double) {
        if (castAtivo) {
            controladorCast.buscar((segundos * 1000).toLong())
        } else {
            runCatching {
                motor.setPropertyDouble("time-pos", segundos)
            }
        }
    }

    // Os retornos do Cast leem o estado atual da
    // tela, entao sao renovados a cada recomposicao.
    SideEffect {
        controladorCast.onSessao = { conectado, nome ->
            if (conectado) {
                iniciarTransmissao(nome)
            } else {
                encerrarTransmissaoLocal()
            }
        }
        controladorCast.onErro = { mensagem ->
            if (!destruido) {
                if (castAtivo) {
                    encerrarTransmissaoLocal()
                }
                aviso = mensagem
                mostrarControles()
            }
        }
    }

    // Trocar de episodio com a TV conectada: a sessao
    // continua e o episodio novo ja vai pra TV.
    LaunchedEffect(controladorCast) {
        if (controladorCast.conectado()) {
            iniciarTransmissao(controladorCast.nomeAparelho())
        }
    }

    // Proximo/anterior (auditoria 6): a lista vem do banco de
    // anime, na ordem exibida nos detalhes. Sem anime/fonte
    // (link ou arquivo avulso) a lista fica vazia e nao ha botao
    // nem avanco automatico.
    LaunchedEffect(animeId, fonteId) {
        // INKVERSE (auditoria 45): banco e ordenacao fora da
        // thread principal, pra abertura nao travar os toques.
        episodiosLista = withContext(Dispatchers.IO) {
            if (animeId >= 0 && fonteId >= 0) {
                val salvos: List<EpisodioSalvo> = runCatching {
                    AnimeBanco.episodiosSalvos(context, animeId)
                        .values.toList()
                }.getOrDefault(emptyList())
                val ordenados: List<EpisodioSalvo> = salvos.sortedWith(
                    compareBy<EpisodioSalvo> { it.numero }
                        .thenBy { it.nome.lowercase() },
                )
                if (ordemCrescente) ordenados else ordenados.reversed()
            } else {
                emptyList()
            }
        }
    }
    val indiceAtual = episodiosLista.indexOfFirst { it.id == episodioId }
    val episodioAnterior: EpisodioSalvo? =
        if (indiceAtual > 0) episodiosLista[indiceAtual - 1] else null
    val proximoEpisodio: EpisodioSalvo? =
        if (indiceAtual >= 0 && indiceAtual < episodiosLista.lastIndex) {
            episodiosLista[indiceAtual + 1]
        } else {
            null
        }

    // INKVERSE (auditoria 41): busca AniSkip uma vez por
    // episodio, quando a duracao e conhecida. Numero vem da
    // lista de episodios (inteiro) ou, sem ele, do titulo do
    // episodio; fracionario fica sem AniSkip. Desligado nas
    // configuracoes ou com o modo anonimo ligado, nada sai
    // do aparelho. Qualquer falha vira lista vazia, sem erro
    // na tela, e a guarda impede repetir a busca em loop.
    val episodioAtualAniSkip = episodiosLista.firstOrNull {
        it.id == episodioId
    }
    val numeroAniSkip: Int? = remember(
        episodiosLista,
        episodioId,
        titulo,
    ) {
        // INKVERSE (auditoria 45): numero lembrado, sem
        // compilar regex a cada recomposicao do player.
        when {
            episodioAtualAniSkip == null ->
                AniSkip.numeroDoTitulo(titulo)
            episodioAtualAniSkip.numero > 0 &&
                episodioAtualAniSkip.numero % 1.0 == 0.0 ->
                episodioAtualAniSkip.numero.toInt()
            episodioAtualAniSkip.numero > 0 -> null
            else -> AniSkip.numeroDoTitulo(titulo)
        }
    }
    val duracaoAniSkipSeg = duracaoMs / 1000.0
    LaunchedEffect(
        episodioId,
        numeroAniSkip,
        duracaoMs > 0,
        modoAnonimo,
    ) {
        if (modoAnonimo) {
            intervalosAniSkip = emptyList()
            return@LaunchedEffect
        }
        val numero = numeroAniSkip
        if (numero == null) {
            intervalosAniSkip = emptyList()
            return@LaunchedEffect
        }
        if (!configPlayer.aniSkip) return@LaunchedEffect
        if (animeTitulo.isNullOrBlank() || duracaoAniSkipSeg <= 0) {
            return@LaunchedEffect
        }
        val chave = episodioId.toString() + "|" + numero + "|" +
            AniSkip.duracaoArredondada(duracaoAniSkipSeg)
        if (!buscasAniSkip.add(chave)) return@LaunchedEffect
        intervalosAniSkip = emptyList()
        // INKVERSE (auditoria 44): falha da busca vira
        // lista vazia, nunca fecha o app.
        intervalosAniSkip = try {
            withContext(Dispatchers.IO) {
                AniSkip.buscar(
                    context = context,
                    tituloAnime = animeTitulo,
                    numeroEpisodio = numero,
                    duracaoSeg = duracaoAniSkipSeg,
                )
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (e: Throwable) {
            emptyList()
        }
    }

    // INKVERSE (auditoria 65): quadro da miniatura ao
    // arrastar. Um pedido por balde de tempo (no
    // maximo uns 120 quadros por episodio), com respiro
    // de 120ms e descarte do pedido velho dentro do
    // extrator: arrastar rapido nao trava a tela nem o
    // episodio tocando. Falha vira so o tempo na previa.
    val tempoArrastoMs = if (arrastandoBarra) {
        (posicaoArrasto * duracaoMs).toLong()
    } else {
        -1L
    }
    val baldeMiniatura = if (tempoArrastoMs >= 0 &&
        duracaoMs > 0
    ) {
        tempoArrastoMs / maxOf(2_000L, duracaoMs / 120)
    } else {
        -1L
    }
    LaunchedEffect(arrastandoBarra, baldeMiniatura, caminhoPrevia) {
        val caminho = caminhoPrevia
        if (!arrastandoBarra || caminho == null ||
            !configPlayer.miniaturaArrasto ||
            baldeMiniatura < 0
        ) {
            return@LaunchedEffect
        }
        val pedido = extratorMiniatura.novoPedido()
        delay(120)
        val tempoPedido = tempoArrastoMs
        val quadro = withContext(Dispatchers.IO) {
            extratorMiniatura.quadro(
                caminho,
                headers,
                tempoPedido,
                pedido,
            )
        }
        if (arrastandoBarra && quadro != null) {
            miniaturaArrasto = quadro.asImageBitmap()
        }
    }

    // Troca pra qualquer episodio da lista (vizinho ou escolhido
    // na folha de episodios), lembrando servidor/qualidade.
    fun trocarParaEpisodio(vizinho: EpisodioSalvo) {
        val urlAnime = animeUrl
        if (urlAnime.isNullOrBlank() || trocandoEpisodio ||
            vizinho.id == episodioId
        ) {
            return
        }
        contagemProximo = null
        trocandoEpisodio = true
        erroTroca = null
        mostrarControles()
        // Posicao/assistido do episodio atual ficam salvos antes
        // de sair dele (o dispose do player antigo salva de novo).
        // INKVERSE (auditoria 67): trocando de episodio a
        // sessao da TV continua; so sair do player encerra.
        manterCastHolder[0] = castAtivo
        salvar()
        escopoTroca.launch {
            try {
                val escolhido = resolverEpisodioVizinho(
                    context = context,
                    fonteId = fonteId,
                    animeUrl = urlAnime,
                    animeTitulo = animeTitulo.orEmpty(),
                    episodio = vizinho,
                    servidorPreferido = servidorPreferido,
                    qualidadePreferida = qualidadePreferida
                        ?: configPlayer.qualidadePreferidaPadrao
                            .takeIf { it > 0 },
                )
                if (escolhido == null) {
                    erroTroca = "Nenhum servidor devolveu vídeo pra " +
                        vizinho.nome.ifBlank { "este episódio" } +
                        ". Volte e escolha o servidor manualmente " +
                        "nos detalhes do anime."
                } else {
                    onTrocarEpisodio(
                        EstadoEpisodioPlayer(
                            uri = escolhido.video.videoUrl.trim().toUri(),
                            titulo = listOfNotNull(
                                animeTitulo?.takeIf { it.isNotBlank() },
                                vizinho.nome.takeIf { it.isNotBlank() },
                            ).joinToString(" - "),
                            headers = escolhido.headers,
                            legendas = escolhido.video.subtitleTracks.map {
                                it.url to it.lang
                            },
                            audios = escolhido.video.audioTracks.map {
                                it.url to it.lang
                            },
                            mpvArgs = escolhido.video.mpvArgs,
                            timestamps =
                            escolhido.video.timestamps.map {
                                Triple(it.start, it.end, it.type.name)
                            },
                            episodioId = vizinho.id,
                            posicaoInicialMs = vizinho.posicaoMs,
                            servidorPreferido = escolhido.servidor,
                            qualidadePreferida =
                            qualidadeDoVideo(escolhido.video)
                                ?: qualidadePreferida,
                        ),
                    )
                }
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                erroTroca = "Não consegui abrir " +
                    vizinho.nome.ifBlank { "este episódio" } + ". " +
                    mensagemErroFonte(e) +
                    "\nVolte e escolha o servidor manualmente " +
                    "nos detalhes do anime."
            } finally {
                trocandoEpisodio = false
            }
        }
    }

    fun trocarEpisodio(direcao: Int) {
        val vizinho = if (direcao > 0) proximoEpisodio else episodioAnterior
        if (vizinho != null) trocarParaEpisodio(vizinho)
    }

    // Paisagem + tela cheia, igual aos outros apps de anime.
    DisposableEffect(activity) {
        val orientacaoAnterior = activity?.requestedOrientation
        activity?.requestedOrientation = when (configPlayer.orientacao) {
            "livre" -> ActivityInfo.SCREEN_ORIENTATION_SENSOR
            "retrato" -> ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT
            else -> ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
        }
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
        // INKVERSE (auditoria 21): fonte da lib 17 pode devolver
        // URL com placeholder http://localhost:1, que so toca com
        // o servidor HTTP local dela no ar. Igual ao AniZen: o
        // player pede createHttpServer() pra fonte, sobe numa
        // porta livre, troca o placeholder e toca; ao sair, o
        // DisposableEffect abaixo encerra o servidor.
        var uriEfetiva = uri
        var legendasEfetivas = legendas
        var audiosEfetivos = audios
        val precisaLocal = usaPlaceholderLocal(uri.toString()) ||
            legendas.any { usaPlaceholderLocal(it.first) } ||
            audios.any { usaPlaceholderLocal(it.first) }
        if (precisaLocal) {
            preparando = "Abrindo o servidor local da fonte..."
            val porta = try {
                withContext(Dispatchers.IO) {
                    if (AnimeFontes.fonte(fonteId) == null) {
                        AnimeFontes.carregar(context)
                    }
                    val fonteHttp = AnimeFontes.fonte(fonteId)
                        ?.fonte as? AnimeHttpSource
                        ?: throw IllegalStateException("sem fonte")
                    val servidor = fonteHttp.createHttpServer()
                        ?: throw IllegalStateException("sem servidor")
                    servidor.start()
                    val portaReal = servidor.listeningPort
                    if (portaReal <= 0) {
                        runCatching { servidor.stop() }
                        throw IllegalStateException("sem porta")
                    }
                    servidorLocalHolder[0] = servidor
                    portaReal
                }
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                preparando = null
                erroPlayer = "Não consegui abrir o servidor local " +
                    "desta fonte. Volte e tente outro servidor."
                return@LaunchedEffect
            }
            uriEfetiva = trocarPlaceholderLocal(uri.toString(), porta)
                .toUri()
            legendasEfetivas = legendas.map { (urlLegenda, lang) ->
                trocarPlaceholderLocal(urlLegenda, porta) to lang
            }
            audiosEfetivos = audios.map { (urlAudio, lang) ->
                trocarPlaceholderLocal(urlAudio, porta) to lang
            }
            preparando = null
        }
        // INKVERSE (auditoria 22): magnet/.torrent toca em
        // streaming pelo motor TorrServer embutido, igual ao
        // AniZen: ele baixa os pedacos e serve por HTTP local
        // pro MPV, sem baixar o arquivo inteiro antes.
        val urlEfetivaTexto = uriEfetiva.toString()
        val ehTorrent = urlEfetivaTexto.startsWith(
            "magnet:",
            ignoreCase = true,
        ) || urlEfetivaTexto.substringBefore("?")
            .endsWith(".torrent", ignoreCase = true)
        if (ehTorrent) {
            preparando = "Conectando ao torrent... procurando " +
                "fontes (peers), pode demorar um pouco."
            try {
                val stream = withContext(Dispatchers.IO) {
                    TorrentServerApi.registrarContexto(context)
                    TorrentServerApi.prepararStream(
                        urlEfetivaTexto,
                        titulo.orEmpty(),
                    )
                }
                hashTorrentHolder[0] = stream.hash
                uriEfetiva = stream.url.toUri()
                preparando = "Torrent conectado. Carregando o vídeo..."
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                preparando = null
                erroPlayer = "Não consegui conectar neste torrent. " +
                    "Ele pode estar sem fontes (peers) agora. " +
                    "Tente de novo mais tarde ou escolha outro servidor."
                return@LaunchedEffect
            }
        }
        // INKVERSE (auditoria 45): resolver o caminho,
        // gravar a marca de queda (commit em disco) e mandar
        // o loadfile fora da thread principal. Antes isso
        // rodava na thread da tela e travava os toques e os
        // gestos bem no inicio da reproducao (lag relatado).
        // Resultado: 0 tocando, 1 sem caminho, 2 nao abriu.
        val resultadoAbertura = withContext(Dispatchers.IO) {
            val caminho = resolverCaminho(context, uriEfetiva)
                ?: return@withContext 1
            if (configPlayer.miniaturaArrasto &&
                MiniaturaArrasto.podePrever(caminho)
            ) {
                caminhoPrevia = caminho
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
            legendasEfetivas.forEach { (urlLegenda, _) ->
                opcoes += "sub-files-append" to urlLegenda
            }
            // INKVERSE (auditoria 52): audio externo separado
            // da fonte (sem isso o episodio tocava sem som) e
            // opcoes do MPV que a propria fonte pede
            // (mpvArgs), passadas pelo mesmo validador do
            // editor mpv.conf: chave que carrega codigo ou
            // arquivo, ou quebra o player, e recusada.
            audiosEfetivos.forEach { (urlAudio, _) ->
                if (urlAudio.isNotBlank()) {
                    opcoes += "audio-files-append" to urlAudio
                }
            }
            val textoMpvArgs = mpvArgs
                .filter { (chave, valor) ->
                    chave.isNotBlank() &&
                        !valor.contains("\n")
                }
                .joinToString("\n") { (chave, valor) ->
                    if (valor.isBlank()) {
                        chave
                    } else {
                        chave + "=" + valor
                    }
                }
            if (textoMpvArgs.isNotBlank()) {
                MpvConf.analisar(textoMpvArgs).opcoes
                    .forEach { opcaoFonte ->
                        opcoes += opcaoFonte.chave to
                            opcaoFonte.valor
                    }
            }
            // INKVERSE (auditoria 44): marca a abertura antes
            // de tocar, gravando na hora (commit). Se o
            // processo morrer carregando, a proxima abertura
            // usa software. A marca sai quando a duracao
            // chega, no erro de 30s e ao sair normal.
            runCatching {
                context.getSharedPreferences("inkverse_player", 0)
                    .edit().putBoolean("caiu_carregando", true)
                    .commit()
            }
            if (destruido) return@withContext 0
            val abriu = runCatching {
                motor.command(
                    "loadfile",
                    caminho,
                    "replace",
                    "0",
                    formatarOpcoes(opcoes),
                )
                // INKVERSE (auditoria 67): transmitindo
                // pra TV, o MPV do celular fica pausado.
                motor.setPropertyBoolean("pause", castAtivo)
            }.isSuccess
            if (!abriu) {
                limparMarcaQueda(context)
                return@withContext 2
            }
            runCatching {
                motor.setPropertyDouble("speed", velocidade.toDouble())
            }
            0
        }
        if (resultadoAbertura == 1) {
            erroPlayer = "Não consegui abrir este vídeo. " +
                "Volte e tente outro servidor ou qualidade."
            return@LaunchedEffect
        }
        if (resultadoAbertura == 2) {
            erroPlayer = "Não consegui tocar este vídeo. " +
                "Volte e tente outro servidor ou qualidade."
            return@LaunchedEffect
        }
    }

    DisposableEffect(motor) {
        onDispose {
            salvar()
            // INKVERSE (auditoria 67): sair do player
            // encerra a transmissao; trocar de episodio
            // mantem a sessao da TV.
            if (castAtivo && !manterCastHolder[0]) {
                controladorCast.encerrarSessao()
            }
            limparMarcaQueda(context)
            PlayerActivity.tocandoAgora = false
            // Depois daqui ninguem le o MPV: polling, gestos e
            // foco de audio checam esta flag antes de tocar nele.
            destruido = true
            // INKVERSE (auditoria 21): encerra o servidor local
            // da fonte junto com o player.
            runCatching { servidorLocalHolder[0]?.stop() }
            servidorLocalHolder[0] = null
            // INKVERSE (auditoria 22): tira o torrent do motor
            // ao sair, pra nao continuar baixando em segundo plano.
            val hashTorrent = hashTorrentHolder[0]
            hashTorrentHolder[0] = null
            if (!hashTorrent.isNullOrBlank()) {
                Thread {
                    TorrentServerApi.removerTorrent(hashTorrent)
                }.apply { isDaemon = true }.start()
            }
            runCatching { motor.command("stop") }
            runCatching { motor.nativeDestroy() }
            runCatching { motor.destroySession() }
        }
    }

    // Foco de audio basico: outro app tocando pausa aqui e,
    // quando o foco volta, retoma se estava tocando.
    val gerenteAudio = remember(context) {
        context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager
    }
    val pedidoFoco = remember(uri) {
        AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN)
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_MOVIE)
                    .build(),
            )
            .setOnAudioFocusChangeListener(
                { mudanca ->
                    if (!destruido) {
                        runCatching {
                            when (mudanca) {
                                AudioManager.AUDIOFOCUS_LOSS -> {
                                    retomarAoGanharFoco = false
                                    motor.setPropertyBoolean("pause", true)
                                }
                                AudioManager.AUDIOFOCUS_LOSS_TRANSIENT,
                                AudioManager.AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK,
                                -> {
                                    if (motor.getPropertyBoolean("pause") == false) {
                                        retomarAoGanharFoco = true
                                        motor.setPropertyBoolean("pause", true)
                                    }
                                }
                                AudioManager.AUDIOFOCUS_GAIN -> {
                                    if (retomarAoGanharFoco) {
                                        retomarAoGanharFoco = false
                                        motor.setPropertyBoolean("pause", false)
                                    }
                                }
                            }
                        }
                    }
                },
                Handler(Looper.getMainLooper()),
            )
            .build()
    }
    DisposableEffect(pedidoFoco) {
        runCatching { gerenteAudio?.requestAudioFocus(pedidoFoco) }
        onDispose {
            runCatching { gerenteAudio?.abandonAudioFocusRequest(pedidoFoco) }
        }
    }

    // Saiu do app (sem PiP): pausa e salva. Voltou: retoma se
    // estava tocando. Em PiP o ON_STOP nao dispara.
    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {
        estavaTocandoAntesDeParar = !destruido && !castAtivo &&
            runCatching {
                motor.getPropertyBoolean("pause") == false
            }.getOrDefault(false)
        salvar()
        // INKVERSE (auditoria 67): transmitindo, sair
        // do app nao pausa a TV; so o celular pausa.
        if (!destruido && !castAtivo) {
            runCatching { motor.setPropertyBoolean("pause", true) }
        }
    }
    LifecycleEventEffect(Lifecycle.Event.ON_START) {
        if (estavaTocandoAntesDeParar && !destruido) {
            estavaTocandoAntesDeParar = false
            runCatching { motor.setPropertyBoolean("pause", false) }
        }
    }

    // Estado do motor + salvamento periodico (historico/continuar).
    // Protegido: para na flag de destruido e nenhuma leitura do
    // MPV derruba a tela se o motor ja tiver sido encerrado.
    // INKVERSE (auditoria 45): a leitura das propriedades do
    // MPV (duracao, posicao, pausa, cache, fim e capitulos)
    // roda fora da thread principal. getProperty pode esperar
    // o nucleo do MPV bem na abertura do stream, e na thread
    // da tela isso virava lag e toque sem resposta no inicio.
    // So o resultado volta pra thread principal e atualiza a
    // tela, com a mesma logica de antes.
    LaunchedEffect(motor) {
        var ciclosSalvando = 0
        var ciclosSemDuracao = 0
        // Comeca no limite pra ler os capitulos ja no
        // primeiro ciclo com duracao (auditoria 38).
        var ciclosCapitulos = 10
        var marcaQuedaLimpa = false
        while (!destruido) {
            delay(500)
            if (destruido) break
            // INKVERSE (auditoria 67): transmitindo, o
            // estado (posicao, duracao, pausa, fim) vem
            // da TV e o resto do ciclo fica igual,
            // inclusive salvar historico e avancar.
            val leitura = if (castAtivo) {
                LeituraMotorPlayer(
                    duracaoSeg = controladorCast.duracaoMs() / 1000.0,
                    posicaoSeg = controladorCast.posicaoMs() / 1000.0,
                    pausado = controladorCast.pausado(),
                    pausadoCache = false,
                    terminou = controladorCast.terminou(),
                    capitulosLidos = null,
                )
            } else {
                withContext(Dispatchers.IO) {
                    if (destruido) {
                        null
                    } else {
                        runCatching {
                            val duracaoLida =
                                motor.getPropertyDouble("duration") ?: 0.0
                            val precisaCapitulos = capitulos.isEmpty() &&
                                duracaoLida > 0 && ciclosCapitulos + 1 >= 10
                            LeituraMotorPlayer(
                                duracaoSeg = duracaoLida,
                                posicaoSeg = motor.getPropertyDouble("time-pos")
                                    ?: 0.0,
                                pausado = motor.getPropertyBoolean("pause")
                                    ?: true,
                                pausadoCache = motor.getPropertyBoolean(
                                    "paused-for-cache",
                                ) ?: false,
                                terminou = motor.getPropertyBoolean(
                                    "eof-reached",
                                ) == true,
                                capitulosLidos = if (precisaCapitulos) {
                                    lerCapitulos(motor)
                                } else {
                                    null
                                },
                            )
                        }.getOrNull()
                    }
                }
            } ?: continue
            runCatching {
                duracaoMs = (leitura.duracaoSeg * 1000).toLong()
                if (!arrastandoBarra) {
                    posicaoMs = (leitura.posicaoSeg * 1000).toLong()
                }
                pausado = leitura.pausado
                PlayerActivity.tocandoAgora = !pausado
                emPip = activity?.isInPictureInPictureMode == true
                modoAnonimo = modoAnonimoAtivo(context)
                if (duracaoMs > 0) {
                    ciclosSemDuracao = 0
                    if (!marcaQuedaLimpa) {
                        marcaQuedaLimpa = true
                        limparMarcaQueda(context)
                    }
                    if (preparando != null) preparando = null
                    // Demorou, mas abriu: o erro dos 30s sai da tela.
                    if (erroPlayer != null) erroPlayer = null
                    // INKVERSE (auditoria 45): pulo pedido
                    // enquanto carregava vale agora que a
                    // duracao chegou (toque duplo no inicio).
                    if (!castAtivo && puloPendenteSeg != 0) {
                        val pulo = puloPendenteSeg
                        puloPendenteSeg = 0
                        runCatching {
                            motor.command(
                                "seek",
                                pulo.toString(),
                                "relative",
                            )
                        }
                    }
                } else if (!castAtivo && preparando == null &&
                    ++ciclosSemDuracao > 60 && erroPlayer == null
                ) {
                    erroPlayer = "Não consegui tocar este vídeo. " +
                        "Volte e tente outro servidor ou qualidade."
                    limparMarcaQueda(context)
                }
                // Capitulos (auditoria 38): le quando a lista
                // esta vazia, tentando de novo a cada 5s se o
                // video demorar a entregar os capitulos. Com
                // capitulos lidos nao rele aqui; abrir Mais
                // opcoes ou a folha rele na hora. A leitura em
                // si ja veio pronta do IO acima (auditoria 45).
                if (capitulos.isEmpty() && duracaoMs > 0 &&
                    ++ciclosCapitulos >= 10
                ) {
                    ciclosCapitulos = 0
                    leitura.capitulosLidos?.let { capitulos = it }
                }
                carregando = leitura.pausadoCache ||
                    (duracaoMs <= 0 && erroPlayer == null)
                val terminouAgora = duracaoMs > 0 && leitura.terminou
                // INKVERSE (auditoria 48): pular filler/recap
                // pelos capitulos do video, uma vez por
                // capitulo. Sem capitulo chamado assim, nada
                // acontece.
                if (!castAtivo && configPlayer.pularFiller &&
                    capitulos.isNotEmpty() && duracaoMs > 0
                ) {
                    val indiceAtual = capituloAtualIndice(
                        capitulos,
                        posicaoMs / 1000.0,
                    )
                    val capituloAtual = capitulos.getOrNull(
                        indiceAtual,
                    )
                    val tituloCapitulo = capituloAtual?.titulo
                        ?.lowercase().orEmpty()
                    if (capituloAtual != null &&
                        indiceAtual != fillerPuladoIndice &&
                        (
                            tituloCapitulo.contains("filler") ||
                                tituloCapitulo.contains("recap")
                            )
                    ) {
                        fillerPuladoIndice = indiceAtual
                        val proximo = capitulos.getOrNull(
                            indiceAtual + 1,
                        )
                        if (proximo != null) {
                            runCatching {
                                motor.command(
                                    "seek",
                                    proximo.tempoSeg.toString(),
                                    "absolute",
                                )
                            }
                            aviso = "Filler/recap pulado"
                        }
                    }
                }
                if (!terminouAgora && duracaoMs > 0 &&
                    posicaoMs < duracaoMs - 15_000
                ) {
                    avancoCancelado = false
                }
                // Temporizador no fim do episodio: pausa aqui
                // e nao avanca pro proximo (auditoria 37).
                if (dormirFimEpisodio && terminouAgora) {
                    dormirFimEpisodio = false
                    avancoCancelado = true
                    if (castAtivo) {
                        controladorCast.pausar()
                    }
                    runCatching {
                        motor.setPropertyBoolean("pause", true)
                    }
                    aviso = "Temporizador pra dormir: pausado " +
                        "no fim do episódio"
                    salvar()
                }
                if (terminouAgora && configPlayer.avancoAutomatico &&
                    !avancoCancelado && !dormirFimEpisodio &&
                    contagemProximo == null && !trocandoEpisodio &&
                    erroTroca == null
                ) {
                    val indice = episodiosLista.indexOfFirst {
                        it.id == episodioId
                    }
                    if (indice >= 0 && indice < episodiosLista.lastIndex) {
                        salvar()
                        contagemProximo = configPlayer.contagemProximoSegundos
                        mostrarControles()
                    }
                }
                if (++ciclosSalvando >= 10) {
                    ciclosSalvando = 0
                    if (!pausado) salvar()
                }
                if (controlesVisiveis && !pausado && !menuFaixasAberto &&
                    !menuEpisodiosAberto && !menuMaisAberto &&
                    !menuCapitulosAberto && !emPip &&
                    System.currentTimeMillis() - ultimaInteracao > 3500
                ) {
                    controlesVisiveis = false
                }
            }
        }
    }

    LaunchedEffect(aviso) {
        val texto = aviso
        if (texto != null) {
            // Aviso longo (captura, player externo) fica mais.
            delay(if (texto.length > 30) 2800 else 900)
            if (aviso == texto) aviso = null
        }
    }

    LaunchedEffect(contagemProximo) {
        val contagem = contagemProximo ?: return@LaunchedEffect
        if (contagem > 0) {
            delay(1000)
            if (contagemProximo == contagem) {
                contagemProximo = contagem - 1
            }
        } else {
            contagemProximo = null
            trocarEpisodio(1)
        }
    }

    fun alternarPausa() {
        if (destruido) return
        if (castAtivo) {
            controladorCast.alternarPausa(pausado)
            pausado = !pausado
            PlayerActivity.tocandoAgora = !pausado
            mostrarControles()
            return
        }
        val novo = runCatching {
            val estado = !(motor.getPropertyBoolean("pause") ?: true)
            motor.setPropertyBoolean("pause", estado)
            estado
        }.getOrNull() ?: return
        pausado = novo
        PlayerActivity.tocandoAgora = !novo
        mostrarControles()
    }

    fun pular(segundos: Int) {
        if (destruido) return
        if (castAtivo) {
            controladorCast.pular(segundos, posicaoMs, duracaoMs)
            aviso = if (segundos > 0) "+${segundos}s" else "${segundos}s"
            mostrarControles()
            return
        }
        // INKVERSE (auditoria 45): enquanto o episodio ainda
        // carrega, o seek relativo do MPV se perde e o toque
        // duplo parecia nao ativar nada no inicio. O pulo fica
        // guardado (soma se tocar de novo) e o ciclo de estado
        // aplica assim que a duracao chega. O aviso aparece
        // na hora, igual ao pulo normal.
        if (duracaoMs <= 0) {
            puloPendenteSeg += segundos
            aviso = if (segundos > 0) "+${segundos}s" else "${segundos}s"
            mostrarControles()
            return
        }
        runCatching { motor.command("seek", segundos.toString(), "relative") }
        aviso = if (segundos > 0) "+${segundos}s" else "${segundos}s"
        mostrarControles()
    }

    fun abrirMenuFaixas() {
        if (destruido) return
        val (audios, legendasFaixas) = lerFaixas(motor)
        faixasAudio = audios
        faixasLegenda = legendasFaixas
        legendaDesligada = runCatching {
            motor.getPropertyString("sid")
        }.getOrNull() == "no"
        menuFaixasAberto = true
        mostrarControles()
    }

    // INKVERSE (auditoria 38): capitulos do episodio. A
    // folha lista titulo e tempo e busca pro tempo tocado;
    // o botao Pular abertura usa o fim do capitulo de
    // abertura/encerramento reconhecido pelo titulo e, sem
    // capitulo reconhecido, o avanco configurado de antes.
    fun abrirMenuCapitulos() {
        if (destruido) return
        capitulos = lerCapitulos(motor)
        if (capitulos.isEmpty()) {
            aviso = "Este episódio não tem capítulos"
            mostrarControles()
            return
        }
        menuMaisAberto = false
        menuCapitulosAberto = true
        mostrarControles()
    }

    fun irParaCapitulo(capitulo: CapituloPlayer) {
        if (destruido) return
        menuCapitulosAberto = false
        runCatching {
            buscarParaSegundos(capitulo.tempoSeg)
        }
        aviso = capitulo.titulo
        mostrarControles()
    }

    fun pularAberturaOuCapitulo() {
        if (destruido) return
        capitulos = lerCapitulos(motor)
        val posicaoSeg = runCatching {
            motor.getPropertyDouble("time-pos")
        }.getOrNull() ?: (posicaoMs / 1000.0)
        val duracaoSeg = runCatching {
            motor.getPropertyDouble("duration")
        }.getOrNull() ?: (duracaoMs / 1000.0)
        // AniSkip primeiro (tempo exato da comunidade),
        // depois capitulo, depois o avanco configurado.
        val destinoAniSkip = AniSkip.destino(
            intervalosAniSkip,
            posicaoSeg,
            duracaoSeg,
        )
        if (destinoAniSkip != null) {
            buscarParaSegundos(destinoAniSkip.first)
            aviso = if (destinoAniSkip.second == "encerramento") {
                "Pulou o encerramento (AniSkip)"
            } else {
                "Pulou a abertura (AniSkip)"
            }
            mostrarControles()
            return
        }
        // INKVERSE (auditoria 52): tempos de abertura e
        // encerramento que a propria fonte manda no video
        // (timestamps), antes do capitulo pelo titulo.
        val destinoFonte = destinoPuloTimestamps(
            timestamps,
            posicaoSeg,
            duracaoSeg,
        )
        if (destinoFonte != null) {
            buscarParaSegundos(destinoFonte.first)
            aviso = if (destinoFonte.second == "encerramento") {
                "Pulou o encerramento"
            } else {
                "Pulou a abertura"
            }
            mostrarControles()
            return
        }
        val destino = destinoPuloCapitulo(
            capitulos,
            posicaoSeg,
            duracaoSeg,
        )
        if (destino == null) {
            pular(configPlayer.pularAberturaSegundos)
            return
        }
        runCatching {
            buscarParaSegundos(destino.first)
        }
        aviso = if (destino.second == "encerramento") {
            "Pulou o encerramento"
        } else {
            "Pulou a abertura"
        }
        mostrarControles()
    }

    // INKVERSE (auditoria 70): janela do Pular
    // abertura inteligente. Devolve o rotulo quando
    // a cena atual e abertura/encerramento, ou null
    // pra esconder o botao. Com tempo conhecido
    // (AniSkip, tempos da fonte ou capitulo OP/ED),
    // so dentro do trecho, com folga de 3s antes.
    // Sem tempo conhecido daquele lado, estima pela
    // posicao: abertura nos primeiros 3 min e
    // encerramento nos ultimos 3 min de episodio
    // longo. Nao analisa a imagem do video.
    fun janelaPulo(): String? {
        val posicaoSeg = posicaoMs / 1000.0
        val duracaoSeg = duracaoMs / 1000.0
        for (intervalo in intervalosAniSkip) {
            if (posicaoSeg >= intervalo.inicioSeg - 3.0 &&
                posicaoSeg < intervalo.fimSeg - 1.0
            ) {
                return if (intervalo.encerramento) {
                    "Pular encerramento"
                } else {
                    "Pular abertura"
                }
            }
        }
        val destinoFonte = destinoPuloTimestamps(
            timestamps,
            posicaoSeg,
            duracaoSeg,
        )
        if (destinoFonte != null) {
            return if (destinoFonte.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        val atual = capituloAtualIndice(capitulos, posicaoSeg)
        val tipoAtual = capitulos.getOrNull(atual)?.tipo
        if (tipoAtual != null) {
            return if (tipoAtual == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        val conheceAbertura = intervalosAniSkip.any {
            !it.encerramento
        } || timestamps.any {
            it.third == "Opening" || it.third == "MixedOp"
        } || capitulos.any { it.tipo == "abertura" }
        val conheceEncerramento = intervalosAniSkip.any {
            it.encerramento
        } || timestamps.any {
            it.third == "Ending"
        } || capitulos.any { it.tipo == "encerramento" }
        if (!conheceAbertura && posicaoSeg < 180.0 &&
            (duracaoSeg <= 0 || posicaoSeg < duracaoSeg * 0.3)
        ) {
            return "Pular abertura"
        }
        if (!conheceEncerramento && duracaoSeg > 600.0 &&
            duracaoSeg - posicaoSeg in 20.0..180.0
        ) {
            return "Pular encerramento"
        }
        return null
    }

    fun mostrarBotaoPulo(): Boolean {
        return !configPlayer.pularInteligente ||
            janelaPulo() != null
    }

    fun rotuloPuloAbertura(): String {
        val destinoAniSkip = AniSkip.destino(
            intervalosAniSkip,
            posicaoMs / 1000.0,
            duracaoMs / 1000.0,
        )
        if (destinoAniSkip != null) {
            return if (destinoAniSkip.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        val destinoFonte = destinoPuloTimestamps(
            timestamps,
            posicaoMs / 1000.0,
            duracaoMs / 1000.0,
        )
        if (destinoFonte != null) {
            return if (destinoFonte.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        val destino = destinoPuloCapitulo(
            capitulos,
            posicaoMs / 1000.0,
            duracaoMs / 1000.0,
        )
        if (destino != null) {
            return if (destino.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
        }
        return janelaPulo() ?: "Pular abertura"
    }

    // propriedade e "aid" ou "sid"; id null desliga (sid=no).
    fun escolherFaixa(propriedade: String, id: Int?) {
        if (destruido) return
        runCatching { motor.setPropertyString(propriedade, id?.toString() ?: "no") }
        if (propriedade == "sid") legendaDesligada = id == null
        aviso = when {
            propriedade == "aid" -> "Áudio trocado"
            id == null -> "Legenda desligada"
            else -> "Legenda trocada"
        }
        // Rele as faixas pra selecao do menu ficar certa.
        val (audios, legendasFaixas) = lerFaixas(motor)
        faixasAudio = audios
        faixasLegenda = legendasFaixas
        mostrarControles()
    }

    fun entrarPip() {
        val atual = activity ?: return
        val suporta = runCatching {
            atual.packageManager.hasSystemFeature(
                PackageManager.FEATURE_PICTURE_IN_PICTURE,
            )
        }.getOrDefault(false)
        if (!suporta) {
            aviso = "PiP não disponível neste aparelho"
            mostrarControles()
            return
        }
        runCatching {
            atual.enterPictureInPictureMode(
                PictureInPictureParams.Builder()
                    .setAspectRatio(Rational(16, 9))
                    .build(),
            )
        }
    }

    // INKVERSE (auditoria 37): proporcao alterna no botao e
    // fica lembrada; temporizador pausa sem avancar; captura
    // salva o frame na galeria; player externo abre o mesmo
    // video em outro app (VLC, MX etc.).
    fun alternarProporcao() {
        if (destruido) return
        proporcaoTela = when (proporcaoTela) {
            "ajustar" -> "preencher"
            "preencher" -> "esticar"
            else -> "ajustar"
        }
        aplicarProporcao(motor, proporcaoTela)
        PlayerPreferencias.salvarProporcaoTela(context, proporcaoTela)
        aviso = "Tela: " + rotuloProporcao(proporcaoTela)
        mostrarControles()
    }

    fun definirDormir(minutos: Int?, fimDoEpisodio: Boolean) {
        menuMaisAberto = false
        dormirFimEpisodio = fimDoEpisodio
        dormirAteMs = if (minutos != null) {
            dormirRestanteSeg = minutos * 60L
            System.currentTimeMillis() + minutos * 60_000L
        } else {
            dormirRestanteSeg = 0L
            null
        }
        aviso = when {
            fimDoEpisodio -> "Vai pausar no fim do episódio"
            minutos != null -> "Vai pausar em " + minutos + " min"
            else -> "Temporizador pra dormir desligado"
        }
        mostrarControles()
    }

    fun capturarTela() {
        menuMaisAberto = false
        if (destruido) return
        if (videoDesligado) {
            aviso = "Ligue o vídeo pra capturar a tela"
            mostrarControles()
            return
        }
        val pasta = File(context.cacheDir, "capturas")
        pasta.mkdirs()
        val arquivo = File(
            pasta,
            "inkverse-" + System.currentTimeMillis() + ".png",
        )
        val mandou = runCatching {
            motor.command(
                "screenshot-to-file",
                arquivo.absolutePath,
                "subtitles",
            )
        }.isSuccess
        if (!mandou) {
            aviso = "Não consegui capturar a tela agora"
            mostrarControles()
            return
        }
        escopoTroca.launch {
            val salvou = withContext(Dispatchers.IO) {
                var tentativas = 0
                while (tentativas < 40 &&
                    (!arquivo.exists() || arquivo.length() == 0L)
                ) {
                    Thread.sleep(100)
                    tentativas++
                }
                arquivo.exists() && arquivo.length() > 0 &&
                    salvarCapturaNaGaleria(context, arquivo)
            }
            aviso = if (salvou) {
                "Captura salva na galeria (Pictures/INKVERSE)"
            } else {
                "Não consegui salvar a captura na galeria"
            }
            mostrarControles()
        }
    }

    fun abrirPlayerExterno() {
        menuMaisAberto = false
        val textoUri = uri.toString()
        val ehTorrent = textoUri.startsWith("magnet:", ignoreCase = true) ||
            textoUri.substringBefore("?")
                .endsWith(".torrent", ignoreCase = true)
        if (ehTorrent || usaPlaceholderLocal(textoUri)) {
            aviso = "Torrent e servidor local não abrem em " +
                "player externo; continue assistindo aqui"
            mostrarControles()
            return
        }
        val intentExterno = Intent(Intent.ACTION_VIEW)
        when (uri.scheme?.lowercase()) {
            "http", "https" -> {
                intentExterno.setDataAndType(uri, "video/*")
                if (headers.isNotEmpty()) {
                    // Formato que o MX Player aceita; nem todo
                    // player le cabecalho, limite honesto.
                    val pares = mutableListOf<String>()
                    headers.forEach { (chave, valor) ->
                        pares.add(chave)
                        pares.add(valor)
                    }
                    intentExterno.putExtra(
                        "headers",
                        pares.toTypedArray(),
                    )
                }
            }
            "file" -> {
                val caminhoArquivo = uri.path
                if (caminhoArquivo.isNullOrBlank()) {
                    aviso = "Não achei o arquivo deste vídeo"
                    mostrarControles()
                    return
                }
                val uriArquivo = runCatching {
                    FileProvider.getUriForFile(
                        context,
                        context.packageName + ".provider",
                        File(caminhoArquivo),
                    )
                }.getOrNull()
                if (uriArquivo == null) {
                    aviso = "Não consegui compartilhar o arquivo " +
                        "com outro player"
                    mostrarControles()
                    return
                }
                intentExterno.setDataAndType(uriArquivo, "video/*")
                intentExterno.addFlags(
                    Intent.FLAG_GRANT_READ_URI_PERMISSION,
                )
            }
            "content" -> {
                intentExterno.setDataAndType(uri, "video/*")
                intentExterno.addFlags(
                    Intent.FLAG_GRANT_READ_URI_PERMISSION,
                )
            }
            else -> {
                aviso = "Este vídeo não abre em player externo"
                mostrarControles()
                return
            }
        }
        titulo?.takeIf { it.isNotBlank() }?.let { nome ->
            intentExterno.putExtra(Intent.EXTRA_TITLE, nome)
        }
        salvar()
        if (!destruido) {
            runCatching { motor.setPropertyBoolean("pause", true) }
        }
        try {
            context.startActivity(intentExterno)
        } catch (e: Exception) {
            aviso = "Nenhum player externo aceitou o vídeo. " +
                "Instale o VLC ou o MX Player e tente de novo"
            mostrarControles()
        }
    }

    // Contagem do temporizador: ao acabar pausa, salva a
    // posicao e nao avanca pro proximo episodio.
    LaunchedEffect(dormirAteMs) {
        val ate = dormirAteMs ?: return@LaunchedEffect
        while (!destruido) {
            val restante = ((ate - System.currentTimeMillis()) / 1000)
                .coerceAtLeast(0L)
            dormirRestanteSeg = restante
            if (restante <= 0L) {
                dormirAteMs = null
                avancoCancelado = true
                runCatching {
                    motor.setPropertyBoolean("pause", true)
                }
                aviso = "Temporizador pra dormir: pausado"
                salvar()
                mostrarControles()
                break
            }
            delay(1000)
        }
    }

    // INKVERSE (auditoria 49): executa comando seguro do
    // input.conf (ja validado ao salvar e ao ler).
    fun executarComandoInputConf(comando: String) {
        if (destruido) return
        val partes = comando.split(" ")
        runCatching {
            when {
                comando == "cycle pause" -> alternarPausa()
                comando == "cycle sub" ->
                    motor.command("cycle", "sub")
                comando == "cycle audio" ->
                    motor.command("cycle", "audio")
                partes.firstOrNull() == "seek" -> {
                    val segundos = partes.getOrNull(1)
                        ?.toIntOrNull() ?: 0
                    if (partes.getOrNull(2) == "absolute") {
                        motor.command(
                            "seek",
                            segundos.toString(),
                            "absolute",
                        )
                    } else {
                        pular(segundos)
                    }
                }
                partes.firstOrNull() == "add" -> {
                    val valor = partes.getOrNull(2)
                        ?.toDoubleOrNull() ?: 0.0
                    when (partes.getOrNull(1)) {
                        "volume" -> motor.command(
                            "add",
                            "volume",
                            valor.toString(),
                        )
                        "speed" -> motor.command(
                            "add",
                            "speed",
                            valor.toString(),
                        )
                        else -> Unit
                    }
                }
                else -> Unit
            }
        }
        mostrarControles()
    }

    // INKVERSE (auditoria 48): lembrar brilho/volume e
    // player externo sempre, uma vez na abertura.
    LaunchedEffect(Unit) {
        if (configPlayer.lembrarBrilhoVolume) {
            runCatching {
                val prefsPlayer = context.getSharedPreferences(
                    "inkverse_player",
                    0,
                )
                val brilho = prefsPlayer.getFloat(
                    "brilho_lembrado",
                    -1f,
                )
                if (brilho in 0.01f..1f) {
                    activity?.window?.let { janela ->
                        janela.attributes =
                            janela.attributes.apply {
                                screenBrightness = brilho
                            }
                    }
                }
                val volume = prefsPlayer.getInt(
                    "volume_lembrado",
                    -1,
                )
                if (volume >= 0) {
                    val audio = context.getSystemService(
                        Context.AUDIO_SERVICE,
                    ) as AudioManager
                    audio.setStreamVolume(
                        AudioManager.STREAM_MUSIC,
                        volume.coerceIn(
                            0,
                            audio.getStreamMaxVolume(
                                AudioManager.STREAM_MUSIC,
                            ),
                        ),
                        0,
                    )
                }
            }
        }
        if (configPlayer.externoSempre) {
            abrirPlayerExterno()
        }
    }

    // INKVERSE (auditoria 45): gestos na raiz da tela, e nao
    // em camadas por baixo dos controles. Antes o toque e o
    // arrastar das laterais ficavam em caixas embaixo da
    // camada de controles (visivel na abertura) e do aviso de
    // carregando, competindo com botoes e rolagem; no inicio
    // da reproducao o toque duplo e os outros gestos nao
    // ativavam. Na raiz, o gesto recebe o toque nas areas
    // livres mesmo com controles e carregando na tela, e os
    // botoes/barra continuam ganhando no lugar deles porque
    // consomem o toque antes. Toque mostra/esconde, dois
    // toques pulam o tempo configurado, segurar acelera (se
    // ligado) e arrastar nas laterais ajusta brilho/volume
    // (se ligado), igual a antes.
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black)
            .pointerInput(motor) {
                detectTapGestures(
                    onTap = {
                        if (controlesTravados) {
                            mostrarDesbloquear = !mostrarDesbloquear
                        } else if (controlesVisiveis) {
                            controlesVisiveis = false
                        } else {
                            mostrarControles()
                        }
                    },
                    onDoubleTap = { toque ->
                        // INKVERSE (auditoria 46): acao do toque
                        // duplo por terco da tela, configuravel
                        // em Configuracoes -> Player -> Gestos.
                        if (!controlesTravados) {
                            val acao = when {
                                toque.x < size.width / 3 ->
                                    configPlayer.acaoDuploEsquerda
                                toque.x > size.width * 2 / 3 ->
                                    configPlayer.acaoDuploDireita
                                else -> configPlayer.acaoDuploCentro
                            }
                            when (acao) {
                                "voltar" -> pular(
                                    -configPlayer.doisToquesSegundos,
                                )
                                "avancar" -> pular(
                                    configPlayer.doisToquesSegundos,
                                )
                                "pausar" -> alternarPausa()
                                else -> Unit
                            }
                        }
                    },
                    onLongPress = {
                        if (!controlesTravados &&
                            configPlayer.segurarAcelera && !destruido
                        ) {
                            runCatching {
                                motor.setPropertyDouble(
                                    "speed",
                                    configPlayer.velocidadeSegurar.toDouble(),
                                )
                            }
                            aviso = textoSegurar
                        }
                    },
                    onPress = {
                        tryAwaitRelease()
                        if (!destruido) {
                            runCatching {
                                motor.setPropertyDouble(
                                    "speed",
                                    velocidade.toDouble(),
                                )
                            }
                        }
                    },
                )
            }
            .pointerInput(motor) {
                // Zona do arrastar lateral: -1 brilho (esquerda),
                // 1 volume (direita), 0 meio (ignora).
                var zonaLateral = 0
                detectVerticalDragGestures(
                    onDragStart = { inicio ->
                        zonaLateral = when {
                            inicio.x < size.width / 4 -> -1
                            inicio.x > size.width * 3 / 4 -> 1
                            else -> 0
                        }
                        // INKVERSE (auditoria 46): lados
                        // trocados se ele configurou assim.
                        if (configPlayer.trocarLadosBrilhoVolume) {
                            zonaLateral = -zonaLateral
                        }
                    },
                    onDragEnd = { zonaLateral = 0 },
                    onDragCancel = { zonaLateral = 0 },
                ) { _, arrasto ->
                    if (!configPlayer.arrastarBrilhoVolume ||
                        zonaLateral == 0
                    ) {
                        return@detectVerticalDragGestures
                    }
                    if (zonaLateral < 0) {
                        val janela = activity?.window
                            ?: return@detectVerticalDragGestures
                        val atual = janela.attributes.screenBrightness
                            .takeIf { it >= 0f } ?: 0.5f
                        val fator = configPlayer.sensibilidadeArrasto / 100f
                        val novo = (
                            atual - arrasto * fator /
                                size.height
                            ).coerceIn(0.01f, 1f)
                        janela.attributes = janela.attributes.apply {
                            screenBrightness = novo
                        }
                        aviso = "Brilho ${(novo * 100).toInt()}%"
                        // INKVERSE (auditoria 48): lembra o
                        // brilho pro proximo episodio.
                        if (configPlayer.lembrarBrilhoVolume) {
                            runCatching {
                                context.getSharedPreferences(
                                    "inkverse_player",
                                    0,
                                ).edit()
                                    .putFloat("brilho_lembrado", novo)
                                    .apply()
                            }
                        }
                    } else {
                        val audio = context.getSystemService(
                            Context.AUDIO_SERVICE,
                        ) as AudioManager
                        val maximo = audio.getStreamMaxVolume(
                            AudioManager.STREAM_MUSIC,
                        )
                        val atual = audio.getStreamVolume(
                            AudioManager.STREAM_MUSIC,
                        )
                        val passo = if (arrasto < 0) 1 else -1
                        val novo = (atual + passo).coerceIn(0, maximo)
                        audio.setStreamVolume(
                            AudioManager.STREAM_MUSIC,
                            novo,
                            0,
                        )
                        aviso = "Volume " +
                            "${(novo * 100 / maximo.coerceAtLeast(1))}%"
                        if (configPlayer.lembrarBrilhoVolume) {
                            runCatching {
                                context.getSharedPreferences(
                                    "inkverse_player",
                                    0,
                                ).edit()
                                    .putInt("volume_lembrado", novo)
                                    .apply()
                            }
                        }
                    }
                }
            }
            .pointerInput(motor) {
                // INKVERSE (auditoria 46): busca arrastando na
                // horizontal, igual ao AniZen/Aniyomi. O aviso
                // mostra quanto vai andar e o pulo so vale ao
                // soltar o dedo. Desligado por padrao.
                var acumuladoPx = 0f
                detectHorizontalDragGestures(
                    onDragStart = { acumuladoPx = 0f },
                    onDragEnd = {
                        if (configPlayer.buscaHorizontal &&
                            !controlesTravados
                        ) {
                            val segundos = (
                                acumuladoPx / size.width *
                                    configPlayer.sensibilidadeBuscaSeg
                                )
                                .toInt()
                            if (segundos != 0) pular(segundos)
                        }
                        acumuladoPx = 0f
                    },
                    onDragCancel = { acumuladoPx = 0f },
                ) { _, arrasto ->
                    if (!configPlayer.buscaHorizontal ||
                        controlesTravados
                    ) {
                        return@detectHorizontalDragGestures
                    }
                    acumuladoPx += arrasto
                    val segundos = (
                        acumuladoPx / size.width *
                            configPlayer.sensibilidadeBuscaSeg
                        ).toInt()
                    aviso = if (segundos >= 0) {
                        "+${segundos}s"
                    } else {
                        "${segundos}s"
                    }
                }
            }
            .pointerInput(motor) {
                // INKVERSE (auditoria 46): pinch-to-zoom de
                // dois dedos (1x a 3x). Desligado por padrao
                // pra nao brigar com os gestos do pacote 45.
                detectTransformGestures { _, _, zoom, _ ->
                    if (configPlayer.pinchZoom &&
                        !controlesTravados && zoom != 1f
                    ) {
                        zoomVideo = (zoomVideo * zoom)
                            .coerceIn(1f, 3f)
                        aviso = "Zoom " +
                            "${(zoomVideo * 100).toInt()}%"
                    }
                }
            },
    ) {
        AndroidView(
            factory = { visaoMpv },
            modifier = Modifier
                .fillMaxSize()
                .graphicsLayer {
                    scaleX = zoomVideo
                    scaleY = zoomVideo
                },
        )

        // INKVERSE (auditoria 48): relogio no canto com os
        // controles abertos, igual aos prints.
        if (configPlayer.mostrarRelogio && controlesVisiveis &&
            !emPip
        ) {
            val agora = java.util.Calendar.getInstance()
            val hora = agora.get(java.util.Calendar.HOUR_OF_DAY)
            val minuto = agora.get(java.util.Calendar.MINUTE)
            Text(
                text = "%02d:%02d".format(hora, minuto),
                color = Color.White,
                fontWeight = FontWeight.Bold,
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .statusBarsPadding()
                    .padding(horizontal = 20.dp, vertical = 12.dp),
            )
        }

        // INKVERSE streaming (auditoria 11): "Video desligado"
        // igual ao da Netflix - a faixa de video do MPV desliga
        // (vid=no), a tela fica escura com o titulo e so o audio
        // continua tocando, com os controles por cima.
        if (videoDesligado) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(
                        Brush.verticalGradient(
                            listOf(Color(0xFF171B2B), Color(0xFF090B12)),
                        ),
                    )
                    .padding(32.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = animeTitulo?.takeIf { it.isNotBlank() }
                        ?: titulo.orEmpty(),
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    style = MaterialTheme.typography.headlineSmall,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = "Vídeo desligado - só o áudio tocando",
                    color = Color(0xFF06B6D4),
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }

        // INKVERSE (auditoria 45): sem camada de gesto aqui;
        // toque, toque duplo, segurar e arrastar lateral
        // moram na raiz da tela, acima do AndroidView.
        // INKVERSE (auditoria 67): transmitindo, a
        // tela do celular mostra pra onde foi o
        // episodio; os controles continuam mandando
        // na TV.
        if (castAtivo && !videoDesligado && !carregando) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(
                        Brush.verticalGradient(
                            listOf(
                                Color(0xFF171B2B),
                                Color(0xFF090B12),
                            ),
                        ),
                    )
                    .padding(32.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = animeTitulo?.takeIf { it.isNotBlank() }
                        ?: titulo.orEmpty(),
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    style = MaterialTheme.typography.headlineSmall,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = "Transmitindo pra " +
                        (castNome ?: "TV"),
                    color = Color(0xFF06B6D4),
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }

        if (carregando && erroPlayer == null) {
            Column(
                modifier = Modifier.align(Alignment.Center),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                CircularProgressIndicator(
                    color = Color(0xFF06B6D4),
                    strokeWidth = 4.dp,
                    modifier = Modifier.size(56.dp),
                )
                Spacer(Modifier.height(12.dp))
                Text(
                    text = preparando ?: "Carregando...",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
            }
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

        // INKVERSE (auditoria 70): na janela da
        // abertura/encerramento o botao aparece mesmo
        // com os controles escondidos, igual a
        // Netflix; fora da janela, some de vez.
        if (!controlesVisiveis && !controlesTravados &&
            erroPlayer == null && !emPip && !carregando &&
            configPlayer.pularInteligente &&
            janelaPulo() != null
        ) {
            Box(
                modifier = Modifier
                    .align(Alignment.BottomEnd)
                    .padding(end = 20.dp, bottom = 48.dp)
                    .border(
                        1.dp,
                        Color(0x80FFFFFF),
                        RoundedCornerShape(4.dp),
                    )
                    .background(
                        Color(0x66000000),
                        RoundedCornerShape(4.dp),
                    )
                    .clickable { pularAberturaOuCapitulo() }
                    .padding(horizontal = 14.dp, vertical = 7.dp),
            ) {
                Text(
                    text = rotuloPuloAbertura(),
                    color = Color.White,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.Bold,
                )
            }
        }

        // INKVERSE streaming (auditoria 11): controles grandes
        // estilo Netflix sobre degrade, somem sozinhos e voltam
        // ao tocar. So a camada visual muda; motor e gestos sao
        // os mesmos de antes.
        AnimatedVisibility(
            visible = controlesVisiveis && !controlesTravados &&
                erroPlayer == null && !emPip,
            enter = fadeIn(),
            exit = fadeOut(),
            modifier = Modifier.fillMaxSize(),
        ) {
            // INKVERSE (auditoria 68): fundo escurecido
            // por igual com os controles visiveis,
            // igual a Netflix.
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color(0x66000000)),
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .statusBarsPadding()
                        .padding(horizontal = 16.dp, vertical = 10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box(
                        modifier = Modifier
                            .size(48.dp)
                            .clickable { onVoltar() },
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                            contentDescription = "Voltar",
                            tint = Color.White,
                            modifier = Modifier.size(28.dp),
                        )
                    }
                    Column(
                        modifier = Modifier
                            .weight(1f)
                            .padding(horizontal = 12.dp),
                        horizontalAlignment =
                        Alignment.CenterHorizontally,
                    ) {
                        val tituloTopo = animeTitulo?.takeIf { it.isNotBlank() }
                            ?: titulo.orEmpty()
                        val subtituloTopo = if (
                            !animeTitulo.isNullOrBlank() && !titulo.isNullOrBlank() &&
                            titulo != animeTitulo
                        ) {
                            titulo.removePrefix(animeTitulo)
                                .removePrefix(" - ")
                                .takeIf { it.isNotBlank() }
                        } else {
                            null
                        }
                        Text(
                            text = tituloTopo,
                            color = Color.White,
                            fontWeight = FontWeight.Bold,
                            style = MaterialTheme.typography.titleMedium,
                            textAlign = TextAlign.Center,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                        if (subtituloTopo != null) {
                            Text(
                                text = subtituloTopo,
                                color = Color(0xFFB9BED6),
                                style = MaterialTheme.typography.bodySmall,
                                textAlign = TextAlign.Center,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                        if (modoAnonimo) {
                            Text(
                                text = "Modo anônimo — não grava histórico",
                                color = Color(0xFF06B6D4),
                                style = MaterialTheme.typography.bodySmall,
                                fontWeight = FontWeight.Bold,
                                maxLines = 1,
                            )
                        }
                        if (castAtivo) {
                            Text(
                                text = "Transmitindo pra " +
                                    (castNome ?: "TV"),
                                color = Color(0xFF06B6D4),
                                style = MaterialTheme.typography.bodySmall,
                                fontWeight = FontWeight.Bold,
                                maxLines = 1,
                            )
                        }
                    }
                    BotaoTransmitirTv(controladorCast)
                    // INKVERSE (auditoria 68): topo
                    // enxuto igual a Netflix; PiP e
                    // girar tela em Mais opcoes.
                }
                Spacer(Modifier.weight(1f))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    BotaoPularDez(segundos = -configPlayer.doisToquesSegundos) {
                        pular(-configPlayer.doisToquesSegundos)
                    }
                    Spacer(Modifier.size(40.dp))
                    Box(
                        modifier = Modifier
                            .size(88.dp)
                            .clickable { alternarPausa() },
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = if (pausado) {
                                MaterialSymbols.RoundedFilled.PlayArrow
                            } else {
                                MaterialSymbols.RoundedFilled.Pause
                            },
                            contentDescription = if (pausado) "Tocar" else "Pausar",
                            tint = Color.White,
                            modifier = Modifier.size(64.dp),
                        )
                    }
                    Spacer(Modifier.size(40.dp))
                    BotaoPularDez(segundos = configPlayer.doisToquesSegundos) {
                        pular(configPlayer.doisToquesSegundos)
                    }
                }
                Spacer(Modifier.weight(1f))
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 20.dp, vertical = 6.dp),
                ) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.End,
                    ) {
                        // INKVERSE (auditoria 49): pilula +85s
                        // igual aos prints, se ele ligou.
                        if (configPlayer.mostrarPilula85) {
                            Box(
                                modifier = Modifier
                                    .border(
                                        1.dp,
                                        Color(0x80FFFFFF),
                                        RoundedCornerShape(4.dp),
                                    )
                                    .background(
                                        Color(0x66000000),
                                        RoundedCornerShape(4.dp),
                                    )
                                    .clickable { pular(85) }
                                    .padding(
                                        horizontal = 14.dp,
                                        vertical = 7.dp,
                                    ),
                            ) {
                                Text(
                                    text = "+85s",
                                    color = Color.White,
                                    style = MaterialTheme
                                        .typography.bodyMedium,
                                    fontWeight = FontWeight.Bold,
                                )
                            }
                            if (mostrarBotaoPulo()) {
                                Spacer(Modifier.width(8.dp))
                            }
                        }
                        if (mostrarBotaoPulo()) {
                            Box(
                                modifier = Modifier
                                    .border(
                                        1.dp,
                                        Color(0x80FFFFFF),
                                        RoundedCornerShape(4.dp),
                                    )
                                    .background(
                                        Color(0x66000000),
                                        RoundedCornerShape(4.dp),
                                    )
                                    .clickable {
                                        pularAberturaOuCapitulo()
                                    }
                                    .padding(
                                        horizontal = 14.dp,
                                        vertical = 7.dp,
                                    ),
                            ) {
                                Text(
                                    text = rotuloPuloAbertura(),
                                    color = Color.White,
                                    style = MaterialTheme
                                        .typography.bodyMedium,
                                    fontWeight = FontWeight.Bold,
                                )
                            }
                        }
                    }
                    val posicaoExibida = if (arrastandoBarra) {
                        (posicaoArrasto * duracaoMs).toLong()
                    } else {
                        posicaoMs
                    }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Box(modifier = Modifier.weight(1f)) {
                            BarraProgressoStreaming(
                                fracao = if (arrastandoBarra) {
                                    posicaoArrasto
                                } else if (duracaoMs > 0) {
                                    (posicaoMs.toFloat() / duracaoMs).coerceIn(0f, 1f)
                                } else {
                                    0f
                                },
                                arrastando = arrastandoBarra,
                                textoPrevia = formatarTempo(posicaoExibida),
                                miniatura = if (arrastandoBarra) {
                                    miniaturaArrasto
                                } else {
                                    null
                                },
                                onArrastar = { valor ->
                                    arrastandoBarra = true
                                    posicaoArrasto = valor
                                    mostrarControles()
                                },
                                onSoltar = {
                                    if (duracaoMs > 0 && !destruido) {
                                        buscarParaSegundos(
                                            posicaoArrasto * duracaoMs / 1000.0,
                                        )
                                    }
                                    arrastandoBarra = false
                                    mostrarControles()
                                },
                            )
                        }
                        Text(
                            text = "-" + formatarTempo(
                                (duracaoMs - posicaoExibida).coerceAtLeast(0L),
                            ),
                            color = Color.White,
                            style = MaterialTheme.typography.bodySmall,
                            modifier = Modifier.padding(start = 8.dp),
                        )
                    }
                    Spacer(Modifier.height(8.dp))
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.SpaceEvenly,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        AcaoPlayer(
                            texto = "Velocidade " +
                                (if (velocidade == 1f) "1x" else "${velocidade}x"),
                            icone = MaterialSymbols.Rounded.Schedule,
                        ) {
                            velocidade = when (velocidade) {
                                1f -> 1.25f
                                1.25f -> 1.5f
                                1.5f -> 2f
                                2f -> 0.5f
                                else -> 1f
                            }
                            if (!destruido && castAtivo) {
                                controladorCast.velocidade(
                                    velocidade.toDouble(),
                                )
                            } else if (!destruido) {
                                runCatching {
                                    motor.setPropertyDouble(
                                        "speed",
                                        velocidade.toDouble(),
                                    )
                                }
                            }
                            mostrarControles()
                        }
                        AcaoPlayer(
                            texto = "Bloquear",
                            icone = MaterialSymbols.Rounded.Block,
                        ) {
                            controlesTravados = true
                            mostrarDesbloquear = false
                            controlesVisiveis = false
                        }
                        if (episodiosLista.isNotEmpty()) {
                            AcaoPlayer(
                                texto = "Episódios",
                                icone = MaterialSymbols.AutoMirroredRounded.FormatListBulleted,
                            ) {
                                menuEpisodiosAberto = true
                                mostrarControles()
                            }
                        }
                        AcaoPlayer(
                            texto = "Áudio e legendas",
                            icone = MaterialSymbols.Rounded.Schedule,
                        ) { abrirMenuFaixas() }
                        if (proximoEpisodio != null) {
                            AcaoPlayer(
                                texto = "Próximo ep.",
                                icone = MaterialSymbols.Rounded.SkipNext,
                            ) {
                                trocarEpisodio(1)
                            }
                        }
                        AcaoPlayer(
                            texto = "Mais opções",
                            icone = MaterialSymbols.Rounded.MoreVert,
                        ) {
                            // Capitulos frescos ao abrir Mais opcoes
                            // (auditoria 38), pra linha de capitulos
                            // so aparecer se o episodio tiver.
                            if (!destruido) {
                                capitulos = lerCapitulos(motor)
                            }
                            menuMaisAberto = true
                            mostrarControles()
                        }
                        // INKVERSE (auditoria 68): video
                        // desligado em Mais opcoes.
                    }
                }
            }
        }
        if (controlesTravados && mostrarDesbloquear && !emPip) {
            Box(
                modifier = Modifier
                    .align(Alignment.BottomCenter)
                    .padding(bottom = 36.dp),
            ) {
                AcaoPlayer(texto = "Desbloquear", icone = MaterialSymbols.Rounded.Block) {
                    controlesTravados = false
                    mostrarDesbloquear = false
                    mostrarControles()
                }
            }
        }

        if (trocandoEpisodio) {
            Box(
                modifier = Modifier
                    .align(Alignment.Center)
                    .background(Color(0xAA000000), RoundedCornerShape(12.dp))
                    .padding(horizontal = 16.dp, vertical = 8.dp),
            ) {
                Text(
                    text = "Buscando episódio...",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
        contagemProximo?.let { contagem ->
            Column(
                modifier = Modifier
                    .align(Alignment.BottomEnd)
                    .padding(end = 20.dp, bottom = 150.dp)
                    .background(Color(0xE6171B2B), RoundedCornerShape(16.dp))
                    .border(1.dp, Color(0x337C3AED), RoundedCornerShape(16.dp))
                    .padding(horizontal = 20.dp, vertical = 14.dp),
                horizontalAlignment = Alignment.Start,
            ) {
                Text(
                    text = "Próximo episódio em " + contagem + "s",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    style = MaterialTheme.typography.titleMedium,
                )
                proximoEpisodio?.nome?.takeIf { it.isNotBlank() }?.let { nome ->
                    Text(
                        text = nome,
                        color = Color(0xFFB9BED6),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Spacer(Modifier.height(8.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier
                            .background(
                                brush = Brush.horizontalGradient(
                                    listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                                ),
                                shape = RoundedCornerShape(50),
                            )
                            .clickable { trocarEpisodio(1) }
                            .padding(horizontal = 18.dp, vertical = 10.dp),
                    ) {
                        Text(
                            text = "Assistir agora",
                            color = Color.White,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                    Spacer(Modifier.size(10.dp))
                    AcaoPlayer(texto = "Cancelar", icone = MaterialSymbols.Rounded.Block) {
                        contagemProximo = null
                        avancoCancelado = true
                        mostrarControles()
                    }
                }
            }
        }
        if (erroTroca != null) {
            AlertDialog(
                onDismissRequest = {
                    erroTroca = null
                    avancoCancelado = true
                    mostrarControles()
                },
                title = { Text(text = "Não consegui trocar de episódio") },
                text = { Text(text = erroTroca.orEmpty()) },
                confirmButton = {
                    TextButton(onClick = onVoltar) {
                        Text(text = "Voltar e escolher manualmente")
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = {
                            erroTroca = null
                            avancoCancelado = true
                            mostrarControles()
                        },
                    ) {
                        Text(text = "Continuar neste episódio")
                    }
                },
            )
        }

        // INKVERSE streaming (auditoria 11): audio/legendas e
        // episodios em folha inferior, no lugar do dialogo antigo.
        if (menuFaixasAberto) {
            ModalBottomSheet(
                onDismissRequest = {
                    menuFaixasAberto = false
                    mostrarControles()
                },
                containerColor = Color(0xFF171B2B),
                contentColor = Color.White,
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .verticalScroll(rememberScrollState())
                        .padding(horizontal = 20.dp, vertical = 8.dp),
                ) {
                    Text(
                        text = "Áudio e legendas",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = "Áudio",
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    if (faixasAudio.isEmpty()) {
                        Text(
                            text = "Nenhuma faixa de áudio encontrada.",
                            color = Color(0xFFB9BED6),
                        )
                    }
                    faixasAudio.forEach { faixa ->
                        LinhaFaixa(
                            rotulo = faixa.rotulo,
                            selecionada = faixa.selecionada,
                            onClick = { escolherFaixa("aid", faixa.id) },
                        )
                    }
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = "Legenda",
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    LinhaFaixa(
                        rotulo = "Desligar legenda",
                        selecionada = legendaDesligada,
                        onClick = { escolherFaixa("sid", null) },
                    )
                    if (faixasLegenda.isEmpty()) {
                        Text(
                            text = "Nenhuma legenda encontrada.",
                            color = Color(0xFFB9BED6),
                        )
                    }
                    faixasLegenda.forEach { faixa ->
                        LinhaFaixa(
                            rotulo = faixa.rotulo,
                            selecionada = faixa.selecionada,
                            onClick = { escolherFaixa("sid", faixa.id) },
                        )
                    }
                    Spacer(Modifier.height(20.dp))
                }
            }
        }

        // Indicador discreto do temporizador (auditoria 37).
        if ((dormirAteMs != null || dormirFimEpisodio) && !emPip) {
            Box(
                modifier = Modifier
                    .align(Alignment.BottomStart)
                    .padding(start = 20.dp, bottom = 120.dp)
                    .background(Color(0xAA000000), RoundedCornerShape(50))
                    .padding(horizontal = 12.dp, vertical = 6.dp),
            ) {
                Text(
                    text = if (dormirFimEpisodio) {
                        "Dormir no fim do episódio"
                    } else {
                        "Dormir em " +
                            ((dormirRestanteSeg + 59) / 60) + " min"
                    },
                    color = Color(0xFFB9BED6),
                    style = MaterialTheme.typography.labelSmall,
                )
            }
        }

        if (menuMaisAberto) {
            ModalBottomSheet(
                onDismissRequest = {
                    menuMaisAberto = false
                    mostrarControles()
                },
                containerColor = Color(0xFF171B2B),
                contentColor = Color.White,
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .verticalScroll(rememberScrollState())
                        .padding(horizontal = 20.dp, vertical = 8.dp),
                ) {
                    Text(
                        text = "Mais opções",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = "Temporizador pra dormir",
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    LinhaFaixa(
                        rotulo = "Desligado",
                        selecionada = dormirAteMs == null &&
                            !dormirFimEpisodio,
                        onClick = { definirDormir(null, false) },
                    )
                    listOf(15, 30, 45, 60).forEach { minutos ->
                        LinhaFaixa(
                            rotulo = minutos.toString() + " minutos",
                            selecionada = dormirAteMs != null &&
                                dormirRestanteSeg in
                                ((minutos - 1) * 60 + 1)..(minutos * 60L),
                            onClick = { definirDormir(minutos, false) },
                        )
                    }
                    LinhaFaixa(
                        rotulo = "No fim do episódio",
                        selecionada = dormirFimEpisodio,
                        onClick = { definirDormir(null, true) },
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = "Tela e vídeo",
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    // INKVERSE (auditoria 68): o que saiu
                    // do topo e da fileira mora aqui, sem
                    // perder nenhuma funcao.
                    LinhaFaixa(
                        rotulo = "Proporção: " +
                            rotuloProporcao(proporcaoTela),
                        selecionada = false,
                        onClick = { alternarProporcao() },
                    )
                    LinhaFaixa(
                        rotulo = "Só áudio (desligar o vídeo)",
                        selecionada = videoDesligado,
                        onClick = {
                            videoDesligado = !videoDesligado
                            if (!destruido) {
                                runCatching {
                                    motor.setPropertyString(
                                        "vid",
                                        if (videoDesligado) {
                                            "no"
                                        } else {
                                            "auto"
                                        },
                                    )
                                }
                            }
                            aviso = if (videoDesligado) {
                                "Só o áudio tocando"
                            } else {
                                "Vídeo ligado"
                            }
                            menuMaisAberto = false
                            mostrarControles()
                        },
                    )
                    LinhaFaixa(
                        rotulo = "PiP (janela flutuante)",
                        selecionada = false,
                        onClick = {
                            menuMaisAberto = false
                            entrarPip()
                        },
                    )
                    LinhaFaixa(
                        rotulo = if (rotacaoLivre) {
                            "Girar tela: livre"
                        } else {
                            "Girar tela: paisagem travada"
                        },
                        selecionada = rotacaoLivre,
                        onClick = {
                            rotacaoLivre = !rotacaoLivre
                            activity?.requestedOrientation =
                                if (rotacaoLivre) {
                                    ActivityInfo
                                        .SCREEN_ORIENTATION_SENSOR
                                } else {
                                    ActivityInfo
                                        .SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                                }
                            aviso = if (rotacaoLivre) {
                                "Rotação livre"
                            } else {
                                "Paisagem travada"
                            }
                            menuMaisAberto = false
                            mostrarControles()
                        },
                    )
                    if (capitulos.isNotEmpty()) {
                        LinhaFaixa(
                            rotulo = "Capítulos do episódio",
                            selecionada = false,
                            onClick = { abrirMenuCapitulos() },
                        )
                    }
                    LinhaFaixa(
                        rotulo = "Captura de tela (salva na galeria)",
                        selecionada = false,
                        onClick = { capturarTela() },
                    )
                    LinhaFaixa(
                        rotulo = "Abrir em player externo (VLC, MX...)",
                        selecionada = false,
                        onClick = { abrirPlayerExterno() },
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = "Anime4K (melhorar imagem)",
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    listOf(
                        "desligado" to "Desligado",
                        "rapido" to "Rápido (mais leve)",
                        "equilibrado" to "Equilibrado",
                        "qualidade" to "Qualidade (mais pesado)",
                    ).forEach { (modo, rotulo) ->
                        LinhaFaixa(
                            rotulo = rotulo,
                            selecionada = modoAnime4k == modo,
                            onClick = {
                                modoAnime4k = modo
                                PlayerPreferencias.salvarAnime4k(
                                    context,
                                    modo,
                                )
                                val ligou = !destruido &&
                                    Anime4k.aplicar(
                                        motor,
                                        context,
                                        modo,
                                    )
                                menuMaisAberto = false
                                aviso = if (ligou) {
                                    "Anime4K: " + rotulo
                                } else {
                                    "Anime4K não ligou " +
                                        "neste vídeo"
                                }
                                mostrarControles()
                            },
                        )
                    }
                    // INKVERSE (auditoria 49): botoes
                    // customizados e do input.conf, igual
                    // aos prints. So aparece o que ele ligou.
                    val botoesInput = InputConf.analisar(
                        configPlayer.inputConf,
                    )
                    if (configPlayer.botaoPular85 ||
                        configPlayer.botaoVoltar85 ||
                        configPlayer.botaoLegenda ||
                        configPlayer.botaoCaptura ||
                        configPlayer.botaoVelocidade ||
                        botoesInput.isNotEmpty()
                    ) {
                        Spacer(Modifier.height(16.dp))
                        Text(
                            text = "Botões customizados",
                            fontWeight = FontWeight.Bold,
                            color = Color(0xFF06B6D4),
                        )
                        Spacer(Modifier.height(6.dp))
                        if (configPlayer.botaoPular85) {
                            LinhaFaixa(
                                rotulo = "+85s",
                                selecionada = false,
                                onClick = {
                                    menuMaisAberto = false
                                    pular(85)
                                },
                            )
                        }
                        if (configPlayer.botaoVoltar85) {
                            LinhaFaixa(
                                rotulo = "-85s",
                                selecionada = false,
                                onClick = {
                                    menuMaisAberto = false
                                    pular(-85)
                                },
                            )
                        }
                        if (configPlayer.botaoLegenda) {
                            LinhaFaixa(
                                rotulo = "Trocar/desligar legenda",
                                selecionada = false,
                                onClick = {
                                    menuMaisAberto = false
                                    if (!destruido) {
                                        runCatching {
                                            motor.command(
                                                "cycle",
                                                "sub",
                                            )
                                        }
                                    }
                                    aviso = "Legenda trocada"
                                    mostrarControles()
                                },
                            )
                        }
                        if (configPlayer.botaoCaptura) {
                            LinhaFaixa(
                                rotulo = "Captura de tela",
                                selecionada = false,
                                onClick = { capturarTela() },
                            )
                        }
                        if (configPlayer.botaoVelocidade) {
                            LinhaFaixa(
                                rotulo = "Velocidade (1x, 1,5x, 2x)",
                                selecionada = false,
                                onClick = {
                                    velocidade = when (velocidade) {
                                        1f -> 1.5f
                                        1.5f -> 2f
                                        else -> 1f
                                    }
                                    if (!destruido) {
                                        runCatching {
                                            motor.setPropertyDouble(
                                                "speed",
                                                velocidade.toDouble(),
                                            )
                                        }
                                    }
                                    aviso = "Velocidade " +
                                        "${velocidade}x"
                                    mostrarControles()
                                },
                            )
                        }
                        botoesInput.forEach { botao ->
                            LinhaFaixa(
                                rotulo = botao.tecla + " · " +
                                    botao.comando,
                                selecionada = false,
                                onClick = {
                                    menuMaisAberto = false
                                    executarComandoInputConf(
                                        botao.comando,
                                    )
                                },
                            )
                        }
                    }
                    Spacer(Modifier.height(20.dp))
                }
            }
        }

        // Folha de capitulos (auditoria 38): titulo, tempo
        // e destaque no atual; tocar busca pra aquele tempo.
        if (menuCapitulosAberto) {
            ModalBottomSheet(
                onDismissRequest = {
                    menuCapitulosAberto = false
                    mostrarControles()
                },
                containerColor = Color(0xFF171B2B),
                contentColor = Color.White,
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 20.dp, vertical = 8.dp),
                ) {
                    Text(
                        text = "Capítulos do episódio",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                    )
                    Spacer(Modifier.height(12.dp))
                    val atual = capituloAtualIndice(
                        capitulos,
                        posicaoMs / 1000.0,
                    )
                    LazyColumn(modifier = Modifier.heightIn(max = 420.dp)) {
                        items(capitulos, key = { it.indice }) { capitulo ->
                            LinhaFaixa(
                                rotulo = capitulo.titulo + " · " +
                                    formatarTempo(
                                        (capitulo.tempoSeg * 1000).toLong(),
                                    ),
                                selecionada =
                                capitulos.indexOf(capitulo) == atual,
                                onClick = { irParaCapitulo(capitulo) },
                            )
                        }
                    }
                    Spacer(Modifier.height(20.dp))
                }
            }
        }

        if (menuEpisodiosAberto) {
            ModalBottomSheet(
                onDismissRequest = {
                    menuEpisodiosAberto = false
                    mostrarControles()
                },
                containerColor = Color(0xFF171B2B),
                contentColor = Color.White,
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 20.dp, vertical = 8.dp),
                ) {
                    Text(
                        text = animeTitulo?.takeIf { it.isNotBlank() } ?: "Episódios",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Spacer(Modifier.height(12.dp))
                    LazyColumn(modifier = Modifier.heightIn(max = 420.dp)) {
                        items(episodiosLista, key = { it.id }) { episodio ->
                            LinhaEpisodioPlayer(
                                episodio = episodio,
                                atual = episodio.id == episodioId,
                                onClick = {
                                    menuEpisodiosAberto = false
                                    if (episodio.id != episodioId) {
                                        trocarParaEpisodio(episodio)
                                    } else {
                                        mostrarControles()
                                    }
                                },
                            )
                        }
                    }
                    Spacer(Modifier.height(20.dp))
                }
            }
        }

        if (erroPlayer != null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .background(Color(0xE6090B12))
                    .padding(24.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Icon(
                    imageVector = MaterialSymbols.RoundedFilled.Warning,
                    contentDescription = null,
                    tint = Color(0xFF06B6D4),
                    modifier = Modifier.size(56.dp),
                )
                Spacer(Modifier.height(16.dp))
                Text(
                    text = "Não deu pra tocar este vídeo",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    style = MaterialTheme.typography.titleLarge,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = erroPlayer.orEmpty(),
                    color = Color(0xFFB9BED6),
                    style = MaterialTheme.typography.bodyLarge,
                )
                Spacer(Modifier.height(20.dp))
                Box(
                    modifier = Modifier
                        .background(
                            brush = Brush.horizontalGradient(
                                listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                            ),
                            shape = RoundedCornerShape(50),
                        )
                        .clickable { onVoltar() }
                        .padding(horizontal = 24.dp, vertical = 12.dp),
                ) {
                    Text(
                        text = "Voltar e escolher outro servidor",
                        color = Color.White,
                        fontWeight = FontWeight.Bold,
                    )
                }
            }
        }
    }
}

// INKVERSE player Netflix (auditoria 17): pecas visuais sem
// pilula nem circulo de fundo, branco sobre o video; roxo/ciano
// so nos acentos (bolinha da barra, selecao).

// Acao da fileira de baixo e do topo: icone branco com texto
// pequeno embaixo, sem fundo, igual a Netflix.
@Composable
private fun AcaoPlayer(
    texto: String,
    icone: ImageVector,
    onClick: () -> Unit,
) {
    Column(
        modifier = Modifier
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(
            imageVector = icone,
            contentDescription = texto,
            tint = Color.White,
            modifier = Modifier.size(26.dp),
        )
        Spacer(Modifier.height(3.dp))
        Text(
            text = texto,
            color = Color.White,
            style = MaterialTheme.typography.labelSmall,
            maxLines = 1,
        )
    }
}

// Botao de voltar/avancar: seta circular desenhada com os
// segundos dentro, sem circulo de fundo, igual a Netflix. A colecao
// de icones do projeto nao tem replay/forward 10, entao a seta
// e desenhada aqui.
@Composable
private fun BotaoPularDez(segundos: Int, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(72.dp)
            .clickable { onClick() },
        contentAlignment = Alignment.Center,
    ) {
        Canvas(modifier = Modifier.size(52.dp)) {
            // INKVERSE (auditoria 70): ponta calculada
            // do fim do arco, colada nele e apontando
            // no sentido do giro, igual a Netflix. O
            // desenho anterior punha a ponta solta no
            // topo, longe das pontas do arco.
            val traco = 3.5.dp.toPx()
            val margem = 6.5.dp.toPx()
            val arco = Size(
                size.width - margem * 2,
                size.height - margem * 2,
            )
            val sentido = if (segundos < 0) -1.0 else 1.0
            val anguloInicio = -90.0 + sentido * 20.0
            val varredura = sentido * 320.0
            drawArc(
                color = Color.White,
                startAngle = anguloInicio.toFloat(),
                sweepAngle = varredura.toFloat(),
                useCenter = false,
                topLeft = Offset(margem, margem),
                size = arco,
                style = Stroke(width = traco, cap = StrokeCap.Round),
            )
            val centroX = size.width / 2.0
            val centroY = size.height / 2.0
            val raio = arco.width / 2.0
            val anguloFim = Math.toRadians(anguloInicio + varredura)
            val fimX = centroX + raio * cos(anguloFim)
            val fimY = centroY + raio * sin(anguloFim)
            // Direcao do giro no fim do arco (tangente).
            val tangente = anguloFim + sentido * Math.PI / 2.0
            val ponta = 11.dp.toPx().toDouble()
            val pontaX = fimX + ponta * cos(tangente)
            val pontaY = fimY + ponta * sin(tangente)
            val asa = 8.5.dp.toPx().toDouble()
            val aberturaAsa = Math.toRadians(38.0)
            for (lado in listOf(-1.0, 1.0)) {
                val direcaoAsa = tangente + Math.PI +
                    lado * aberturaAsa
                drawLine(
                    color = Color.White,
                    start = Offset(pontaX.toFloat(), pontaY.toFloat()),
                    end = Offset(
                        (pontaX + asa * cos(direcaoAsa)).toFloat(),
                        (pontaY + asa * sin(direcaoAsa)).toFloat(),
                    ),
                    strokeWidth = traco,
                    cap = StrokeCap.Round,
                )
            }
        }
        Text(
            text = (if (segundos < 0) -segundos else segundos).toString(),
            color = Color.White,
            fontWeight = FontWeight.Bold,
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(top = 6.dp),
        )
    }
}

/**
 * Barra de progresso estilo streaming: trilho fino que engrossa
 * ao arrastar, bolinha arrastavel e previa do tempo sobre ela.
 */
@Composable
private fun BarraProgressoStreaming(
    fracao: Float,
    arrastando: Boolean,
    textoPrevia: String,
    miniatura: ImageBitmap? = null,
    onArrastar: (Float) -> Unit,
    onSoltar: () -> Unit,
) {
    BoxWithConstraints(
        modifier = Modifier
            .fillMaxWidth()
            .height(36.dp)
            .pointerInput(Unit) {
                detectTapGestures(
                    onTap = { toque ->
                        onArrastar((toque.x / size.width).coerceIn(0f, 1f))
                        onSoltar()
                    },
                )
            }
            .pointerInput(Unit) {
                detectHorizontalDragGestures(
                    onDragStart = { inicio ->
                        onArrastar((inicio.x / size.width).coerceIn(0f, 1f))
                    },
                    onDragEnd = { onSoltar() },
                    onDragCancel = { onSoltar() },
                    onHorizontalDrag = { mudanca, _ ->
                        onArrastar(
                            (mudanca.position.x / size.width).coerceIn(0f, 1f),
                        )
                    },
                )
            },
        contentAlignment = Alignment.CenterStart,
    ) {
        val largura = maxWidth
        val posicaoBolinha = (largura * fracao.coerceIn(0f, 1f) - 9.dp)
            .coerceIn(0.dp, (largura - 18.dp).coerceAtLeast(0.dp))
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(if (arrastando) 6.dp else 3.dp)
                .background(Color(0x4DFFFFFF), RoundedCornerShape(50)),
        )
        Box(
            modifier = Modifier
                .width(largura * fracao.coerceIn(0f, 1f))
                .height(if (arrastando) 6.dp else 3.dp)
                .background(
                    brush = Brush.horizontalGradient(
                        listOf(Color(0xFF7C3AED), Color(0xFF06B6D4)),
                    ),
                    shape = RoundedCornerShape(50),
                ),
        )
        Box(
            modifier = Modifier
                .offset(x = posicaoBolinha)
                .size(if (arrastando) 20.dp else 16.dp)
                .background(Color(0xFF06B6D4), CircleShape)
                .border(2.dp, Color.White, CircleShape),
        )
        if (arrastando) {
            // INKVERSE (auditoria 65): previa acima da
            // bolinha com a imagem do quadro e o tempo
            // embaixo, igual a Netflix; sem imagem (torrent,
            // servidor local, DASH ou fonte que nao
            // entregou o quadro), so o tempo, como antes.
            val larguraPrevia = if (miniatura != null) {
                168.dp
            } else {
                64.dp
            }
            Column(
                modifier = Modifier
                    .offset(
                        x = (
                            posicaoBolinha -
                                larguraPrevia / 2 + 9.dp
                            )
                            .coerceIn(
                                0.dp,
                                (largura - larguraPrevia)
                                    .coerceAtLeast(0.dp),
                            ),
                        y = if (miniatura != null) {
                            (-132).dp
                        } else {
                            (-30).dp
                        },
                    )
                    .background(
                        Color(0xE6171B2B),
                        RoundedCornerShape(10.dp),
                    )
                    .border(
                        1.dp,
                        Color(0x337C3AED),
                        RoundedCornerShape(10.dp),
                    )
                    .padding(4.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                if (miniatura != null) {
                    Image(
                        bitmap = miniatura,
                        contentDescription = null,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier
                            .size(width = 160.dp, height = 90.dp)
                            .clip(RoundedCornerShape(7.dp)),
                    )
                }
                Text(
                    text = textoPrevia,
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
    }
}

@Composable
private fun LinhaEpisodioPlayer(
    episodio: EpisodioSalvo,
    atual: Boolean,
    onClick: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp)
            .background(
                if (atual) Color(0x337C3AED) else Color.Transparent,
                RoundedCornerShape(12.dp),
            )
            .clickable { onClick() }
            .padding(horizontal = 12.dp, vertical = 10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = episodio.nome.ifBlank { "Episódio" },
                    color = if (atual) Color(0xFF06B6D4) else Color.White,
                    fontWeight = if (atual) FontWeight.Bold else FontWeight.Normal,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    text = when {
                        atual -> "Tocando agora"
                        episodio.assistido -> "Assistido"
                        episodio.posicaoMs > 0 ->
                            "Continuar de " + formatarTempo(episodio.posicaoMs)
                        else -> "Não assistido"
                    },
                    color = Color(0xFFB9BED6),
                    style = MaterialTheme.typography.bodySmall,
                )
            }
            if (episodio.assistido) {
                Icon(
                    imageVector = MaterialSymbols.Rounded.Check,
                    contentDescription = "Assistido",
                    tint = Color(0xFF06B6D4),
                    modifier = Modifier.size(22.dp),
                )
            }
        }
        if (episodio.duracaoMs > 0 && episodio.posicaoMs > 0) {
            Spacer(Modifier.height(6.dp))
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(3.dp)
                    .background(Color(0x33FFFFFF), RoundedCornerShape(50)),
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth(
                            (episodio.posicaoMs.toFloat() / episodio.duracaoMs)
                                .coerceIn(0f, 1f),
                        )
                        .height(3.dp)
                        .background(Color(0xFF06B6D4), RoundedCornerShape(50)),
                )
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

// INKVERSE (auditoria 37): proporcao pelas propriedades do
// MPV. Ajustar mantem a proporcao com tarjas; preencher usa
// panscan pra cortar as bordas; esticar desliga o keepaspect
// e deforma ate encher a tela.
private fun aplicarProporcao(motor: MPV, modo: String) {
    runCatching {
        when (modo) {
            "preencher" -> {
                motor.setPropertyString("keepaspect", "yes")
                motor.setPropertyDouble("panscan", 1.0)
            }
            "esticar" -> {
                motor.setPropertyString("keepaspect", "no")
                motor.setPropertyDouble("panscan", 0.0)
            }
            else -> {
                motor.setPropertyString("keepaspect", "yes")
                motor.setPropertyDouble("panscan", 0.0)
            }
        }
    }
}

private fun rotuloProporcao(modo: String): String {
    return when (modo) {
        "preencher" -> "Preencher"
        "esticar" -> "Esticar"
        else -> "Ajustar"
    }
}

// Captura vai pra Pictures/INKVERSE pelo MediaStore, sem
// permissao ampla no Android atual; aparelho antigo guarda
// na pasta do app (auditoria 37).
private fun salvarCapturaNaGaleria(context: Context, arquivo: File): Boolean {
    return runCatching {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val valores = ContentValues().apply {
                put(MediaStore.MediaColumns.DISPLAY_NAME, arquivo.name)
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
            context.contentResolver.openOutputStream(destino)?.use { saida ->
                arquivo.inputStream().use { entrada ->
                    entrada.copyTo(saida)
                }
            } ?: return@runCatching false
            true
        } else {
            val pasta = File(
                context.getExternalFilesDir(Environment.DIRECTORY_PICTURES),
                "INKVERSE",
            )
            pasta.mkdirs()
            arquivo.copyTo(File(pasta, arquivo.name), overwrite = true)
            true
        }
    }.getOrDefault(false)
}

// INKVERSE (auditoria 45): leitura do estado do motor de
// uma vez so, feita fora da thread principal no ciclo de
// estado do player. capitulosLidos so vem quando era hora
// de ler os capitulos; null = nao leu neste ciclo.
private data class LeituraMotorPlayer(
    val duracaoSeg: Double,
    val posicaoSeg: Double,
    val pausado: Boolean,
    val pausadoCache: Boolean,
    val terminou: Boolean,
    val capitulosLidos: List<CapituloPlayer>?,
)

// INKVERSE (auditoria 38): capitulo do MPV, ja com o tipo
// reconhecido pelo titulo ("abertura", "encerramento" ou
// null quando o titulo nao indica nenhum dos dois).
private data class CapituloPlayer(
    val indice: Int,
    val titulo: String,
    val tempoSeg: Double,
    val tipo: String?,
)

// Le os capitulos de chapter-list/N/... , mesmo padrao de
// track-list (a lib nao expoe node). Titulo vazio vira
// "Capitulo N"; capitulo sem tempo e pulado, sem derrubar
// a leitura dos outros.
private fun lerCapitulos(motor: MPV): List<CapituloPlayer> {
    val capitulos = mutableListOf<CapituloPlayer>()
    runCatching {
        val total = (motor.getPropertyInt("chapter-list/count") ?: 0)
            .coerceIn(0, 200)
        for (indice in 0 until total) {
            val tempo = motor.getPropertyDouble(
                "chapter-list/$indice/time",
            ) ?: continue
            if (tempo < 0) continue
            val tituloBruto = motor.getPropertyString(
                "chapter-list/$indice/title",
            )?.trim().orEmpty()
            val titulo = tituloBruto.ifBlank {
                "Capítulo " + (indice + 1)
            }
            capitulos.add(
                CapituloPlayer(
                    indice = indice,
                    titulo = titulo,
                    tempoSeg = tempo,
                    tipo = tipoCapitulo(tituloBruto),
                ),
            )
        }
    }
    return capitulos.sortedBy { it.tempoSeg }
}

// INKVERSE (auditoria 45): padroes do titulo de capitulo
// compilados uma vez so, e nao a cada capitulo lido.
private val regexSeparadorCapitulo = Regex("[^a-z0-9]+")
private val regexAberturaCapitulo = Regex("op[0-9]*")
private val regexEncerramentoCapitulo = Regex("ed[0-9]*")

// Reconhece abertura/encerramento pelo titulo, por palavra
// inteira: OP, opening, intro e abertura; ED, ending e
// encerramento (com numero colado, tipo OP1/ED2). Palavra
// inteira evita falso positivo em titulo comum, tipo
// "Episode" ou "Introducao" nao contam.
private fun tipoCapitulo(titulo: String): String? {
    if (titulo.isBlank()) return null
    val palavras = titulo.lowercase()
        .split(regexSeparadorCapitulo)
        .filter { it.isNotEmpty() }
    val abertura = palavras.any { palavra ->
        palavra in setOf("opening", "intro", "abertura") ||
            palavra.matches(regexAberturaCapitulo)
    }
    if (abertura) return "abertura"
    val encerramento = palavras.any { palavra ->
        palavra in setOf("ending", "encerramento") ||
            palavra.matches(regexEncerramentoCapitulo)
    }
    return if (encerramento) "encerramento" else null
}

// Posicao do capitulo atual na lista ordenada, ou -1 se a
// reproducao ainda esta antes do primeiro capitulo.
private fun capituloAtualIndice(
    capitulos: List<CapituloPlayer>,
    posicaoSeg: Double,
): Int {
    var atual = -1
    capitulos.forEachIndexed { posicao, capitulo ->
        if (capitulo.tempoSeg <= posicaoSeg + 0.5) atual = posicao
    }
    return atual
}

// Destino do pulo por capitulo: fim do capitulo de
// abertura/encerramento atual, ou do proximo se ele comeca
// em ate 2 min (prologo antes da abertura). Encerramento como
// ultimo capitulo pula pro fim do episodio. Sem capitulo
// reconhecido devolve null e o botao usa o avanco
// configurado, igual a antes do pacote.
private fun destinoPuloCapitulo(
    capitulos: List<CapituloPlayer>,
    posicaoSeg: Double,
    duracaoSeg: Double,
): Pair<Double, String>? {
    if (capitulos.isEmpty()) return null
    val atual = capituloAtualIndice(capitulos, posicaoSeg)
    for (posicao in listOf(atual, atual + 1)) {
        val capitulo = capitulos.getOrNull(posicao) ?: continue
        val tipo = capitulo.tipo ?: continue
        if (posicao == atual + 1 &&
            capitulo.tempoSeg - posicaoSeg > 120.0
        ) {
            continue
        }
        val proximo = capitulos.getOrNull(posicao + 1)
        val destino = proximo?.tempoSeg ?: when {
            duracaoSeg > capitulo.tempoSeg + 2 -> duracaoSeg - 1
            else -> return null
        }
        if (destino > posicaoSeg + 1) return destino to tipo
    }
    return null
}

/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */
private data class FaixaPlayer(
    val id: Int,
    val rotulo: String,
    val selecionada: Boolean,
)

/**
 * Le audio e legenda de track-list/N/... (a lib nao expoe node).
 * Propriedade que some no meio da leitura so pula a faixa.
 */
private fun lerFaixas(motor: MPV): Pair<List<FaixaPlayer>, List<FaixaPlayer>> {
    val audios = mutableListOf<FaixaPlayer>()
    val legendas = mutableListOf<FaixaPlayer>()
    runCatching {
        val total = motor.getPropertyInt("track-list/count") ?: 0
        for (indice in 0 until total) {
            val tipo = motor.getPropertyString("track-list/$indice/type")
                ?: continue
            if (tipo != "audio" && tipo != "sub") continue
            val id = motor.getPropertyInt("track-list/$indice/id") ?: continue
            val idioma = motor.getPropertyString("track-list/$indice/lang")
                ?.takeIf { it.isNotBlank() }
            val tituloFaixa = motor.getPropertyString("track-list/$indice/title")
                ?.takeIf { it.isNotBlank() }
            val externa =
                motor.getPropertyBoolean("track-list/$indice/external") == true
            val selecionada =
                motor.getPropertyBoolean("track-list/$indice/selected") == true
            val nome = listOfNotNull(tituloFaixa, idioma?.uppercase())
                .joinToString(" · ")
                .ifBlank {
                    if (tipo == "audio") "Áudio $id" else "Legenda $id"
                }
            val rotulo = if (externa) "$nome (externa)" else nome
            val faixa = FaixaPlayer(id, rotulo, selecionada)
            if (tipo == "audio") audios.add(faixa) else legendas.add(faixa)
        }
    }
    return audios to legendas
}

@Composable
private fun LinhaFaixa(rotulo: String, selecionada: Boolean, onClick: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp)
            .background(
                if (selecionada) Color(0x337C3AED) else Color.Transparent,
                RoundedCornerShape(12.dp),
            )
            .clickable { onClick() }
            .padding(horizontal = 14.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            text = rotulo,
            color = if (selecionada) Color.White else Color(0xFFB9BED6),
            fontWeight = if (selecionada) FontWeight.Bold else FontWeight.Normal,
            modifier = Modifier.weight(1f),
        )
        if (selecionada) {
            Icon(
                imageVector = MaterialSymbols.Rounded.Check,
                contentDescription = "Selecionada",
                tint = Color(0xFF06B6D4),
                modifier = Modifier.size(22.dp),
            )
        }
    }
}

/** Link colado so vale http/https com host, content:// ou file://. */
private fun validarLinkVideo(link: String): Uri? {
    val texto = link.trim()
    if (texto.isEmpty() || texto.any { it.isWhitespace() }) return null
    val uri = runCatching { texto.toUri() }.getOrNull() ?: return null
    return when (uri.scheme?.lowercase()) {
        "http", "https" -> uri.takeIf { !it.host.isNullOrBlank() }
        "content", "file", "magnet" -> uri
        else -> null
    }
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

// INKVERSE (auditoria 52): leitura defensiva dos extras
// que a fonte manda no video. Qualquer formato estranho
// vira lista vazia e o episodio toca do jeito de antes;
// nada daqui pode derrubar o player.
private fun lerMpvArgs(
    json: String?,
): List<Pair<String, String>> {
    if (json.isNullOrBlank()) return emptyList()
    return try {
        val lista = JSONArray(json)
        (0 until lista.length()).mapNotNull { indice ->
            val item = lista.optJSONObject(indice)
                ?: return@mapNotNull null
            val chave = item.optString("chave")
            if (chave.isBlank()) {
                null
            } else {
                chave to item.optString("valor")
            }
        }
    } catch (e: Exception) {
        emptyList()
    }
}

private fun lerTimestamps(
    json: String?,
): List<Triple<Double, Double, String>> {
    if (json.isNullOrBlank()) return emptyList()
    return try {
        val lista = JSONArray(json)
        (0 until lista.length()).mapNotNull { indice ->
            val item = lista.optJSONObject(indice)
                ?: return@mapNotNull null
            val inicio = item.optDouble("inicio", -1.0)
            val fim = item.optDouble("fim", -1.0)
            if (inicio < 0 || fim <= inicio) {
                null
            } else {
                Triple(inicio, fim, item.optString("tipo"))
            }
        }
    } catch (e: Exception) {
        emptyList()
    }
}

// Destino do pulo pelos tempos da fonte: so vale se a
// posicao esta dentro do trecho de abertura ou
// encerramento (com folga de 2s antes) e o destino nao
// passa do fim do episodio.
private fun destinoPuloTimestamps(
    timestamps: List<Triple<Double, Double, String>>,
    posicaoSeg: Double,
    duracaoSeg: Double,
): Pair<Double, String>? {
    for ((inicio, fim, tipo) in timestamps) {
        val rotulo = when (tipo) {
            "Opening", "MixedOp" -> "abertura"
            "Ending" -> "encerramento"
            else -> continue
        }
        if (posicaoSeg < inicio - 2.0 || posicaoSeg >= fim) {
            continue
        }
        if (duracaoSeg > 0 && fim >= duracaoSeg) continue
        return fim to rotulo
    }
    return null
}

// INKVERSE (auditoria 67): mesma gravacao de
// historico/posicao do salvarPosicao, mas com os
// valores ja lidos (os da TV ao transmitir).
private fun salvarPosicaoValores(
    context: Context,
    uri: Uri,
    posicaoMs: Long,
    duracaoMs: Long,
    animeId: Long = -1L,
    episodioId: Long = -1L,
) {
    if (modoAnonimoAtivo(context)) return
    if (duracaoMs <= 0) return
    val terminou = posicaoMs >= duracaoMs - 5000
    context.getSharedPreferences("inkverse_videos", 0).edit()
        .putLong("ms:$uri", if (terminou) 0L else posicaoMs)
        .apply()
    if (terminou && episodioId >= 0) {
        runCatching {
            AnimeDownloads.apagarSeAssistido(context, episodioId)
        }
    }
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

private fun salvarPosicao(
    context: Context,
    uri: Uri,
    motor: MPV,
    animeId: Long = -1L,
    episodioId: Long = -1L,
) {
    // Pacote 35: em modo anonimo nada daqui grava — nem a
    // posicao do inkverse_videos, nem historico/assistido/
    // posicao no banco, nem apagar o download ao terminar.
    // O avanco automatico nao passa por aqui pra avancar (so
    // chama salvar antes), entao ele continua avancando.
    if (modoAnonimoAtivo(context)) return
    val posicaoMs = (
        runCatching {
            motor.getPropertyDouble("time-pos")
        }.getOrNull() ?: 0.0
        ).let { (it * 1000).toLong() }
    val duracaoMs = (
        runCatching {
            motor.getPropertyDouble("duration")
        }.getOrNull() ?: 0.0
        ).let { (it * 1000).toLong() }
    if (duracaoMs <= 0) return
    val terminou = posicaoMs >= duracaoMs - 5000
    context.getSharedPreferences("inkverse_videos", 0).edit()
        .putLong("ms:$uri", if (terminou) 0L else posicaoMs)
        .apply()
    // Terminou de assistir: o motor apaga o download se a
    // preferencia de apagar depois de assistir estiver ligada.
    if (terminou && episodioId >= 0) {
        runCatching {
            AnimeDownloads.apagarSeAssistido(context, episodioId)
        }
    }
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

/** URL da lib 17 esperando o servidor local da fonte subir. */
private fun usaPlaceholderLocal(url: String): Boolean {
    return url.contains("localhost:1") || url.contains("127.0.0.1:1")
}

/** Troca o placeholder localhost:1 pela porta real do servidor. */
private fun trocarPlaceholderLocal(url: String, porta: Int): String {
    return url
        .replace("http://localhost:1", "http://localhost:$porta")
        .replace("http://127.0.0.1:1", "http://127.0.0.1:$porta")
        .replace("https://localhost:1", "http://localhost:$porta")
        .replace("https://127.0.0.1:1", "http://127.0.0.1:$porta")
}
