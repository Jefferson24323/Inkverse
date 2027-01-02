// Adapted from https://github.com/salmanbappi/AniZen
// Copyright AniZen/Aniyomi contributors, Apache License 2.0
// Player engine: mpv via aniyomi-mpv-lib (MIT), mpv itself GPL/LGPL.
package eu.kanade.tachiyomi.ui.player

import android.app.PictureInPictureParams
import android.content.Context
import android.content.Intent
import android.content.pm.ActivityInfo
import android.content.pm.PackageManager
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.Rational
import android.view.KeyEvent
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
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
import androidx.compose.foundation.layout.Column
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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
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
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Density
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
import eu.kanade.tachiyomi.data.library.MedicoesDesempenho
import eu.kanade.tachiyomi.torrentServer.TorrentServerApi
import eu.kanade.tachiyomi.ui.browse.anime.AnimeBanco
import eu.kanade.tachiyomi.ui.browse.anime.AnimeDownloads
import eu.kanade.tachiyomi.ui.browse.anime.AnimeFontes
import eu.kanade.tachiyomi.ui.browse.anime.ContadorDadosMoveis
import eu.kanade.tachiyomi.ui.browse.anime.EpisodioSalvo
import eu.kanade.tachiyomi.ui.browse.anime.VideoEscolhivel
import eu.kanade.tachiyomi.ui.browse.anime.audiosDoVideoJson
import eu.kanade.tachiyomi.ui.browse.anime.baixarProximosTresAutomatico
import eu.kanade.tachiyomi.ui.browse.anime.listarVideosEpisodioAtual
import eu.kanade.tachiyomi.ui.browse.anime.mensagemErroFonte
import eu.kanade.tachiyomi.ui.browse.anime.modoAnonimoAtivo
import eu.kanade.tachiyomi.ui.browse.anime.mpvArgsDoVideoJson
import eu.kanade.tachiyomi.ui.browse.anime.qualidadeDoVideo
import eu.kanade.tachiyomi.ui.browse.anime.qualidadeEfetivaPelaInternet
import eu.kanade.tachiyomi.ui.browse.anime.resolverEpisodioVizinho
import eu.kanade.tachiyomi.ui.browse.anime.timestampsDoVideoJson
import `is`.xyz.mpv.MPV
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import mihon.icons.materialsymbols.MaterialSymbols
import mihon.icons.materialsymbols.automirroredrounded.ArrowBack
import mihon.icons.materialsymbols.automirroredrounded.FormatListBulleted
import mihon.icons.materialsymbols.rounded.Block
import mihon.icons.materialsymbols.rounded.MoreVert
import mihon.icons.materialsymbols.rounded.Schedule
import mihon.icons.materialsymbols.rounded.SkipNext
import mihon.icons.materialsymbols.roundedfilled.Pause
import mihon.icons.materialsymbols.roundedfilled.PlayArrow
import mihon.icons.materialsymbols.roundedfilled.Warning
import tachiyomi.core.common.i18n.stringResource
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.io.File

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
        // INKVERSE pacote 285: com a opcao ligada, a
        // janela fica fora da area do recorte da
        // camera e o video nao passa sobre ele (pode
        // criar tarja preta na borda). Desligada, nao
        // mexe na janela: abertura igual a antes.
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P &&
            PlayerPreferencias.evitarRecorteTela(this)
        ) {
            val atributos = window.attributes
            atributos.layoutInDisplayCutoutMode =
                WindowManager.LayoutParams
                    .LAYOUT_IN_DISPLAY_CUTOUT_MODE_NEVER
            window.attributes = atributos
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
        val alternativasIniciais =
            lerAlternativas(intent?.getStringExtra(EXTRA_ALTERNATIVAS))
        setContent {
            MaterialTheme(
                colorScheme = darkColorScheme(
                    primary = Color(0xFF7C3AED),
                    secondary = Color(0xFF06B6D4),
                    background = Color(0xFF090B12),
                    surface = Color(0xFF171B2B),
                ),
            ) {
                // INKVERSE pacote 168 (item 54 do PDF):
                // textos e botoes maiores no player. A escala
                // entra na densidade so desta tela: botoes,
                // textos, barra de tempo, botoes customizados,
                // folhas e alvos de toque crescem juntos na
                // mesma proporcao. O video (AndroidView em
                // tela cheia) e os gestos em pixels nao mudam;
                // "normal" mantem a densidade de sempre.
                val escalaControles = PlayerPreferencias
                    .escalaControles(
                        PlayerPreferencias.tamanhoControles(this),
                    )
                val densidade = LocalDensity.current
                CompositionLocalProvider(
                    LocalDensity provides Density(
                        density = densidade.density * escalaControles,
                        fontScale = densidade.fontScale,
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
                        alternativasIniciais = alternativasIniciais,
                        ordemCrescente = ordemCrescenteInicial,
                        fonteId = fonteIdInicial,
                        onVoltar = { finish() },
                    )
                }
            }
        }
    }

    // INKVERSE pacote 293: teclas do player.
    // Espaco, play/pause, centro do direcional,
    // Enter e botao A pausam e retomam; setas,
    // L1/R1 e voltar/avancar pulam 10 segundos.
    override fun onKeyDown(
        keyCode: Int,
        event: KeyEvent?,
    ): Boolean {
        when (keyCode) {
            KeyEvent.KEYCODE_SPACE,
            KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE,
            KeyEvent.KEYCODE_DPAD_CENTER,
            KeyEvent.KEYCODE_ENTER,
            KeyEvent.KEYCODE_NUMPAD_ENTER,
            KeyEvent.KEYCODE_BUTTON_A,
            -> {
                val alternar = aoAlternarPausaTecla
                    ?: return super.onKeyDown(keyCode, event)
                if ((event?.repeatCount ?: 0) == 0) {
                    alternar()
                }
                return true
            }
            KeyEvent.KEYCODE_DPAD_LEFT,
            KeyEvent.KEYCODE_BUTTON_L1,
            KeyEvent.KEYCODE_MEDIA_REWIND,
            -> {
                val pular = aoPularTecla
                    ?: return super.onKeyDown(keyCode, event)
                pular(-10)
                return true
            }
            KeyEvent.KEYCODE_DPAD_RIGHT,
            KeyEvent.KEYCODE_BUTTON_R1,
            KeyEvent.KEYCODE_MEDIA_FAST_FORWARD,
            -> {
                val pular = aoPularTecla
                    ?: return super.onKeyDown(keyCode, event)
                pular(10)
                return true
            }
        }
        return super.onKeyDown(keyCode, event)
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
                    .setAspectRatio(
                        if (dimensoesAgora.first > 0 &&
                            dimensoesAgora.second > 0
                        ) {
                            Rational(
                                dimensoesAgora.first,
                                dimensoesAgora.second,
                            )
                        } else {
                            Rational(16, 9)
                        },
                    )
                    .build(),
            )
        }
    }

    companion object {
        // Atualizado pelo player a cada meio segundo; o PiP
        // automatico so entra com o episodio tocando.
        @Volatile
        var tocandoAgora: Boolean = false

        // INKVERSE pacote 252: dimensoes do video atual pro
        // PiP (manual e automatico) usar a proporcao real.
        @Volatile
        var dimensoesAgora: Pair<Int, Int> = 0 to 0

        // INKVERSE pacote 293: pontes das teclas do
        // player (teclado e controle de jogo, ideia
        // do Kototoro, Apache 2.0, codigo proprio).
        // Registradas enquanto o player esta na tela
        // e limpas ao sair; nulas, a tecla volta pro
        // sistema.
        @Volatile
        var aoAlternarPausaTecla: (() -> Unit)? = null

        @Volatile
        var aoPularTecla: ((Int) -> Unit)? = null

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
        const val EXTRA_ALTERNATIVAS = "inkverse_player_alternativas"
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun PlayerInkverse(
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
    alternativas: List<AlternativaVideoPlayer> = emptyList(),
    urlsTentadas: Set<String> = emptySet(),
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
    // INKVERSE pacote 286: escurecimento alem do
    // minimo (brilho negativo do Aniyomi, codigo
    // proprio). 0 = sem camada; ate 0.7 de preto
    // sobre o video, controles por cima.
    var escurecimento286 by remember {
        mutableFloatStateOf(0f)
    }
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
    // INKVERSE pacote 259: folha HQ de
    // servidores/qualidades dentro do player.
    var menuQualidadeAberto by remember { mutableStateOf(false) }
    var alternativasQualidade by remember(uri) {
        mutableStateOf(alternativas)
    }
    var carregandoQualidade by remember(uri) {
        mutableStateOf(false)
    }
    var erroQualidade by remember(uri) {
        mutableStateOf<String?>(null)
    }
    var tentandoOutroServidor by remember(uri) {
        mutableStateOf(false)
    }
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
    // INKVERSE pacote 347: guarda do adaptativo,
    // pra reaplicar uma vez quando a altura do
    // video chega.
    var anime4kAdaptado347 by remember(uri) {
        mutableStateOf(false)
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
    // INKVERSE pacote 252: video vertical em pe automatico.
    // verticalAtivo persiste entre episodios pra restaurar
    // ao voltar pra um deitado; girarManual (botao girar)
    // ganha do automatico neste episodio.
    var verticalAtivo by remember { mutableStateOf(false) }
    var girarManual by remember(uri) { mutableStateOf(false) }
    var proporcaoAntesVertical by remember {
        mutableStateOf(configPlayer.proporcaoTela)
    }
    var dimensoesVideo by remember(uri) {
        mutableStateOf(0 to 0)
    }
    var videoDesligado by remember { mutableStateOf(false) }
    var controlesTravados by remember { mutableStateOf(false) }
    var mostrarDesbloquear by remember { mutableStateOf(false) }
    var faixasAudio by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }
    var faixasLegenda by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }
    var legendaDesligada by remember { mutableStateOf(false) }
    // INKVERSE (sugestoes 8): chave da memoria de faixa
    // deste anime e marca de troca manual neste
    // episodio (troca manual ganha da memoria).
    val chaveFaixasAnime = remember(fonteId, animeUrl, animeId) {
        PlayerPreferencias.chaveFaixasAnime(
            fonteId,
            animeUrl,
            animeId,
        )
    }
    var faixaManual by remember(uri) { mutableStateOf(false) }
    // INKVERSE (sugestoes 9): atraso do audio deste
    // episodio, em milissegundos; comeca no padrao
    // das Configuracoes e o lembrado do anime entra
    // por cima ao abrir.
    var atrasoAudioMs by remember(uri) {
        mutableStateOf(configPlayer.atrasoAudioMs)
    }
    // INKVERSE (sugestoes 10): pontos do repetir
    // trecho A-B deste episodio, em milissegundos.
    // Por uri: trocar de episodio nasce desligado.
    var repeticaoAMs by remember(uri) {
        mutableStateOf<Long?>(null)
    }
    var repeticaoBMs by remember(uri) {
        mutableStateOf<Long?>(null)
    }
    // INKVERSE (sugestoes 12): modo noite de
    // volume; comeca no padrao das Configuracoes
    // e troca na hora em Mais opcoes.
    var modoNoiteVolume by remember {
        mutableStateOf(configPlayer.modoNoiteVolume)
    }
    // INKVERSE (sugestoes 13): gravar trecho em GIF.
    // gravandoGif trava outra gravacao ao mesmo tempo;
    // trechoGifUri abre a oferta de compartilhar.
    var gravandoGif by remember { mutableStateOf(false) }
    var cancelarGif by remember { mutableStateOf(false) }
    var trechoGifUri by remember {
        mutableStateOf<Uri?>(null)
    }
    // INKVERSE (sugestoes 14): legenda de arquivo do
    // celular aplicada neste episodio e a trava
    // enquanto o arquivo e copiado e conferido.
    var legendaArquivoNome by remember(uri) {
        mutableStateOf<String?>(null)
    }
    var carregandoLegendaArquivo by remember {
        mutableStateOf(false)
    }
    // INKVERSE pacote 172 (item 15 do PDF): legenda da
    // internet (OpenSubtitles) neste episodio.
    var buscandoLegendaInternet by remember(uri) {
        mutableStateOf(false)
    }
    var baixandoLegendaInternet by remember(uri) {
        mutableStateOf(false)
    }
    var erroLegendaInternet by remember(uri) {
        mutableStateOf<String?>(null)
    }
    var resultadosLegendaInternet by remember(uri) {
        mutableStateOf<List<LegendaInternet>>(emptyList())
    }
    var buscouLegendaInternet by remember(uri) {
        mutableStateOf(false)
    }
    var emPip by remember { mutableStateOf(false) }
    var estavaTocandoAntesDeParar by remember { mutableStateOf(false) }
    // INKVERSE (sugestoes 4): video desligado so enquanto
    // o audio toca com a tela apagada/em segundo plano.
    var videoPausadoSegundoPlano by remember { mutableStateOf(false) }
    var retomarAoGanharFoco by remember { mutableStateOf(false) }
    var episodiosLista by remember {
        mutableStateOf<List<EpisodioSalvo>>(emptyList())
    }
    var trocandoEpisodio by remember { mutableStateOf(false) }
    var erroTroca by remember { mutableStateOf<String?>(null) }
    // INKVERSE pacote 348: proximo episodio
    // ja resolvido perto do fim, com a hora
    // em que resolveu. So servidor e
    // qualidade prontos: nada baixa, nada
    // marca assistido e nada vai pro
    // historico antes da troca.
    var proximoPreCarregado348 by remember(uri) {
        mutableStateOf<Pair<Long, VideoEscolhivel>?>(null)
    }
    var preCarregadoEm348 by remember(uri) {
        mutableLongStateOf(0L)
    }
    var contagemProximo by remember { mutableStateOf<Int?>(null) }
    // INKVERSE (sugestoes 7): episodios terminados em
    // sequencia avancando sozinho, nesta sessao do
    // player; ao atingir o limite configurado, pergunta
    // se ainda esta assistindo antes do proximo.
    var episodiosSeguidos by remember { mutableStateOf(0) }
    var perguntarAssistindo by remember { mutableStateOf(false) }
    // INKVERSE (auditoria 45): pulo pedido enquanto o
    // episodio ainda carrega (toque duplo no inicio).
    // O seek do MPV antes da duracao conhecida se perde,
    // entao o pulo fica guardado e vale assim que a
    // duracao chega, no ciclo de estado abaixo.
    var puloPendenteSeg by remember { mutableStateOf(0) }
    // INKVERSE pacote 270: pulo em andamento.
    // destinoPuloMs e pra onde ele pulou,
    // posicaoAntesPuloMs e de onde saiu (pra
    // voltar se o ponto nao carregar e pra nao
    // salvar destino nao carregado), inicioPuloMs
    // marca o prazo e voltandoDoPulo distingue a
    // volta automatica do pulo dele.
    var buscandoPulo by remember { mutableStateOf(false) }
    var destinoPuloMs by remember { mutableLongStateOf(0L) }
    var posicaoAntesPuloMs by remember {
        mutableLongStateOf(0L)
    }
    var inicioPuloMs by remember { mutableLongStateOf(0L) }
    var voltandoDoPulo by remember { mutableStateOf(false) }
    var trabalhoPulo by remember { mutableStateOf<Job?>(null) }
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
        // INKVERSE pacote 162: amostra do contador
        // de dados moveis junto do salvamento da
        // posicao, pra creditar o streaming na rede
        // ativa (a amostra se limita a cada 10s).
        ContadorDadosMoveis.amostrar(context)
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
        } else if (buscandoPulo) {
            // INKVERSE pacote 270: no meio do pulo,
            // salva de onde ele saiu; o destino so
            // vira posicao depois de carregar.
            runCatching {
                salvarPosicaoValores(
                    context,
                    uri,
                    posicaoAntesPuloMs,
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

    // INKVERSE pacote 270: caminho unico de todo
    // pulo no celular. A posicao anda na hora, o
    // comando pro MPV roda fora da thread da tela
    // e toques seguidos juntam num destino so
    // (o respiro de 120ms cancela o pedido
    // anterior), em vez de enfileirar seek em
    // cima de seek esperando o demuxer. O prazo
    // e a volta ficam no ciclo de estado.
    fun executarPulo(destinoMs: Long, voltando: Boolean = false) {
        if (destruido || duracaoMs <= 0) return
        val destino = destinoMs.coerceIn(0L, duracaoMs)
        if (!buscandoPulo && !voltando) {
            posicaoAntesPuloMs = posicaoMs
        }
        voltandoDoPulo = voltando
        buscandoPulo = true
        destinoPuloMs = destino
        inicioPuloMs = System.currentTimeMillis()
        posicaoMs = destino
        // A miniatura da barra nao disputa rede com
        // o seek ao soltar o dedo.
        extratorMiniatura.novoPedido()
        trabalhoPulo?.cancel()
        trabalhoPulo = escopoTroca.launch {
            delay(120)
            withContext(Dispatchers.IO) {
                if (!destruido) {
                    runCatching {
                        motor.command(
                            "seek",
                            (destino / 1000.0).toString(),
                            "absolute",
                        )
                    }
                }
            }
        }
    }

    // Buscar pra um tempo em segundos, na TV ou no
    // celular, conforme onde o episodio esta tocando.
    fun buscarParaSegundos(segundos: Double) {
        if (castAtivo) {
            controladorCast.buscar((segundos * 1000).toLong())
        } else {
            executarPulo((segundos * 1000).toLong())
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
    // INKVERSE pacote 157 (item 36 do PDF): baixar
    // automaticamente os proximos 3 episodios. So com a
    // opcao ligada nas opcoes de Downloads de anime
    // (nasce desligada) e fora do modo anonimo; a fila,
    // o Wi-Fi e os limites sao os que ja existem, e
    // quem ja esta baixado ou na fila nao duplica. Roda
    // fora da thread da tela e falha nao aparece nem
    // trava o episodio tocando.
    LaunchedEffect(episodiosLista, episodioId, modoAnonimo) {
        val urlAnime = animeUrl
        if (modoAnonimo || episodiosLista.isEmpty() ||
            urlAnime.isNullOrBlank()
        ) {
            return@LaunchedEffect
        }
        try {
            withContext(Dispatchers.IO) {
                baixarProximosTresAutomatico(
                    context = context,
                    fonteId = fonteId,
                    animeId = animeId,
                    animeUrl = urlAnime,
                    animeTitulo = animeTitulo.orEmpty(),
                    episodios = episodiosLista,
                    episodioAtualId = episodioId,
                    servidorPreferido = servidorPreferido,
                    qualidadePreferida = qualidadePreferida
                        ?: configPlayer.qualidadePreferidaPadrao
                            .takeIf { it > 0 },
                )
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (e: Throwable) {
            // Automatico silencioso: erro aqui nunca
            // aparece no player.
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

    // INKVERSE pacote 348: pre-carregar o
    // proximo episodio igual ao AniZen,
    // desligado por padrao. Nos ultimos
    // 90 segundos, tocando e fora do modo
    // anonimo, resolve servidor e qualidade
    // do proximo em segundo plano pra troca
    // entrar sem esperar a fonte. So no
    // Wi-Fi respeita a rede sem limite.
    // Falha fica silenciosa e a troca resolve
    // do jeito de sempre.
    val pertoDoFim348 = duracaoMs > 0 &&
        posicaoMs >= duracaoMs - 90_000L
    LaunchedEffect(
        pertoDoFim348,
        proximoEpisodio?.id,
        pausado,
        modoAnonimo,
    ) {
        val proximo = proximoEpisodio
            ?: return@LaunchedEffect
        val urlAnime = animeUrl
        if (!pertoDoFim348 || pausado || modoAnonimo ||
            destruido || trocandoEpisodio ||
            urlAnime.isNullOrBlank()
        ) {
            return@LaunchedEffect
        }
        val modo = configPlayer.preCarregarProximoModo
        if (modo == 0) return@LaunchedEffect
        if (modo == 1 &&
            !AnimeDownloads.emWifiOuCabo(context)
        ) {
            return@LaunchedEffect
        }
        if (proximoPreCarregado348?.first == proximo.id &&
            System.currentTimeMillis() - preCarregadoEm348 <
            600_000L
        ) {
            return@LaunchedEffect
        }
        try {
            val escolhido = withContext(Dispatchers.IO) {
                resolverEpisodioVizinho(
                    context = context,
                    fonteId = fonteId,
                    animeUrl = urlAnime,
                    animeTitulo = animeTitulo.orEmpty(),
                    episodio = proximo,
                    servidorPreferido = servidorPreferido,
                    qualidadePreferida =
                    qualidadeEfetivaPelaInternet(
                        context = context,
                        qualidadeManual = qualidadePreferida,
                        qualidadePadrao =
                        configPlayer.qualidadePreferidaPadrao
                            .takeIf { it > 0 },
                    ),
                )
            }
            if (!destruido && escolhido != null) {
                proximoPreCarregado348 =
                    proximo.id to escolhido
                preCarregadoEm348 =
                    System.currentTimeMillis()
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (e: Throwable) {
            // Pre-carregar e so adiantar a
            // resolucao: erro aqui nunca aparece
            // nem trava o episodio tocando.
        }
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
                // INKVERSE pacote 348: proximo ja
                // resolvido perto do fim entra
                // direto; velho ou de outro
                // episodio, resolve como sempre.
                val preCarregado = proximoPreCarregado348
                    ?.takeIf {
                        it.first == vizinho.id &&
                            System.currentTimeMillis() -
                            preCarregadoEm348 in 0L..600_000L
                    }?.second
                val escolhido = preCarregado
                    ?: resolverEpisodioVizinho(
                        context = context,
                        fonteId = fonteId,
                        animeUrl = urlAnime,
                        animeTitulo = animeTitulo.orEmpty(),
                        episodio = vizinho,
                        servidorPreferido = servidorPreferido,
                        // INKVERSE pacote 164: qualidade
                        // automatica pela internet na
                        // troca de episodio; a escolha
                        // manual lembrada manda por cima.
                        qualidadePreferida =
                        qualidadeEfetivaPelaInternet(
                            context = context,
                            qualidadeManual = qualidadePreferida,
                            qualidadePadrao =
                            configPlayer.qualidadePreferidaPadrao
                                .takeIf { it > 0 },
                        ),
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

    // INKVERSE pacote 259: troca servidor/qualidade
    // do mesmo episodio mantendo a posicao; as urls
    // tentadas vao junto pra queda automatica nao
    // repetir a que ja falhou.
    fun trocarVideo(alternativa: AlternativaVideoPlayer) {
        if (alternativa.url == uri.toString()) return
        menuQualidadeAberto = false
        manterCastHolder[0] = castAtivo
        salvar()
        onTrocarEpisodio(
            EstadoEpisodioPlayer(
                uri = alternativa.url.toUri(),
                titulo = titulo,
                headers = alternativa.headers,
                legendas = alternativa.legendas,
                audios = alternativa.audios,
                mpvArgs = alternativa.mpvArgs,
                timestamps = alternativa.timestamps,
                episodioId = episodioId,
                // Compensa o voltar-ao-retomar da
                // abertura: trocar mantem a posicao.
                posicaoInicialMs = maxOf(
                    posicaoMs,
                    posicaoInicialMs.coerceAtLeast(0L),
                ) + configPlayer.voltarAoRetomarSegundos * 1000L,
                servidorPreferido = alternativa.servidor,
                qualidadePreferida = alternativa.resolucao
                    ?: qualidadePreferida,
                alternativas = alternativasQualidade
                    .ifEmpty { alternativas },
                urlsTentadas = urlsTentadas +
                    uri.toString() + alternativa.url,
            ),
        )
    }

    fun alternativaDeVideo(
        escolhivel: VideoEscolhivel,
    ): AlternativaVideoPlayer {
        val video = escolhivel.video
        return AlternativaVideoPlayer(
            servidor = escolhivel.servidor,
            titulo = video.videoTitle,
            url = video.videoUrl.trim(),
            resolucao = qualidadeDoVideo(video),
            bitrate = video.bitrate,
            preferido = video.preferred,
            headers = escolhivel.headers,
            legendas = video.subtitleTracks.map {
                it.url to it.lang
            },
            audios = lerLegendas(audiosDoVideoJson(video)),
            mpvArgs = lerMpvArgs(mpvArgsDoVideoJson(video)),
            timestamps = lerTimestamps(
                timestampsDoVideoJson(video),
            ),
        )
    }

    // Alternativas do episodio atual: as que vieram
    // dos detalhes; sem elas (Historico, Continuar,
    // troca de episodio), busca na fonte agora.
    suspend fun buscarAlternativas(): List<AlternativaVideoPlayer> {
        if (alternativasQualidade.isNotEmpty()) {
            return alternativasQualidade
        }
        val urlAnime = animeUrl
        val episodioAtual = episodiosLista.firstOrNull {
            it.id == episodioId
        }
        if (urlAnime.isNullOrBlank() || episodioAtual == null ||
            fonteId < 0
        ) {
            return emptyList()
        }
        val encontradas = listarVideosEpisodioAtual(
            context = context,
            fonteId = fonteId,
            animeUrl = urlAnime,
            animeTitulo = animeTitulo.orEmpty(),
            episodio = episodioAtual,
        ).map { alternativaDeVideo(it) }
        if (encontradas.isNotEmpty()) {
            alternativasQualidade = encontradas
        }
        return encontradas
    }

    fun abrirFolhaQualidade() {
        menuQualidadeAberto = true
        mostrarControles()
        if (alternativasQualidade.isNotEmpty() ||
            carregandoQualidade
        ) {
            return
        }
        carregandoQualidade = true
        erroQualidade = null
        escopoTroca.launch {
            try {
                val encontradas = buscarAlternativas()
                if (encontradas.isEmpty()) {
                    erroQualidade = context.stringResource(
                        MR.strings.ink_nenhuma_qualidade_encontrada,
                    )
                }
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                erroQualidade = mensagemErroFonte(e)
            } finally {
                carregandoQualidade = false
            }
        }
    }

    // INKVERSE pacote 259: se o servidor/qualidade
    // atual falhar ao tocar, cai pra proxima
    // alternativa (maior qualidade primeiro) sem
    // travar na tela de erro. Sem alternativa nova,
    // o erro continua na tela como antes.
    LaunchedEffect(erroPlayer, uri) {
        if (erroPlayer == null || destruido || castAtivo) {
            return@LaunchedEffect
        }
        tentandoOutroServidor = true
        aviso = context.stringResource(
            MR.strings.ink_tentando_outro_servidor,
        )
        try {
            val lista = buscarAlternativas()
            val proxima = lista.firstOrNull {
                it.url != uri.toString() &&
                    it.url !in urlsTentadas
            }
            if (proxima != null) {
                aviso = context.stringResource(
                    MR.strings.ink_tentando_outro_servidor,
                )
                trocarVideo(proxima)
            } else {
                tentandoOutroServidor = false
            }
        } catch (e: kotlinx.coroutines.CancellationException) {
            throw e
        } catch (e: Throwable) {
            tentandoOutroServidor = false
        }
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
                    ) { texto ->
                        preparando = texto
                    }
                }
                hashTorrentHolder[0] = stream.hash
                uriEfetiva = stream.url.toUri()
                preparando = "Torrent conectado. Carregando o vídeo..."
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Throwable) {
                preparando = null
                // INKVERSE pacote 316: motor desligado
                // na tela Torrent diz isso, em vez de
                // parecer torrent sem fontes.
                erroPlayer = if (!TorrentServerApi.motorLigado()) {
                    "O motor de torrent esta desligado. " +
                        "Ligue em Configuracoes, Player, " +
                        "Torrent, ou escolha outro servidor."
                } else {
                    "Não consegui conectar neste torrent. " +
                        "Ele pode estar sem fontes (peers) agora. " +
                        "Tente de novo mais tarde ou escolha outro servidor."
                }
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
            // INKVERSE pacote 251: stream local do
            // torrent com cache maior no MPV, pra
            // guardar mais video adiantado e pausar
            // menos esperando peca. So neste caminho:
            // link direto e download ficam como eram.
            if (ehTorrent) {
                // INKVERSE pacote 272: cache do MPV
                // conforme a memoria do aparelho,
                // igual ao cache do motor. Pacote
                // 329: teto de 128 MiB (32 pra tras),
                // igual ao stream comum, porque o
                // motor ja guarda o cache dele.
                val cacheMb = TorrentServerApi.cacheTorrentMb(context)
                opcoes += "cache" to "yes"
                opcoes += "demuxer-max-bytes" to "${minOf(cacheMb, 128)}MiB"
                opcoes += "demuxer-max-back-bytes" to "${minOf(cacheMb / 4, 32)}MiB"
                opcoes += "demuxer-readahead-secs" to "120"
                opcoes += "cache-secs" to "120"
                // INKVERSE pacote 302: nao espera
                // encher o cache pra comecar a tocar.
                // Pacote 329: depois de pausar
                // esperando peca, junta 8s de video
                // antes de retomar, pra nao pausar de
                // novo logo em seguida.
                opcoes += "cache-pause-initial" to "no"
                opcoes += "cache-pause-wait" to "8"
            } else if (caminho.startsWith("http")) {
                // INKVERSE pacote 270: stream comum,
                // HLS e servidor local com cache maior
                // no MPV, pra pular pra frente e pra
                // tras cair mais vezes no que ja
                // baixou. Arquivo baixado fica como
                // estava.
                opcoes += "cache" to "yes"
                opcoes += "demuxer-max-bytes" to "128MiB"
                opcoes += "demuxer-max-back-bytes" to "32MiB"
                opcoes += "demuxer-readahead-secs" to "60"
                opcoes += "cache-secs" to "60"
            }
            // INKVERSE (sugestoes 11): voltar alguns
            // segundos ao retomar, pra lembrar a cena.
            // Nunca passa do comeco; posicao no inicio
            // nao volta nada. Vale pra Historico,
            // Continuar assistindo, detalhes e troca de
            // episodio, que passam por aqui.
            val posicaoRetomada = if (posicaoSalva > 0) {
                (
                    posicaoSalva -
                        configPlayer.voltarAoRetomarSegundos * 1000L
                    )
                    .coerceAtLeast(0L)
            } else {
                0L
            }
            if (posicaoRetomada > 0) {
                opcoes += "start" to
                    (posicaoRetomada / 1000.0).toString()
            }
            legendasEfetivas.forEach { (urlLegenda, _) ->
                opcoes += "sub-files-append" to urlLegenda
            }
            // INKVERSE pacote 282: interpolacao de
            // movimento do AniZen, so com o modo
            // ligado. Gera quadros entre os
            // originais pra acompanhar a taxa da
            // tela; desligado nao manda nada e as
            // opcoes da fonte e do mpv.conf valem depois.
            if (configPlayer.interpolacaoMovimento != "desligado") {
                opcoes += "video-sync" to "display-resample"
                opcoes += "interpolation" to "yes"
                opcoes += "tscale" to configPlayer.interpolacaoMovimento
                opcoes += "interpolation-threshold" to "-1"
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
    // INKVERSE (sugestoes 4): com o audio com a tela
    // apagada ligado, sair/apagar a tela nao pausa: o
    // video desliga (vid=no) e so o audio continua,
    // com os controles na notificacao e no fone.
    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {
        val tocando = !destruido && !castAtivo &&
            runCatching {
                motor.getPropertyBoolean("pause") == false
            }.getOrDefault(false)
        val continuarAudio = tocando && configPlayer.audioTelaApagada
        estavaTocandoAntesDeParar = tocando && !continuarAudio
        salvar()
        // INKVERSE (auditoria 67): transmitindo, sair
        // do app nao pausa a TV; so o celular pausa.
        if (!destruido && !castAtivo && !continuarAudio) {
            runCatching { motor.setPropertyBoolean("pause", true) }
        }
        if (continuarAudio && !videoDesligado) {
            videoPausadoSegundoPlano = true
            runCatching { motor.setPropertyString("vid", "no") }
        }
    }
    LifecycleEventEffect(Lifecycle.Event.ON_START) {
        if (videoPausadoSegundoPlano && !destruido) {
            videoPausadoSegundoPlano = false
            if (!videoDesligado) {
                runCatching { motor.setPropertyString("vid", "auto") }
            }
        }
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
        var medicaoPlay366 = false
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
                                larguraVideo = motor
                                    .getPropertyInt("dwidth") ?: 0,
                                alturaVideo = motor
                                    .getPropertyInt("dheight") ?: 0,
                            )
                        }.getOrNull()
                    }
                }
            } ?: continue
            runCatching {
                duracaoMs = (leitura.duracaoSeg * 1000).toLong()
                if (!medicaoPlay366 && duracaoMs > 0) {
                    medicaoPlay366 = true
                    MedicoesDesempenho.concluir(
                        context,
                        MedicoesDesempenho.PLAY,
                    )
                }
                if (!arrastandoBarra) {
                    posicaoMs = (leitura.posicaoSeg * 1000).toLong()
                }
                pausado = leitura.pausado
                PlayerActivity.tocandoAgora = !pausado
                emPip = activity?.isInPictureInPictureMode == true
                modoAnonimo = modoAnonimoAtivo(context)
                if (duracaoMs > 0) {
                    // INKVERSE pacote 252: video mais alto que
                    // largo (9:16) gira pra retrato sozinho, no
                    // tipo das Configuracoes; voltando pra um
                    // deitado, orientacao e proporcao restauram.
                    // Girar na mao ganha do automatico.
                    if (!castAtivo && leitura.larguraVideo > 0 &&
                        leitura.alturaVideo > 0
                    ) {
                        dimensoesVideo = leitura.larguraVideo to
                            leitura.alturaVideo
                        PlayerActivity.dimensoesAgora = dimensoesVideo
                        if (configPlayer.anime4kAdaptativo &&
                            modoAnime4k != "desligado" &&
                            !anime4kAdaptado347 && !destruido
                        ) {
                            anime4kAdaptado347 = true
                            Anime4k.aplicar(
                                motor,
                                context,
                                Anime4k.modoAdaptativo(
                                    modoAnime4k,
                                    leitura.alturaVideo,
                                ),
                            )
                        }
                        val vertical = leitura.alturaVideo >
                            leitura.larguraVideo
                        if (vertical && !verticalAtivo &&
                            !girarManual &&
                            configPlayer.videoVertical != "desligado"
                        ) {
                            verticalAtivo = true
                            proporcaoAntesVertical = proporcaoTela
                            activity?.requestedOrientation =
                                ActivityInfo
                                    .SCREEN_ORIENTATION_SENSOR_PORTRAIT
                            proporcaoTela = if (
                                configPlayer.videoVertical ==
                                "tela_cheia"
                            ) {
                                "preencher"
                            } else {
                                "ajustar"
                            }
                            aplicarProporcao(motor, proporcaoTela)
                            aviso = "Vídeo vertical"
                        } else if (!vertical && verticalAtivo &&
                            !girarManual
                        ) {
                            verticalAtivo = false
                            activity?.requestedOrientation =
                                when (configPlayer.orientacao) {
                                    "livre" ->
                                        ActivityInfo
                                            .SCREEN_ORIENTATION_SENSOR
                                    "retrato" ->
                                        ActivityInfo
                                            .SCREEN_ORIENTATION_SENSOR_PORTRAIT
                                    else ->
                                        ActivityInfo
                                            .SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                                }
                            proporcaoTela = proporcaoAntesVertical
                            aplicarProporcao(motor, proporcaoTela)
                        }
                    }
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
                        executarPulo(posicaoMs + pulo * 1000L)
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
                // INKVERSE pacote 270: prazo do pulo.
                // Chegou perto do destino e saiu do
                // cache, o pulo acabou. Passou de 15s
                // sem carregar, volta pro ponto de
                // antes com aviso; se nem a volta
                // carregar, avisa e destrava, sem tela
                // de erro nem quadro congelado.
                if (buscandoPulo && !castAtivo) {
                    val distanciaPulo =
                        kotlin.math.abs(posicaoMs - destinoPuloMs)
                    if (!leitura.pausadoCache &&
                        distanciaPulo <= 4000
                    ) {
                        buscandoPulo = false
                        voltandoDoPulo = false
                    } else if (
                        System.currentTimeMillis() -
                        inicioPuloMs > 15_000
                    ) {
                        if (!voltandoDoPulo &&
                            posicaoAntesPuloMs != destinoPuloMs
                        ) {
                            aviso = context.stringResource(
                                MR.strings.ink_pulo_nao_carregou_voltei,
                            )
                            mostrarControles()
                            executarPulo(
                                posicaoAntesPuloMs,
                                voltando = true,
                            )
                        } else {
                            buscandoPulo = false
                            voltandoDoPulo = false
                            aviso = context.stringResource(
                                MR.strings.ink_pulo_nao_carregou,
                            )
                            mostrarControles()
                        }
                    }
                }
                carregando = leitura.pausadoCache ||
                    (
                        buscandoPulo &&
                            System.currentTimeMillis() -
                            inicioPuloMs > 600
                        ) ||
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
                            executarPulo(
                                (proximo.tempoSeg * 1000).toLong(),
                            )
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
                    !perguntarAssistindo && erroTroca == null
                ) {
                    val indice = episodiosLista.indexOfFirst {
                        it.id == episodioId
                    }
                    if (indice >= 0 && indice < episodiosLista.lastIndex) {
                        salvar()
                        episodiosSeguidos += 1
                        if (configPlayer.perguntarAposEpisodios > 0 &&
                            episodiosSeguidos >=
                            configPlayer.perguntarAposEpisodios
                        ) {
                            perguntarAssistindo = true
                        } else {
                            contagemProximo =
                                configPlayer.contagemProximoSegundos
                        }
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
        // INKVERSE pacote 270: a partir do destino
        // do pulo em andamento, pra toque seguido
        // somar no mesmo destino em vez de
        // enfileirar seek relativo no MPV.
        val basePulo = if (buscandoPulo) {
            destinoPuloMs
        } else {
            posicaoMs
        }
        executarPulo(basePulo + segundos * 1000L)
        aviso = if (segundos > 0) "+${segundos}s" else "${segundos}s"
        mostrarControles()
    }

    // INKVERSE (sugestoes 1 a 3): fone, Bluetooth, tela
    // de bloqueio e notificacao mandando no episodio,
    // e pausa ao desconectar o fone. Os comandos usam
    // as mesmas funcoes dos botoes da tela.
    fun definirPausaMidia(pausar: Boolean) {
        if (destruido) return
        if (castAtivo) {
            if (pausado != pausar) alternarPausa()
            return
        }
        runCatching { motor.setPropertyBoolean("pause", pausar) }
        pausado = pausar
        PlayerActivity.tocandoAgora = !pausar
    }
    val tocarMidiaAtual by rememberUpdatedState { definirPausaMidia(false) }
    val pausarMidiaAtual by rememberUpdatedState { definirPausaMidia(true) }
    val alternarMidiaAtual by rememberUpdatedState { alternarPausa() }
    val pularMidiaAtual by rememberUpdatedState { segundos: Int ->
        pular(segundos)
    }
    // INKVERSE pacote 293: teclas apontam pras
    // mesmas funcoes da sessao de midia.
    SideEffect {
        PlayerActivity.aoAlternarPausaTecla = {
            alternarMidiaAtual()
        }
        PlayerActivity.aoPularTecla = { segundos ->
            pularMidiaAtual(segundos)
        }
    }
    DisposableEffect(Unit) {
        onDispose {
            PlayerActivity.aoAlternarPausaTecla = null
            PlayerActivity.aoPularTecla = null
        }
    }
    val proximoMidiaAtual by rememberUpdatedState { trocarEpisodio(1) }
    val anteriorMidiaAtual by rememberUpdatedState { trocarEpisodio(-1) }
    val buscarMidiaAtual by rememberUpdatedState { destinoMs: Long ->
        if (!destruido && duracaoMs > 0) {
            val destino = destinoMs.coerceIn(0L, duracaoMs)
            if (castAtivo) {
                controladorCast.pular(
                    ((destino - posicaoMs) / 1000).toInt(),
                    posicaoMs,
                    duracaoMs,
                )
            } else {
                executarPulo(destino)
            }
            posicaoMs = destino
        }
    }
    val controlesMidia = remember(uri, configPlayer.controlesMidia) {
        if (!configPlayer.controlesMidia) {
            null
        } else {
            runCatching {
                ControlesMidiaPlayer(
                    context = context,
                    pausarAoDesconectarFone =
                    configPlayer.pausarAoDesconectarFone,
                    intentAbrir = activity?.intent,
                    aoTocar = { tocarMidiaAtual() },
                    aoPausar = { pausarMidiaAtual() },
                    aoAlternar = { alternarMidiaAtual() },
                    aoPular = { pularMidiaAtual(it) },
                    aoProximo = { proximoMidiaAtual() },
                    aoAnterior = { anteriorMidiaAtual() },
                    aoBuscar = { buscarMidiaAtual(it) },
                )
            }.getOrNull()
        }
    }
    DisposableEffect(controlesMidia) {
        onDispose { controlesMidia?.liberar() }
    }
    LaunchedEffect(
        controlesMidia,
        pausado,
        duracaoMs,
        titulo,
        animeTitulo,
        velocidade,
    ) {
        controlesMidia?.atualizar(
            titulo = animeTitulo?.takeIf { it.isNotBlank() }
                ?: titulo.orEmpty(),
            subtitulo = titulo.orEmpty(),
            pausado = pausado,
            posicaoMs = posicaoMs,
            duracaoMs = duracaoMs,
            velocidade = velocidade,
        )
    }

    // INKVERSE (sugestoes 8): ao abrir o episodio,
    // reaplica o audio e a legenda guardados deste
    // anime assim que as faixas chegam, sem travar a
    // abertura (leitura fora da thread da tela, igual
    // ao ciclo de estado). Troca manual neste episodio
    // cancela a reaplicacao; faixa guardada que nao
    // existe aqui deixa o padrao das Configuracoes.
    // Modo anonimo nao le a memoria.
    LaunchedEffect(uri) {
        if (!configPlayer.lembrarFaixasAnime ||
            modoAnonimoAtivo(context)
        ) {
            return@LaunchedEffect
        }
        val chave = chaveFaixasAnime
            ?: return@LaunchedEffect
        val (audioGuardado, legendaGuardada) =
            PlayerPreferencias.lerFaixasAnime(context, chave)
        if (audioGuardado == null && legendaGuardada == null) {
            return@LaunchedEffect
        }
        var audioAplicado = audioGuardado == null
        var legendaAplicada = legendaGuardada == null
        var ciclosComFaixas = 0
        repeat(40) {
            if (destruido || faixaManual || castAtivo) {
                return@LaunchedEffect
            }
            if (audioAplicado && legendaAplicada) {
                return@LaunchedEffect
            }
            delay(500)
            val (audios, legendasFaixas) =
                withContext(Dispatchers.IO) {
                    if (destruido) {
                        emptyList<FaixaPlayer>() to
                            emptyList<FaixaPlayer>()
                    } else {
                        lerFaixas(motor)
                    }
                }
            if (audios.isEmpty() && legendasFaixas.isEmpty()) {
                return@repeat
            }
            ciclosComFaixas++
            if (!audioAplicado && audioGuardado != null) {
                val faixa = faixaGuardadaCorrespondente(
                    audios,
                    audioGuardado,
                )
                if (faixa != null) {
                    runCatching {
                        motor.setPropertyString(
                            "aid",
                            faixa.id.toString(),
                        )
                    }
                    audioAplicado = true
                }
            }
            if (!legendaAplicada && legendaGuardada != null) {
                if (legendaGuardada == "desligada") {
                    runCatching {
                        motor.setPropertyString("sid", "no")
                    }
                    legendaDesligada = true
                    legendaAplicada = true
                } else {
                    val faixa = faixaGuardadaCorrespondente(
                        legendasFaixas,
                        legendaGuardada,
                    )
                    if (faixa != null) {
                        runCatching {
                            motor.setPropertyString(
                                "sid",
                                faixa.id.toString(),
                            )
                        }
                        legendaDesligada = false
                        legendaAplicada = true
                    }
                }
            }
            if (ciclosComFaixas >= 6) {
                return@LaunchedEffect
            }
        }
    }

    // INKVERSE (sugestoes 9): ao abrir o episodio,
    // reaplica o atraso do audio guardado deste
    // anime; sem ajuste guardado, volta pro padrao
    // das Configuracoes (o motor e o mesmo ao trocar
    // de episodio, entao o atraso do anterior nao
    // pode vazar). Modo anonimo nao le a memoria.
    LaunchedEffect(uri) {
        val guardado = if (modoAnonimoAtivo(context)) {
            null
        } else {
            chaveFaixasAnime?.let { chave ->
                PlayerPreferencias.lerAtrasoAudioAnime(
                    context,
                    chave,
                )
            }
        }
        val valor = guardado ?: configPlayer.atrasoAudioMs
        atrasoAudioMs = valor
        if (!castAtivo) {
            runCatching {
                motor.setPropertyDouble(
                    "audio-delay",
                    valor / 1000.0,
                )
            }
        }
    }

    // INKVERSE (sugestoes 10): repetir trecho A-B
    // com o loop nativo do MPV (ab-loop-a/ab-loop-b):
    // chegou no B, volta pro A sozinho, sem ficar
    // conferindo a posicao. Ao abrir um episodio o
    // motor e limpo, entao trocar de episodio
    // desliga a repeticao do anterior; sair do
    // player tambem desliga, o motor morre junto.
    LaunchedEffect(uri) {
        runCatching {
            motor.setPropertyString("ab-loop-a", "no")
        }
        runCatching {
            motor.setPropertyString("ab-loop-b", "no")
        }
        // INKVERSE (sugestoes 12): o modo noite
        // continua valendo ao trocar de episodio,
        // mesmo se foi ligado neste player (a
        // opcao inicial veio da abertura anterior).
        runCatching {
            motor.command(
                "af",
                "remove",
                "@inkverse-noite",
            )
        }
        if (modoNoiteVolume) {
            runCatching {
                motor.command(
                    "af",
                    "add",
                    "@inkverse-noite:dynaudnorm=" +
                        "f=200:g=15:p=0.95",
                )
            }
        }
    }

    fun marcarRepeticaoA() {
        if (destruido) return
        if (castAtivo) {
            aviso = "Repetir trecho não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        val ponto = posicaoMs
        val fim = repeticaoBMs
        if (fim != null && ponto > fim - 1000) {
            aviso = "O ponto A tem que ficar pelo " +
                "menos 1 segundo antes do B"
            mostrarControles()
            return
        }
        repeticaoAMs = ponto
        runCatching {
            motor.setPropertyDouble(
                "ab-loop-a",
                ponto / 1000.0,
            )
        }
        aviso = if (fim != null) {
            "Repetindo de " + formatarTempo(ponto) +
                " até " + formatarTempo(fim)
        } else {
            "Ponto A marcado em " + formatarTempo(ponto)
        }
        mostrarControles()
    }

    fun marcarRepeticaoB() {
        if (destruido) return
        if (castAtivo) {
            aviso = "Repetir trecho não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        val inicio = repeticaoAMs
        if (inicio == null) {
            aviso = "Marque o ponto A primeiro"
            mostrarControles()
            return
        }
        val ponto = posicaoMs
        if (ponto < inicio + 1000) {
            aviso = "O ponto B tem que ficar pelo " +
                "menos 1 segundo depois do A"
            mostrarControles()
            return
        }
        repeticaoBMs = ponto
        runCatching {
            motor.setPropertyDouble(
                "ab-loop-b",
                ponto / 1000.0,
            )
        }
        aviso = "Repetindo de " + formatarTempo(inicio) +
            " até " + formatarTempo(ponto)
        mostrarControles()
    }

    fun desligarRepeticao() {
        if (destruido) return
        repeticaoAMs = null
        repeticaoBMs = null
        runCatching {
            motor.setPropertyString("ab-loop-a", "no")
        }
        runCatching {
            motor.setPropertyString("ab-loop-b", "no")
        }
        aviso = "Repetir trecho desligado"
        mostrarControles()
    }

    // INKVERSE (sugestoes 12): ligar/desligar o
    // modo noite na hora, pelo filtro com rotulo
    // proprio. A escolha fica guardada pra
    // proxima abertura, igual ao Anime4K.
    fun alternarModoNoite() {
        if (destruido) return
        if (castAtivo) {
            aviso = "Modo noite não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        val ligar = !modoNoiteVolume
        modoNoiteVolume = ligar
        PlayerPreferencias.salvarModoNoiteVolume(
            context,
            ligar,
        )
        runCatching {
            motor.command(
                "af",
                "remove",
                "@inkverse-noite",
            )
        }
        if (ligar) {
            runCatching {
                motor.command(
                    "af",
                    "add",
                    "@inkverse-noite:dynaudnorm=" +
                        "f=200:g=15:p=0.95",
                )
            }
        }
        aviso = if (ligar) {
            "Modo noite de volume ligado"
        } else {
            "Modo noite de volume desligado"
        }
        mostrarControles()
    }

    // INKVERSE (sugestoes 13): gravar os proximos
    // segundos do episodio como GIF pra compartilhar.
    // Os quadros vem da tela (com legenda), entao
    // funciona em qualquer fonte; o episodio continua
    // tocando e o trabalho pesado fica fora da tela.
    fun gravarTrechoGif(segundos: Int) {
        menuMaisAberto = false
        if (destruido || gravandoGif) return
        if (castAtivo) {
            aviso = "Gravar trecho não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        if (videoDesligado) {
            aviso = "Ligue o vídeo pra gravar o trecho"
            mostrarControles()
            return
        }
        val pausado = runCatching {
            motor.getPropertyBoolean("pause")
        }.getOrNull() == true
        if (pausado) {
            aviso = "Dê play no episódio pra gravar " +
                "o trecho"
            mostrarControles()
            return
        }
        gravandoGif = true
        cancelarGif = false
        aviso = "Gravando trecho de " + segundos +
            " segundos..."
        mostrarControles()
        escopoTroca.launch {
            val arquivo = GravadorGifTrecho.gravar(
                motor,
                File(context.cacheDir, "trechos"),
                segundos,
                { cancelarGif || destruido },
            ) { quadros ->
                val restantes = segundos - quadros / 5
                if (quadros % 5 == 0 && restantes > 0) {
                    aviso = "Gravando trecho... " +
                        "faltam " + restantes + "s"
                }
            }
            gravandoGif = false
            if (arquivo == null) {
                aviso = "Não consegui gravar o trecho " +
                    "agora"
                mostrarControles()
                return@launch
            }
            val endereco = withContext(Dispatchers.IO) {
                GravadorGifTrecho.salvarNaGaleria(
                    context,
                    arquivo,
                )
            }
            if (endereco == null) {
                aviso = "Não consegui salvar o trecho " +
                    "na galeria"
            } else {
                trechoGifUri = endereco
                aviso = "Trecho salvo na galeria " +
                    "(Pictures/INKVERSE)"
            }
            mostrarControles()
        }
    }

    fun compartilharTrechoGif(endereco: Uri) {
        val intencao = Intent(Intent.ACTION_SEND).apply {
            type = "image/gif"
            putExtra(Intent.EXTRA_STREAM, endereco)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        runCatching {
            context.startActivity(
                Intent.createChooser(intencao, null),
            )
        }.onFailure {
            aviso = "Nenhum app aceitou o trecho agora"
            mostrarControles()
        }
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
        val posicaoSeg = posicaoMs / 1000.0
        val duracaoSeg = duracaoMs / 1000.0
        val destino = AniSkip.destino(
            intervalosAniSkip,
            posicaoSeg,
            duracaoSeg,
        ) ?: destinoPuloTimestamps(
            timestamps,
            posicaoSeg,
            duracaoSeg,
        ) ?: destinoPuloCapitulo(
            capitulos,
            posicaoSeg,
            duracaoSeg,
        )
        if (destino != null) {
            val rotulo = if (destino.second == "encerramento") {
                "Pular encerramento"
            } else {
                "Pular abertura"
            }
            // INKVERSE pacote 289: contagem ao vivo
            // no botao de pular, ideia do Foxlations
            // (Apache 2.0, codigo proprio). So com
            // fim de trecho conhecido e faltando ate
            // 3 min; estimativa nao ganha contagem
            // inventada.
            val restanteSeg = kotlin.math.ceil(
                destino.first - posicaoSeg,
            ).toInt()
            return if (restanteSeg in 1..180) {
                rotulo + " \u00b7 " + restanteSeg + "s"
            } else {
                rotulo
            }
        }
        return janelaPulo() ?: "Pular abertura"
    }

    // propriedade e "aid" ou "sid"; id null desliga (sid=no).
    fun escolherFaixa(propriedade: String, id: Int?) {
        if (destruido) return
        runCatching { motor.setPropertyString(propriedade, id?.toString() ?: "no") }
        // INKVERSE (sugestoes 8): a troca manual vira a
        // escolha lembrada deste anime (modo anonimo
        // nao grava).
        faixaManual = true
        if (configPlayer.lembrarFaixasAnime &&
            !modoAnonimoAtivo(context)
        ) {
            val faixa = if (propriedade == "aid") {
                faixasAudio.firstOrNull { it.id == id }
            } else {
                faixasLegenda.firstOrNull { it.id == id }
            }
            val valor = when {
                id == null -> "desligada"
                faixa != null -> PlayerPreferencias.valorFaixa(
                    faixa.idioma,
                    faixa.tituloFaixa,
                )
                else -> null
            }
            val chave = chaveFaixasAnime
            if (valor != null && chave != null) {
                PlayerPreferencias.salvarFaixaAnime(
                    context,
                    chave,
                    propriedade,
                    valor,
                )
            }
        }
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

    // INKVERSE (sugestoes 9): adianta/atrasa o som
    // em relacao ao video, valendo na hora, e guarda
    // o ajuste pra este anime (modo anonimo nao
    // grava). Link/arquivo avulso nao tem chave e o
    // ajuste vale so neste episodio.
    fun ajustarAtrasoAudio(novoMs: Int) {
        if (destruido) return
        val valor = novoMs.coerceIn(-2000, 2000)
        atrasoAudioMs = valor
        runCatching {
            motor.setPropertyDouble(
                "audio-delay",
                valor / 1000.0,
            )
        }
        if (!modoAnonimoAtivo(context)) {
            val chave = chaveFaixasAnime
            if (chave != null) {
                PlayerPreferencias.salvarAtrasoAudioAnime(
                    context,
                    chave,
                    valor,
                )
            }
        }
        mostrarControles()
    }

    // INKVERSE (sugestoes 14): carregar legenda de um
    // arquivo do celular (.srt, .ass, .vtt) no
    // episodio tocando. O arquivo e copiado pro cache
    // e conferido fora da thread da tela; arquivo
    // invalido vira aviso em portugues, sem derrubar
    // o episodio. O atraso de legenda configurado
    // continua valendo. Vale neste episodio: trocar
    // de episodio pede o arquivo de novo.
    fun aplicarLegendaArquivo(uriArquivo: Uri) {
        if (destruido || carregandoLegendaArquivo) return
        if (castAtivo) {
            aviso = "Legenda do celular não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        carregandoLegendaArquivo = true
        aviso = "Carregando legenda do celular..."
        mostrarControles()
        escopoTroca.launch {
            val copiada = withContext(Dispatchers.IO) {
                copiarLegendaArquivo(context, uriArquivo)
            }
            carregandoLegendaArquivo = false
            if (destruido) return@launch
            if (copiada == null) {
                aviso = "Não consegui ler essa legenda. " +
                    "Confira se é um arquivo .srt, .ass " +
                    "ou .vtt válido."
                mostrarControles()
                return@launch
            }
            val (arquivo, nome) = copiada
            val idsAntes = lerFaixas(motor).second
                .map { it.id }
                .toSet()
            runCatching {
                motor.command(
                    "sub-add",
                    arquivo.absolutePath,
                    "select",
                    nome,
                )
            }
            val (audios, legendasFaixas) = lerFaixas(motor)
            faixasAudio = audios
            faixasLegenda = legendasFaixas
            val nova = legendasFaixas.firstOrNull {
                it.id !in idsAntes
            } ?: legendasFaixas.firstOrNull { it.selecionada }
            if (nova == null) {
                aviso = "O player não aceitou essa " +
                    "legenda. Confira se o arquivo " +
                    "está válido."
                mostrarControles()
                return@launch
            }
            legendaDesligada = false
            faixaManual = true
            legendaArquivoNome = nome
            runCatching {
                motor.setPropertyDouble(
                    "sub-delay",
                    configPlayer.atrasoLegendaMs / 1000.0,
                )
            }
            menuFaixasAberto = false
            aviso = "Legenda carregada: " + nome
            mostrarControles()
        }
    }

    // INKVERSE pacote 172 (item 15 do PDF): buscar legenda
    // na internet (OpenSubtitles) pelo titulo do anime e
    // numero do episodio, nos idiomas preferidos. Rede
    // fora da thread da tela; erro vira texto na folha,
    // sem derrubar o episodio. Sem chave guardada, a folha
    // explica como pegar a gratuita.
    fun buscarLegendaInternet() {
        if (destruido || buscandoLegendaInternet) return
        if (castAtivo) {
            aviso = "Legenda da internet não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        buscandoLegendaInternet = true
        erroLegendaInternet = null
        escopoTroca.launch {
            val resultado = withContext(Dispatchers.IO) {
                LegendasInternet.buscar(
                    context = context,
                    titulo = animeTitulo ?: titulo,
                    numeroEpisodio = numeroAniSkip,
                    idiomasPreferidos = configPlayer.idiomaLegenda,
                )
            }
            buscandoLegendaInternet = false
            if (destruido) return@launch
            buscouLegendaInternet = true
            resultadosLegendaInternet = resultado.legendas
            erroLegendaInternet = resultado.erro
            mostrarControles()
        }
    }

    // Baixa a legenda escolhida e aplica na hora, pelo
    // mesmo caminho da legenda de arquivo do celular
    // (pacote 90): sub-add select no MPV, atraso de
    // legenda configurado continua valendo.
    fun baixarLegendaInternet(legenda: LegendaInternet) {
        if (destruido || baixandoLegendaInternet) return
        if (castAtivo) {
            aviso = "Legenda da internet não funciona " +
                "transmitindo pra TV"
            mostrarControles()
            return
        }
        baixandoLegendaInternet = true
        erroLegendaInternet = null
        aviso = "Baixando legenda da internet..."
        mostrarControles()
        escopoTroca.launch {
            val resultado = withContext(Dispatchers.IO) {
                LegendasInternet.baixar(context, legenda)
            }
            baixandoLegendaInternet = false
            if (destruido) return@launch
            val arquivo = resultado.arquivo
            val nome = resultado.nome
            if (arquivo == null || nome == null) {
                erroLegendaInternet = resultado.erro
                    ?: "Não consegui baixar essa legenda."
                aviso = erroLegendaInternet
                mostrarControles()
                return@launch
            }
            val idsAntes = lerFaixas(motor).second
                .map { it.id }
                .toSet()
            runCatching {
                motor.command(
                    "sub-add",
                    arquivo.absolutePath,
                    "select",
                    nome,
                )
            }
            val (audios, legendasFaixas) = lerFaixas(motor)
            faixasAudio = audios
            faixasLegenda = legendasFaixas
            val nova = legendasFaixas.firstOrNull {
                it.id !in idsAntes
            } ?: legendasFaixas.firstOrNull { it.selecionada }
            if (nova == null) {
                erroLegendaInternet = "O player não aceitou " +
                    "essa legenda. Tente outra da lista."
                aviso = erroLegendaInternet
                mostrarControles()
                return@launch
            }
            legendaDesligada = false
            faixaManual = true
            legendaArquivoNome = nome
            runCatching {
                motor.setPropertyDouble(
                    "sub-delay",
                    configPlayer.atrasoLegendaMs / 1000.0,
                )
            }
            menuFaixasAberto = false
            val restantes = resultado.restantesHoje
            aviso = "Legenda carregada: " + nome +
                if (restantes != null) {
                    " (restam " + restantes + " downloads hoje)"
                } else {
                    ""
                }
            mostrarControles()
        }
    }

    val seletorLegendaArquivo =
        rememberLauncherForActivityResult(
            ActivityResultContracts.OpenDocument(),
        ) { uriArquivo ->
            if (uriArquivo != null) {
                aplicarLegendaArquivo(uriArquivo)
            }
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
                    .setAspectRatio(
                        if (dimensoesVideo.first > 0 &&
                            dimensoesVideo.second > 0
                        ) {
                            Rational(
                                dimensoesVideo.first,
                                dimensoesVideo.second,
                            )
                        } else {
                            Rational(16, 9)
                        },
                    )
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

    // INKVERSE (sugestoes 8): depois de alternar a
    // faixa pelo botao customizado, guarda a faixa que
    // ficou selecionada como escolha deste anime.
    fun salvarFaixaAtual(propriedade: String) {
        faixaManual = true
        if (!configPlayer.lembrarFaixasAnime ||
            modoAnonimoAtivo(context)
        ) {
            return
        }
        val chave = chaveFaixasAnime ?: return
        if (propriedade == "sid" &&
            runCatching { motor.getPropertyString("sid") }
                .getOrNull() == "no"
        ) {
            legendaDesligada = true
            PlayerPreferencias.salvarFaixaAnime(
                context,
                chave,
                propriedade,
                "desligada",
            )
            return
        }
        val (audios, legendasFaixas) = lerFaixas(motor)
        val faixa = if (propriedade == "aid") {
            audios.firstOrNull { it.selecionada }
        } else {
            legendasFaixas.firstOrNull { it.selecionada }
        } ?: return
        if (propriedade == "sid") legendaDesligada = false
        PlayerPreferencias.salvarFaixaAnime(
            context,
            chave,
            propriedade,
            PlayerPreferencias.valorFaixa(
                faixa.idioma,
                faixa.tituloFaixa,
            ),
        )
    }

    // INKVERSE (auditoria 49): executa comando seguro do
    // input.conf (ja validado ao salvar e ao ler).
    fun executarComandoInputConf(comando: String) {
        if (destruido) return
        val partes = comando.split(" ")
        runCatching {
            when {
                comando == "cycle pause" -> alternarPausa()
                comando == "cycle sub" -> {
                    motor.command("cycle", "sub")
                    salvarFaixaAtual("sid")
                }
                comando == "cycle audio" -> {
                    motor.command("cycle", "audio")
                    salvarFaixaAtual("aid")
                }
                partes.firstOrNull() == "seek" -> {
                    val segundos = partes.getOrNull(1)
                        ?.toIntOrNull() ?: 0
                    if (partes.getOrNull(2) == "absolute") {
                        executarPulo(segundos * 1000L)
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
                if (brilho in -0.7f..1f) {
                    // INKVERSE pacote 286: lembrado abaixo
                    // do minimo volta como escurecimento.
                    escurecimento286 = if (brilho < 0.01f) {
                        0.01f - brilho
                    } else {
                        0f
                    }
                    activity?.window?.let { janela ->
                        janela.attributes =
                            janela.attributes.apply {
                                screenBrightness =
                                    brilho.coerceAtLeast(0.01f)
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
                        // INKVERSE pacote 286: efetivo abaixo
                        // de 1% vira escurecimento (ate -70%).
                        val efetivoAtual = atual - escurecimento286
                        val novo = (
                            efetivoAtual - arrasto * fator /
                                size.height
                            ).coerceIn(-0.7f, 1f)
                        escurecimento286 = if (novo < 0.01f) {
                            0.01f - novo
                        } else {
                            0f
                        }
                        janela.attributes = janela.attributes.apply {
                            screenBrightness = novo.coerceAtLeast(0.01f)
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
                        // INKVERSE pacote 347: no maximo do
                        // aparelho, o gesto continua no
                        // volume do MPV ate o teto das
                        // Configuracoes (150/200%), igual
                        // ao boost do AniZen. Descendo, o
                        // boost sai antes do volume do
                        // aparelho.
                        val volumeMotor = runCatching {
                            motor.getPropertyInt("volume") ?: 100
                        }.getOrDefault(100)
                        val tetoGesto = configPlayer.volumeMaximoGesto
                        if (passo > 0 && atual >= maximo &&
                            tetoGesto > 100
                        ) {
                            val novoMotor = (volumeMotor + 5)
                                .coerceAtMost(tetoGesto)
                            runCatching {
                                motor.command(
                                    "set",
                                    "volume",
                                    novoMotor.toString(),
                                )
                            }
                            aviso = "Volume $novoMotor%"
                        } else if (passo < 0 && volumeMotor > 100) {
                            val novoMotor = (volumeMotor - 5)
                                .coerceAtLeast(100)
                            runCatching {
                                motor.command(
                                    "set",
                                    "volume",
                                    novoMotor.toString(),
                                )
                            }
                            aviso = "Volume $novoMotor%"
                        } else {
                            val novo = (atual + passo)
                                .coerceIn(0, maximo)
                            audio.setStreamVolume(
                                AudioManager.STREAM_MUSIC,
                                novo,
                                0,
                            )
                            aviso = "Volume " +
                                "${(novo * 100 / maximo.coerceAtLeast(1))}%"
                        }
                        val novo = audio.getStreamVolume(
                            AudioManager.STREAM_MUSIC,
                        )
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

        // INKVERSE pacote 286: camada do escurecimento
        // sobre o video; nao consome toque e os
        // controles desenhados depois ficam legiveis.
        if (escurecimento286 > 0f) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(
                        Color.Black.copy(
                            alpha = escurecimento286,
                        ),
                    ),
            )
        }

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
                    text = stringResource(MR.strings.ink_video_desligado_so_o_audio_tocando),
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
                    text = preparando ?: stringResource(MR.strings.ink_carregando),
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

        // INKVERSE (sugestoes 10): selo discreto do
        // repetir trecho A-B no canto, visivel mesmo
        // com os controles escondidos, sem cobrir o
        // centro nem brigar com os gestos.
        val pontoARepeticao = repeticaoAMs
        if (pontoARepeticao != null && !emPip &&
            erroPlayer == null
        ) {
            val pontoBRepeticao = repeticaoBMs
            Box(
                modifier = Modifier
                    .align(Alignment.TopStart)
                    .statusBarsPadding()
                    .padding(start = 20.dp, top = 56.dp)
                    .border(
                        1.dp,
                        Color(0x8006B6D4),
                        RoundedCornerShape(4.dp),
                    )
                    .background(
                        Color(0x66000000),
                        RoundedCornerShape(4.dp),
                    )
                    .padding(
                        horizontal = 10.dp,
                        vertical = 5.dp,
                    ),
            ) {
                Text(
                    text = if (pontoBRepeticao != null) {
                        stringResource(
                            MR.strings.ink_repetindo_trecho,
                        ) + " " +
                            formatarTempo(pontoARepeticao) +
                            "–" +
                            formatarTempo(pontoBRepeticao)
                    } else {
                        stringResource(
                            MR.strings.ink_ponto_a,
                        ) + " " +
                            formatarTempo(pontoARepeticao)
                    },
                    color = Color.White,
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = FontWeight.Bold,
                )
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

        // INKVERSE pacote 350: acoes dos botoes
        // das duas fileiras, uma vez so, pra ordem
        // arrastada nas Configuracoes valer no
        // topo e embaixo sem duplicar o que cada
        // botao faz.
        val aoBotaoVelocidade: () -> Unit = {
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
        val aoBotaoBloquear: () -> Unit = {
            controlesTravados = true
            mostrarDesbloquear = false
            controlesVisiveis = false
        }
        val aoBotaoEpisodios: () -> Unit = {
            menuEpisodiosAberto = true
            mostrarControles()
        }
        val aoBotaoMaisOpcoes: () -> Unit = {
            // Capitulos frescos ao abrir Mais opcoes
            // (auditoria 38), pra linha de capitulos
            // so aparecer se o episodio tiver.
            if (!destruido) {
                capitulos = lerCapitulos(motor)
            }
            menuMaisAberto = true
            mostrarControles()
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
                            contentDescription = stringResource(MR.strings.ink_voltar),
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
                                text = stringResource(MR.strings.ink_modo_anonimo_nao_grava_historico),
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
                    // INKVERSE pacote 350: fileira de
                    // cima na ordem que ele arrastou
                    // nas Configuracoes, igual ao
                    // editor do AniZen. Padrao igual
                    // ao de antes: Transmitir, HQ.
                    configPlayer.botoesTopo.forEach { botao ->
                        BotaoRegiaoPlayer(
                            botao = botao,
                            velocidade = velocidade,
                            mostrarHq = configPlayer.mostrarBotaoHq &&
                                (alternativas.isNotEmpty() || fonteId >= 0),
                            mostrarTransmitir =
                            configPlayer.mostrarBotaoTransmitir,
                            controladorCast = controladorCast,
                            episodiosDisponivel =
                            episodiosLista.isNotEmpty(),
                            proximoDisponivel = proximoEpisodio != null,
                            onHq = { abrirFolhaQualidade() },
                            onVelocidade = aoBotaoVelocidade,
                            onBloquear = aoBotaoBloquear,
                            onEpisodios = aoBotaoEpisodios,
                            onAudioLegendas = { abrirMenuFaixas() },
                            onProximo = { trocarEpisodio(1) },
                            onMaisOpcoes = aoBotaoMaisOpcoes,
                        )
                    }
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
                            contentDescription = if (pausado) {
                                stringResource(MR.strings.ink_tocar)
                            } else {
                                stringResource(MR.strings.ink_pausar)
                            },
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
                        // INKVERSE pacote 350: fileira
                        // de baixo na ordem que ele
                        // arrastou nas Configuracoes.
                        // Padrao igual ao de antes.
                        configPlayer.botoesBaixo.forEach { botao ->
                            BotaoRegiaoPlayer(
                                botao = botao,
                                velocidade = velocidade,
                                mostrarHq = configPlayer.mostrarBotaoHq &&
                                    (alternativas.isNotEmpty() || fonteId >= 0),
                                mostrarTransmitir =
                                configPlayer.mostrarBotaoTransmitir,
                                controladorCast = controladorCast,
                                episodiosDisponivel =
                                episodiosLista.isNotEmpty(),
                                proximoDisponivel = proximoEpisodio != null,
                                onHq = { abrirFolhaQualidade() },
                                onVelocidade = aoBotaoVelocidade,
                                onBloquear = aoBotaoBloquear,
                                onEpisodios = aoBotaoEpisodios,
                                onAudioLegendas = { abrirMenuFaixas() },
                                onProximo = { trocarEpisodio(1) },
                                onMaisOpcoes = aoBotaoMaisOpcoes,
                            )
                        }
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
                AcaoPlayer(texto = stringResource(MR.strings.ink_desbloquear), icone = MaterialSymbols.Rounded.Block) {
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
                    text = stringResource(MR.strings.ink_buscando_episodio),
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
                            text = stringResource(MR.strings.ink_assistir_agora),
                            color = Color.White,
                            fontWeight = FontWeight.Bold,
                        )
                    }
                    Spacer(Modifier.size(10.dp))
                    AcaoPlayer(texto = stringResource(MR.strings.ink_cancelar), icone = MaterialSymbols.Rounded.Block) {
                        contagemProximo = null
                        avancoCancelado = true
                        // Ele esta presente: a sequencia zera.
                        episodiosSeguidos = 0
                        mostrarControles()
                    }
                }
            }
        }
        if (perguntarAssistindo) {
            AlertDialog(
                onDismissRequest = {
                    perguntarAssistindo = false
                    episodiosSeguidos = 0
                    avancoCancelado = true
                    mostrarControles()
                },
                title = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_ainda_esta_assistindo,
                        ),
                    )
                },
                text = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_ainda_assistindo_antes,
                        ) + episodiosSeguidos + stringResource(
                            MR.strings.ink_ainda_assistindo_depois,
                        ),
                    )
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            perguntarAssistindo = false
                            episodiosSeguidos = 0
                            trocarEpisodio(1)
                        },
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_continuar_assistindo,
                            ),
                        )
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = {
                            perguntarAssistindo = false
                            episodiosSeguidos = 0
                            avancoCancelado = true
                            mostrarControles()
                        },
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_parar_por_aqui,
                            ),
                        )
                    }
                },
            )
        }
        // INKVERSE (sugestoes 13): trecho gravado e
        // salvo; oferece compartilhar na hora.
        val enderecoTrecho = trechoGifUri
        if (enderecoTrecho != null) {
            AlertDialog(
                onDismissRequest = { trechoGifUri = null },
                title = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_trecho_salvo,
                        ),
                    )
                },
                text = {
                    Text(
                        text = stringResource(
                            MR.strings.ink_trecho_salvo_sub,
                        ),
                    )
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            trechoGifUri = null
                            compartilharTrechoGif(enderecoTrecho)
                        },
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_compartilhar,
                            ),
                        )
                    }
                },
                dismissButton = {
                    TextButton(
                        onClick = { trechoGifUri = null },
                    ) {
                        Text(
                            text = stringResource(
                                MR.strings.ink_fechar,
                            ),
                        )
                    }
                },
            )
        }
        if (erroTroca != null) {
            AlertDialog(
                onDismissRequest = {
                    erroTroca = null
                    avancoCancelado = true
                    mostrarControles()
                },
                title = { Text(text = stringResource(MR.strings.ink_nao_consegui_trocar_de_episodio)) },
                text = { Text(text = erroTroca.orEmpty()) },
                confirmButton = {
                    TextButton(onClick = onVoltar) {
                        Text(text = stringResource(MR.strings.ink_voltar_e_escolher_manualmente))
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
                        Text(text = stringResource(MR.strings.ink_continuar_neste_episodio))
                    }
                },
            )
        }

        // INKVERSE pacote 259: folha HQ com
        // servidores/qualidades, maior primeiro,
        // atual destacada; trocar mantem a posicao.
        if (menuQualidadeAberto) {
            ModalBottomSheet(
                onDismissRequest = {
                    menuQualidadeAberto = false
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
                        text = stringResource(MR.strings.ink_qualidades),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                    )
                    Spacer(Modifier.height(12.dp))
                    when {
                        carregandoQualidade -> {
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(24.dp),
                                contentAlignment = Alignment.Center,
                            ) {
                                CircularProgressIndicator(
                                    color = Color(0xFF06B6D4),
                                )
                            }
                            Text(
                                text = stringResource(
                                    MR.strings.ink_buscando_qualidades,
                                ),
                                color = Color(0xFFB9BED6),
                            )
                        }
                        erroQualidade != null &&
                            alternativasQualidade.isEmpty() -> {
                            Text(
                                text = erroQualidade.orEmpty(),
                                color = Color(0xFFB9BED6),
                            )
                        }
                        else -> {
                            alternativasQualidade
                                .sortedWith(
                                    compareByDescending<
                                        AlternativaVideoPlayer,
                                        > { it.resolucao ?: -1 }
                                        .thenByDescending {
                                            it.bitrate ?: -1
                                        }
                                        .thenByDescending {
                                            it.preferido
                                        },
                                )
                                .forEach { alternativa ->
                                    val atual =
                                        alternativa.url ==
                                            uri.toString()
                                    val rotuloQualidade =
                                        alternativa.resolucao
                                            ?.let { it.toString() + "p" }
                                    val rotuloBitrate =
                                        alternativa.bitrate?.let { valor ->
                                            when {
                                                valor >= 100_000 -> {
                                                    val mbps =
                                                        valor / 1_000_000.0
                                                    String.format(
                                                        java.util.Locale(
                                                            "pt",
                                                            "BR",
                                                        ),
                                                        "%.2f Mbps",
                                                        mbps,
                                                    )
                                                }
                                                valor >= 1_000 ->
                                                    (valor / 1_000)
                                                        .toString() +
                                                        " kbps"
                                                else ->
                                                    valor.toString() +
                                                        " kbps"
                                            }
                                        }
                                    val extras = listOfNotNull(
                                        rotuloQualidade,
                                        rotuloBitrate,
                                        if (atual) {
                                            stringResource(
                                                MR.strings
                                                    .ink_qualidade_atual,
                                            )
                                        } else {
                                            null
                                        },
                                    )
                                    Column(
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clickable(
                                                enabled = !atual,
                                            ) {
                                                trocarVideo(
                                                    alternativa,
                                                )
                                            }
                                            .padding(vertical = 10.dp),
                                    ) {
                                        Text(
                                            text = listOf(
                                                alternativa.servidor,
                                                alternativa.titulo,
                                            ).filter {
                                                it.isNotBlank()
                                            }.joinToString(" - "),
                                            color = if (atual) {
                                                Color(0xFF06B6D4)
                                            } else {
                                                Color.White
                                            },
                                            fontWeight = if (atual) {
                                                FontWeight.Bold
                                            } else {
                                                FontWeight.Normal
                                            },
                                            style = MaterialTheme
                                                .typography.bodyLarge,
                                        )
                                        if (extras.isNotEmpty()) {
                                            Text(
                                                text = extras
                                                    .joinToString(" - "),
                                                color = Color(
                                                    0xFFB9BED6,
                                                ),
                                                style = MaterialTheme
                                                    .typography
                                                    .bodyMedium,
                                            )
                                        }
                                    }
                                }
                        }
                    }
                    Spacer(Modifier.height(24.dp))
                }
            }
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
                        text = stringResource(MR.strings.ink_audio_e_legendas),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_audio),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    if (faixasAudio.isEmpty()) {
                        Text(
                            text = stringResource(MR.strings.ink_nenhuma_faixa_de_audio_encontrada),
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
                    // INKVERSE (sugestoes 9): atraso do
                    // audio em passos de 0,1s, de -2s a
                    // +2s, valendo na hora.
                    Text(
                        text = stringResource(
                            MR.strings.ink_atraso_do_audio,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_atraso_do_audio_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    val atrasoAbsMs = if (atrasoAudioMs >= 0) {
                        atrasoAudioMs
                    } else {
                        -atrasoAudioMs
                    }
                    val atrasoTexto = when {
                        atrasoAudioMs > 0 -> "+"
                        atrasoAudioMs < 0 -> "-"
                        else -> ""
                    } + (atrasoAbsMs / 1000) + "," +
                        ((atrasoAbsMs % 1000) / 100) + "s"
                    Row(
                        verticalAlignment =
                        Alignment.CenterVertically,
                    ) {
                        TextButton(
                            onClick = {
                                ajustarAtrasoAudio(
                                    atrasoAudioMs - 100,
                                )
                            },
                            enabled = atrasoAudioMs > -2000,
                        ) {
                            Text(text = "-0,1s")
                        }
                        Text(
                            text = atrasoTexto,
                            fontWeight = FontWeight.Bold,
                            color = Color.White,
                        )
                        TextButton(
                            onClick = {
                                ajustarAtrasoAudio(
                                    atrasoAudioMs + 100,
                                )
                            },
                            enabled = atrasoAudioMs < 2000,
                        ) {
                            Text(text = "+0,1s")
                        }
                        TextButton(
                            onClick = { ajustarAtrasoAudio(0) },
                            enabled = atrasoAudioMs != 0,
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings.ink_zerar_atraso,
                                ),
                            )
                        }
                    }
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_legenda),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    LinhaFaixa(
                        rotulo = stringResource(MR.strings.ink_desligar_legenda),
                        selecionada = legendaDesligada,
                        onClick = { escolherFaixa("sid", null) },
                    )
                    if (faixasLegenda.isEmpty()) {
                        Text(
                            text = stringResource(MR.strings.ink_nenhuma_legenda_encontrada),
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
                    Spacer(Modifier.height(16.dp))
                    // INKVERSE (sugestoes 14): legenda de
                    // arquivo do celular (.srt, .ass,
                    // .vtt), pelo seletor do Android.
                    Text(
                        text = stringResource(
                            MR.strings.ink_legenda_do_celular,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_legenda_do_celular_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    LinhaFaixa(
                        rotulo = stringResource(
                            if (carregandoLegendaArquivo) {
                                MR.strings.ink_carregando_legenda
                            } else {
                                MR.strings
                                    .ink_escolher_arquivo_legenda
                            },
                        ),
                        selecionada = legendaArquivoNome != null &&
                            !legendaDesligada,
                        onClick = {
                            if (castAtivo) {
                                menuFaixasAberto = false
                                aviso = "Legenda do celular " +
                                    "não funciona " +
                                    "transmitindo pra TV"
                                mostrarControles()
                            } else if (!carregandoLegendaArquivo) {
                                seletorLegendaArquivo.launch(
                                    arrayOf(
                                        "application/x-subrip",
                                        "text/vtt",
                                        "text/plain",
                                        "application/octet-stream",
                                    ),
                                )
                            }
                        },
                    )
                    val nomeLegendaArquivo = legendaArquivoNome
                    if (nomeLegendaArquivo != null) {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_legenda_arquivo_atual,
                            ) + ": " + nomeLegendaArquivo,
                            color = Color(0xFFB9BED6),
                            style =
                            MaterialTheme.typography.bodySmall,
                            modifier = Modifier
                                .padding(horizontal = 14.dp),
                        )
                    }
                    Spacer(Modifier.height(16.dp))
                    // INKVERSE pacote 172 (item 15 do PDF):
                    // legenda da internet (OpenSubtitles).
                    // Sem chave guardada, explica como pegar
                    // a gratuita; com chave, busca pelo
                    // titulo/episodio e aplica na hora.
                    Text(
                        text = stringResource(
                            MR.strings.ink_legenda_internet,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_legenda_internet_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    if (LegendasInternet.chave(context).isBlank()) {
                        Text(
                            text = stringResource(
                                MR.strings
                                    .ink_sem_chave_opensubtitles,
                            ),
                            color = Color(0xFFB9BED6),
                            style =
                            MaterialTheme.typography.bodySmall,
                            modifier = Modifier
                                .padding(horizontal = 14.dp),
                        )
                        LinhaFaixa(
                            rotulo = stringResource(
                                MR.strings.ink_como_pegar_chave,
                            ),
                            selecionada = false,
                            onClick = {
                                runCatching {
                                    context.startActivity(
                                        Intent(
                                            Intent.ACTION_VIEW,
                                            Uri.parse(
                                                LegendasInternet
                                                    .URL_CHAVE,
                                            ),
                                        ),
                                    )
                                }
                            },
                        )
                    } else {
                        LinhaFaixa(
                            rotulo = stringResource(
                                if (buscandoLegendaInternet) {
                                    MR.strings
                                        .ink_buscando_legenda_internet
                                } else if (
                                    baixandoLegendaInternet
                                ) {
                                    MR.strings.ink_baixando_legenda
                                } else {
                                    MR.strings
                                        .ink_buscar_legenda_internet
                                },
                            ),
                            selecionada = false,
                            onClick = {
                                if (!buscandoLegendaInternet &&
                                    !baixandoLegendaInternet
                                ) {
                                    buscarLegendaInternet()
                                }
                            },
                        )
                        val erroInternet = erroLegendaInternet
                        if (erroInternet != null) {
                            Text(
                                text = erroInternet,
                                color = Color(0xFFFCA5A5),
                                style = MaterialTheme
                                    .typography.bodySmall,
                                modifier = Modifier
                                    .padding(horizontal = 14.dp),
                            )
                        } else if (buscouLegendaInternet &&
                            resultadosLegendaInternet.isEmpty() &&
                            !buscandoLegendaInternet
                        ) {
                            Text(
                                text = stringResource(
                                    MR.strings
                                        .ink_nenhuma_legenda_internet,
                                ),
                                color = Color(0xFFB9BED6),
                                style = MaterialTheme
                                    .typography.bodySmall,
                                modifier = Modifier
                                    .padding(horizontal = 14.dp),
                            )
                        }
                        resultadosLegendaInternet.forEach { legenda ->
                            val rotuloLegenda =
                                LegendasInternet.nomeIdioma(
                                    legenda.idioma,
                                ) + " - " +
                                    legenda.release.ifBlank {
                                        legenda.nomeArquivo
                                    } + " (" + legenda.downloads +
                                    " downloads)" +
                                    if (legenda.surdos) {
                                        " - " + stringResource(
                                            MR.strings
                                                .ink_legenda_surdos,
                                        )
                                    } else {
                                        ""
                                    }
                            LinhaFaixa(
                                rotulo = rotuloLegenda,
                                selecionada = false,
                                onClick = {
                                    if (!baixandoLegendaInternet) {
                                        baixarLegendaInternet(
                                            legenda,
                                        )
                                    }
                                },
                            )
                        }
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
                        stringResource(MR.strings.ink_dormir_no_fim_do_episodio)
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
                        text = stringResource(MR.strings.ink_mais_opcoes),
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_temporizador_pra_dormir),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    LinhaFaixa(
                        rotulo = stringResource(MR.strings.ink_desligado),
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
                        rotulo = stringResource(MR.strings.ink_no_fim_do_episodio),
                        selecionada = dormirFimEpisodio,
                        onClick = { definirDormir(null, true) },
                    )
                    Spacer(Modifier.height(16.dp))
                    // INKVERSE (sugestoes 10): repetir
                    // trecho A-B. A folha fica aberta ao
                    // marcar, pra ele esperar o momento
                    // do B com o video tocando atras.
                    Text(
                        text = stringResource(
                            MR.strings.ink_repetir_trecho_ab,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_repetir_trecho_ab_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    val pontoAMarcado = repeticaoAMs
                    LinhaFaixa(
                        rotulo = if (pontoAMarcado != null) {
                            stringResource(
                                MR.strings.ink_ponto_a,
                            ) + ": " +
                                formatarTempo(pontoAMarcado)
                        } else {
                            stringResource(
                                MR.strings.ink_marcar_ponto_a,
                            )
                        },
                        selecionada = pontoAMarcado != null,
                        onClick = { marcarRepeticaoA() },
                    )
                    val pontoBMarcado = repeticaoBMs
                    LinhaFaixa(
                        rotulo = if (pontoBMarcado != null) {
                            stringResource(
                                MR.strings.ink_ponto_b,
                            ) + ": " +
                                formatarTempo(pontoBMarcado)
                        } else {
                            stringResource(
                                MR.strings.ink_marcar_ponto_b,
                            )
                        },
                        selecionada = pontoBMarcado != null,
                        onClick = { marcarRepeticaoB() },
                    )
                    if (pontoAMarcado != null ||
                        pontoBMarcado != null
                    ) {
                        LinhaFaixa(
                            rotulo = stringResource(
                                MR.strings.ink_desligar_repeticao,
                            ),
                            selecionada = false,
                            onClick = { desligarRepeticao() },
                        )
                    }
                    Spacer(Modifier.height(16.dp))
                    // INKVERSE (sugestoes 12): modo
                    // noite de volume, ligavel na
                    // hora sem reiniciar o episodio.
                    Text(
                        text = stringResource(
                            MR.strings.ink_modo_noite_volume,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_modo_noite_volume_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    LinhaFaixa(
                        rotulo = stringResource(
                            MR.strings.ink_modo_noite_volume,
                        ),
                        selecionada = modoNoiteVolume,
                        onClick = { alternarModoNoite() },
                    )
                    Spacer(Modifier.height(16.dp))
                    // INKVERSE (sugestoes 13): gravar
                    // trecho em GIF pra compartilhar,
                    // salvo em Pictures/INKVERSE.
                    Text(
                        text = stringResource(
                            MR.strings.ink_gravar_trecho_gif,
                        ),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(2.dp))
                    Text(
                        text = stringResource(
                            MR.strings.ink_gravar_trecho_gif_sub,
                        ),
                        color = Color(0xFFB9BED6),
                        style = MaterialTheme.typography.bodySmall,
                    )
                    Spacer(Modifier.height(6.dp))
                    if (gravandoGif) {
                        LinhaFaixa(
                            rotulo = stringResource(
                                MR.strings.ink_parar_gravacao_gif,
                            ),
                            selecionada = true,
                            onClick = {
                                cancelarGif = true
                                menuMaisAberto = false
                                aviso = "Parando a gravação..."
                                mostrarControles()
                            },
                        )
                    } else {
                        LinhaFaixa(
                            rotulo = stringResource(
                                MR.strings.ink_gravar_5_segundos,
                            ),
                            selecionada = false,
                            onClick = { gravarTrechoGif(5) },
                        )
                        LinhaFaixa(
                            rotulo = stringResource(
                                MR.strings.ink_gravar_10_segundos,
                            ),
                            selecionada = false,
                            onClick = { gravarTrechoGif(10) },
                        )
                    }
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_tela_e_video),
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
                        rotulo = stringResource(MR.strings.ink_so_audio_desligar_o_video),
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
                        rotulo = stringResource(MR.strings.ink_pip_janela_flutuante),
                        selecionada = false,
                        onClick = {
                            menuMaisAberto = false
                            entrarPip()
                        },
                    )
                    LinhaFaixa(
                        rotulo = if (rotacaoLivre) {
                            stringResource(MR.strings.ink_girar_tela_livre)
                        } else {
                            stringResource(MR.strings.ink_girar_tela_paisagem_travada)
                        },
                        selecionada = rotacaoLivre,
                        onClick = {
                            // INKVERSE pacote 252: girar na mao
                            // ganha do vertical automatico.
                            girarManual = true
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
                            rotulo = stringResource(MR.strings.ink_capitulos_do_episodio),
                            selecionada = false,
                            onClick = { abrirMenuCapitulos() },
                        )
                    }
                    LinhaFaixa(
                        rotulo = stringResource(MR.strings.ink_captura_de_tela_salva_na_galeria),
                        selecionada = false,
                        onClick = { capturarTela() },
                    )
                    LinhaFaixa(
                        rotulo = stringResource(MR.strings.ink_abrir_em_player_externo_vlc_mx),
                        selecionada = false,
                        onClick = { abrirPlayerExterno() },
                    )
                    Spacer(Modifier.height(16.dp))
                    Text(
                        text = stringResource(MR.strings.ink_anime4k_melhorar_imagem),
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF06B6D4),
                    )
                    Spacer(Modifier.height(6.dp))
                    listOf(
                        "desligado" to stringResource(MR.strings.ink_desligado),
                        "rapido" to stringResource(MR.strings.ink_rapido_mais_leve),
                        "equilibrado" to stringResource(MR.strings.ink_equilibrado),
                        "qualidade" to stringResource(MR.strings.ink_qualidade_mais_pesado),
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
                    // INKVERSE pacote 354: botoes do
                    // input.conf do arquivo somam aos
                    // do editor, sem repetir e no
                    // mesmo teto de linhas.
                    val botoesInput = (
                        InputConf.analisar(
                            configPlayer.inputConf,
                        ) + MpvConfigUsuario.botoesInputConf(
                            context,
                        )
                        ).distinctBy {
                        it.tecla + " " + it.comando
                    }.take(InputConf.MAX_LINHAS)
                    if (configPlayer.botaoPular85 ||
                        configPlayer.botaoVoltar85 ||
                        configPlayer.botaoLegenda ||
                        configPlayer.botaoCaptura ||
                        configPlayer.botaoVelocidade ||
                        botoesInput.isNotEmpty()
                    ) {
                        Spacer(Modifier.height(16.dp))
                        Text(
                            text = stringResource(MR.strings.ink_botoes_customizados),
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
                                rotulo = stringResource(MR.strings.ink_trocar_desligar_legenda),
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
                                rotulo = stringResource(MR.strings.ink_captura_de_tela),
                                selecionada = false,
                                onClick = { capturarTela() },
                            )
                        }
                        if (configPlayer.botaoVelocidade) {
                            LinhaFaixa(
                                rotulo = stringResource(MR.strings.ink_velocidade_1x_1_5x_2x),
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
                        text = stringResource(MR.strings.ink_capitulos_do_episodio),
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
                        text = animeTitulo?.takeIf { it.isNotBlank() } ?: stringResource(MR.strings.ink_episodios),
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

        if (erroPlayer != null && !tentandoOutroServidor) {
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
                    text = stringResource(MR.strings.ink_nao_deu_pra_tocar_este_video),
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
                        text = stringResource(MR.strings.ink_voltar_e_escolher_outro_servidor),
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
