package eu.kanade.tachiyomi.ui.player

import android.content.Context
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.mediarouter.app.MediaRouteButton
import com.google.android.gms.cast.CastMediaControlIntent
import com.google.android.gms.cast.MediaInfo
import com.google.android.gms.cast.MediaLoadOptions
import com.google.android.gms.cast.MediaMetadata
import com.google.android.gms.cast.MediaSeekOptions
import com.google.android.gms.cast.MediaStatus
import com.google.android.gms.cast.MediaTrack
import com.google.android.gms.cast.framework.CastContext
import com.google.android.gms.cast.framework.CastOptions
import com.google.android.gms.cast.framework.CastSession
import com.google.android.gms.cast.framework.OptionsProvider
import com.google.android.gms.cast.framework.SessionManagerListener
import com.google.android.gms.cast.framework.SessionProvider
import com.google.android.gms.cast.framework.media.RemoteMediaClient

// INKVERSE (auditoria 67): Chromecast no player, no
// padrao AniZen/Aniyomi e do Cast do Android. O
// receptor e o padrao do Google (sem registro de
// app proprio): o celular manda o link do episodio
// pra TV e continua controlando play, pausa e pulo.
// Qualquer falha vira aviso em portugues e o
// episodio continua no celular, sem derrubar o
// player. Sem servicos do Google no aparelho, o
// botao nem aparece.

class InkverseCastOptionsProvider : OptionsProvider {

    override fun getCastOptions(context: Context): CastOptions {
        return CastOptions.Builder()
            .setReceiverApplicationId(
                CastMediaControlIntent
                    .DEFAULT_MEDIA_RECEIVER_APPLICATION_ID,
            )
            .build()
    }

    override fun getAdditionalSessionProviders(
        context: Context,
    ): List<SessionProvider>? {
        return null
    }
}

// Motivo em portugues quando o episodio nao da pra
// transmitir, ou null quando da. A TV busca o video
// sozinha, entao ela so aceita link http/https em
// formato que ela entende e sem cabecalho protegido
// (cookie, autorizacao, referer), que o receptor
// padrao nao tem como mandar.
internal fun motivoNaoTransmite(
    url: String,
    headers: Map<String, String>,
): String? {
    val texto = url.trim()
    val minusculo = texto.lowercase()
    val caminho = minusculo.substringBefore("?")
    if (texto.isBlank()) {
        return "Este episódio não tem link pra transmitir pra TV."
    }
    if (minusculo.startsWith("magnet:") ||
        caminho.endsWith(".torrent")
    ) {
        return "Torrent não transmite pra TV: ele toca pelo " +
            "motor do celular. Escolha outro servidor pra " +
            "assistir na TV."
    }
    if (minusculo.contains("localhost") ||
        minusculo.contains("127.0.0.1")
    ) {
        return "Este servidor é local do celular e a TV não " +
            "alcança ele. Escolha outro servidor pra " +
            "assistir na TV."
    }
    if (!minusculo.startsWith("http://") &&
        !minusculo.startsWith("https://")
    ) {
        return "Vídeo baixado ou arquivo do celular não " +
            "transmite pra TV. Abra o episódio online pra " +
            "assistir na TV."
    }
    if (caminho.endsWith(".mpd")) {
        return "Este servidor usa DASH, que a TV não toca " +
            "pelo receptor padrão. Escolha outro servidor " +
            "ou qualidade pra assistir na TV."
    }
    val protegido = headers.keys.any { chave ->
        chave.lowercase() in setOf(
            "cookie",
            "authorization",
            "referer",
        )
    }
    if (protegido) {
        return "Este link é protegido pela fonte e a TV " +
            "não consegue abrir ele sozinha. Escolha outro " +
            "servidor pra assistir na TV."
    }
    val formatoRuim = listOf(
        ".avi",
        ".flv",
        ".wmv",
        ".rmvb",
        ".ts",
    ).any { caminho.endsWith(it) }
    if (formatoRuim) {
        return "A TV não entende o formato deste vídeo. " +
            "Escolha outro servidor ou qualidade pra " +
            "assistir na TV."
    }
    return null
}

private fun tipoConteudoCast(url: String): String {
    val caminho = url.lowercase().substringBefore("?")
    return when {
        caminho.endsWith(".m3u8") -> "application/x-mpegURL"
        caminho.endsWith(".webm") -> "video/webm"
        caminho.endsWith(".mkv") -> "video/x-matroska"
        caminho.endsWith(".mov") -> "video/quicktime"
        else -> "video/mp4"
    }
}

internal class ControladorChromecast(context: Context) {

    private val appContext = context.applicationContext

    // Chamados na thread principal pelo Cast.
    var onSessao: ((Boolean, String?) -> Unit)? = null
    var onErro: ((String) -> Unit)? = null

    private val castContext: CastContext? = runCatching {
        CastContext.getSharedInstance(appContext)
    }.getOrNull()

    private var sessao: CastSession? =
        castContext?.sessionManager?.currentCastSession

    private var jaTransmitiu = false

    private val retornoMidia = object : RemoteMediaClient.Callback() {
        override fun onStatusUpdated() {
            val cliente = cliente() ?: return
            if (jaTransmitiu &&
                cliente.playerState == MediaStatus.PLAYER_STATE_IDLE &&
                cliente.idleReason == MediaStatus.IDLE_REASON_ERROR
            ) {
                jaTransmitiu = false
                onErro?.invoke(
                    "A TV não conseguiu tocar este vídeo. " +
                        "Ele voltou pro celular; tente outro " +
                        "servidor ou qualidade.",
                )
            }
        }
    }

    private val ouvinteSessao =
        object : SessionManagerListener<CastSession> {
            override fun onSessionStarted(
                session: CastSession,
                sessionId: String,
            ) {
                sessao = session
                registrarRetorno(session)
                onSessao?.invoke(true, nome(session))
            }

            override fun onSessionResumed(
                session: CastSession,
                wasSuspended: Boolean,
            ) {
                sessao = session
                registrarRetorno(session)
                onSessao?.invoke(true, nome(session))
            }

            override fun onSessionEnded(
                session: CastSession,
                error: Int,
            ) {
                desregistrarRetorno(session)
                sessao = null
                jaTransmitiu = false
                onSessao?.invoke(false, null)
            }

            override fun onSessionStartFailed(
                session: CastSession,
                error: Int,
            ) {
                sessao = null
                onErro?.invoke(
                    "Não consegui conectar na TV. Confira se " +
                        "ela está ligada e na mesma rede Wi-Fi " +
                        "do celular.",
                )
            }

            override fun onSessionResumeFailed(
                session: CastSession,
                error: Int,
            ) {
                sessao = null
                onErro?.invoke(
                    "Não consegui voltar pra TV. Toque no " +
                        "botão de transmitir e escolha a TV " +
                        "de novo.",
                )
            }

            override fun onSessionStarting(session: CastSession) = Unit

            override fun onSessionEnding(session: CastSession) = Unit

            override fun onSessionResuming(
                session: CastSession,
                sessionId: String,
            ) = Unit

            override fun onSessionSuspended(
                session: CastSession,
                reason: Int,
            ) = Unit
        }

    init {
        runCatching {
            castContext?.sessionManager?.addSessionManagerListener(
                ouvinteSessao,
                CastSession::class.java,
            )
        }
        sessao?.let { registrarRetorno(it) }
    }

    fun disponivel(): Boolean =
        castContext?.mergedSelector != null

    fun conectado(): Boolean = sessao?.isConnected == true

    fun nomeAparelho(): String? = sessao?.let { nome(it) }

    private fun nome(session: CastSession): String? {
        return runCatching {
            session.castDevice?.friendlyName
        }.getOrNull()?.takeIf { it.isNotBlank() }
    }

    private fun cliente(): RemoteMediaClient? {
        return runCatching { sessao?.remoteMediaClient }
            .getOrNull()
    }

    private fun registrarRetorno(session: CastSession) {
        runCatching {
            session.remoteMediaClient
                ?.registerCallback(retornoMidia)
        }
    }

    private fun desregistrarRetorno(session: CastSession) {
        runCatching {
            session.remoteMediaClient
                ?.unregisterCallback(retornoMidia)
        }
    }

    // Manda o episodio pra TV comecando na posicao
    // atual do celular. Legenda externa so vai junto
    // se for WebVTT por http, que e o que o receptor
    // padrao entende; o resto fica so no celular.
    fun transmitir(
        url: String,
        titulo: String?,
        subtitulo: String?,
        legendas: List<Pair<String, String>>,
        posicaoMs: Long,
        onResultado: (Boolean, String?) -> Unit,
    ) {
        val cliente = cliente()
        if (cliente == null) {
            onResultado(
                false,
                "Conecte numa TV primeiro, pelo botão de " +
                    "transmitir.",
            )
            return
        }
        val metadados = MediaMetadata(MediaMetadata.MEDIA_TYPE_MOVIE)
        if (!titulo.isNullOrBlank()) {
            metadados.putString(MediaMetadata.KEY_TITLE, titulo)
        }
        if (!subtitulo.isNullOrBlank()) {
            metadados.putString(
                MediaMetadata.KEY_SUBTITLE,
                subtitulo,
            )
        }
        val faixasLegenda = legendas
            .filter { (urlLegenda, _) ->
                val caminho = urlLegenda.lowercase()
                    .substringBefore("?")
                (
                    caminho.startsWith("http://") ||
                        caminho.startsWith("https://")
                    ) &&
                    caminho.endsWith(".vtt")
            }
            .mapIndexed { indice, (urlLegenda, idioma) ->
                MediaTrack.Builder(
                    (indice + 1).toLong(),
                    MediaTrack.TYPE_TEXT,
                )
                    .setSubtype(MediaTrack.SUBTYPE_SUBTITLES)
                    .setContentId(urlLegenda)
                    .setContentType("text/vtt")
                    .setLanguage(idioma.ifBlank { "pt" })
                    .setName(idioma.uppercase().ifBlank { "PT" })
                    .build()
            }
        val mediaInfo = MediaInfo.Builder(url)
            .setStreamType(MediaInfo.STREAM_TYPE_BUFFERED)
            .setContentType(tipoConteudoCast(url))
            .setMetadata(metadados)
            .apply {
                if (faixasLegenda.isNotEmpty()) {
                    setMediaTracks(faixasLegenda)
                }
            }
            .build()
        val opcoes = MediaLoadOptions.Builder()
            .setAutoplay(true)
            .setPlayPosition(posicaoMs.coerceAtLeast(0L))
            .apply {
                if (faixasLegenda.isNotEmpty()) {
                    setActiveTrackIds(
                        longArrayOf(faixasLegenda.first().id),
                    )
                }
            }
            .build()
        jaTransmitiu = false
        runCatching {
            cliente.load(mediaInfo, opcoes)
                .setResultCallback { resultado ->
                    if (resultado.status.isSuccess) {
                        jaTransmitiu = true
                        onResultado(true, null)
                    } else {
                        onResultado(
                            false,
                            "A TV não conseguiu abrir este " +
                                "vídeo. Ele continua no " +
                                "celular; tente outro servidor " +
                                "ou qualidade.",
                        )
                    }
                }
        }.onFailure {
            onResultado(
                false,
                "Não consegui mandar o vídeo pra TV. Ele " +
                    "continua no celular.",
            )
        }
    }

    fun alternarPausa(pausadoAgora: Boolean) {
        runCatching {
            if (pausadoAgora) cliente()?.play() else cliente()?.pause()
        }
    }

    fun pausar() {
        runCatching { cliente()?.pause() }
    }

    fun buscar(posicaoMs: Long) {
        runCatching {
            cliente()?.seek(
                MediaSeekOptions.Builder()
                    .setPosition(posicaoMs.coerceAtLeast(0L))
                    .setResumeState(
                        MediaSeekOptions.RESUME_STATE_UNCHANGED,
                    )
                    .build(),
            )
        }
    }

    fun pular(segundos: Int, posicaoAtualMs: Long, duracaoMs: Long) {
        val destino = (posicaoAtualMs + segundos * 1000L)
            .coerceAtLeast(0L)
        buscar(
            if (duracaoMs > 0) {
                destino.coerceAtMost(duracaoMs)
            } else {
                destino
            },
        )
    }

    fun velocidade(valor: Double) {
        runCatching { cliente()?.setPlaybackRate(valor) }
    }

    fun posicaoMs(): Long {
        return runCatching {
            cliente()?.approximateStreamPosition ?: 0L
        }.getOrDefault(0L).coerceAtLeast(0L)
    }

    fun duracaoMs(): Long {
        return runCatching {
            cliente()?.streamDuration ?: 0L
        }.getOrDefault(0L).coerceAtLeast(0L)
    }

    fun pausado(): Boolean {
        return runCatching { cliente()?.isPaused ?: true }
            .getOrDefault(true)
    }

    fun terminou(): Boolean {
        val cliente = cliente() ?: return false
        return runCatching {
            cliente.playerState == MediaStatus.PLAYER_STATE_IDLE &&
                cliente.idleReason ==
                MediaStatus.IDLE_REASON_FINISHED
        }.getOrDefault(false)
    }

    fun encerrarSessao() {
        runCatching {
            castContext?.sessionManager?.endCurrentSession(true)
        }
    }

    fun liberar() {
        sessao?.let { desregistrarRetorno(it) }
        runCatching {
            castContext?.sessionManager
                ?.removeSessionManagerListener(
                    ouvinteSessao,
                    CastSession::class.java,
                )
        }
    }

    // Botao padrao do Cast: tocar abre a escolha da
    // TV na rede e, conectado, o controle da sessao.
    // Sem servicos do Google, devolve null e o
    // player nem mostra o botao.
    fun criarBotao(context: Context): MediaRouteButton? {
        // O seletor pode vir vazio nas versoes do
        // Cast declaradas no projeto; sem ele, o
        // player nem mostra o botao. A cor do
        // icone vem do tema da biblioteca
        // (mediaRouteButtonTint): o botao do
        // mediarouter 1.7.0 nao tem setColorFilter.
        val seletor = castContext?.mergedSelector
            ?: return null
        return runCatching {
            MediaRouteButton(context).apply {
                routeSelector = seletor
            }
        }.getOrNull()
    }
}

// Botao "TV" no topo do player, no mesmo desenho
// das outras acoes (icone em cima, nome embaixo).
@Composable
internal fun BotaoTransmitirTv(
    controlador: ControladorChromecast,
) {
    if (!controlador.disponivel()) return
    Column(
        modifier = Modifier.padding(horizontal = 4.dp, vertical = 2.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        AndroidView(
            factory = { contexto ->
                controlador.criarBotao(contexto)
                    ?: android.view.View(contexto)
            },
            modifier = Modifier.size(34.dp),
        )
        Text(
            text = "TV",
            color = Color.White,
            style = MaterialTheme.typography.labelSmall,
            maxLines = 1,
        )
    }
}
