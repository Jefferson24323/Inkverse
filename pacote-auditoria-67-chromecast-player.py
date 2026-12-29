#!/usr/bin/env python3
# INKVERSE - auditoria 67: Chromecast no player
# (pedido do Jefferson em 2026-12-29 10:56, proximo
# item da lista guardada depois do Anime4K do
# pacote 66, ja aplicado e conferido).
# Botao TV no topo do player abre a escolha do
# aparelho na rede (botao padrao do Cast); o
# episodio vai pra TV na posicao atual e play,
# pausa, pulo, barra, velocidade e pular abertura
# mandam nela, com posicao e historico salvos
# igual ao assistir no celular. Desconectar volta
# pro celular no mesmo ponto; trocar de episodio
# mantem a sessao. Receptor padrao do Google, sem
# registro de app proprio, no padrao AniZen/Aniyomi.
# Limites: a TV busca o video sozinha, entao so
# link http/https em formato que ela entende;
# torrent, servidor local, DASH, link protegido
# (cookie/autorizacao/referer) e arquivo baixado
# avisam em portugues e nao transmitem. Legenda
# externa so vai junto se for WebVTT por http.
# Sem servicos do Google, o botao nem aparece.
# Idempotente e de estado parcialmente aplicado:
# valida tudo antes de escrever qualquer arquivo.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
ACTIVITY = RAIZ / (PLAYER + "PlayerActivity.kt")
CHROMECAST = RAIZ / (PLAYER + "ChromecastPlayer.kt")
TOML = RAIZ / "gradle/libs.versions.toml"
GRADLE = RAIZ / "app/build.gradle.kts"
MANIFEST = RAIZ / "app/src/main/AndroidManifest.xml"
README = RAIZ / "README.md"

ARQUIVO_CHROMECAST = 'package eu.kanade.tachiyomi.ui.player\n\nimport android.content.Context\nimport android.graphics.Color as CorAndroid\nimport androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.layout.size\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.Text\nimport androidx.compose.runtime.Composable\nimport androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.unit.dp\nimport androidx.compose.ui.viewinterop.AndroidView\nimport androidx.mediarouter.app.MediaRouteButton\nimport com.google.android.gms.cast.CastMediaControlIntent\nimport com.google.android.gms.cast.MediaInfo\nimport com.google.android.gms.cast.MediaLoadOptions\nimport com.google.android.gms.cast.MediaMetadata\nimport com.google.android.gms.cast.MediaSeekOptions\nimport com.google.android.gms.cast.MediaStatus\nimport com.google.android.gms.cast.MediaTrack\nimport com.google.android.gms.cast.framework.CastContext\nimport com.google.android.gms.cast.framework.CastOptions\nimport com.google.android.gms.cast.framework.CastSession\nimport com.google.android.gms.cast.framework.OptionsProvider\nimport com.google.android.gms.cast.framework.SessionManagerListener\nimport com.google.android.gms.cast.framework.SessionProvider\nimport com.google.android.gms.cast.framework.media.RemoteMediaClient\n\n// INKVERSE (auditoria 67): Chromecast no player, no\n// padrao AniZen/Aniyomi e do Cast do Android. O\n// receptor e o padrao do Google (sem registro de\n// app proprio): o celular manda o link do episodio\n// pra TV e continua controlando play, pausa e pulo.\n// Qualquer falha vira aviso em portugues e o\n// episodio continua no celular, sem derrubar o\n// player. Sem servicos do Google no aparelho, o\n// botao nem aparece.\n\nclass InkverseCastOptionsProvider : OptionsProvider {\n\n    override fun getCastOptions(context: Context): CastOptions {\n        return CastOptions.Builder()\n            .setReceiverApplicationId(\n                CastMediaControlIntent\n                    .DEFAULT_MEDIA_RECEIVER_APPLICATION_ID,\n            )\n            .build()\n    }\n\n    override fun getAdditionalSessionProviders(\n        context: Context,\n    ): List<SessionProvider>? {\n        return null\n    }\n}\n\n// Motivo em portugues quando o episodio nao da pra\n// transmitir, ou null quando da. A TV busca o video\n// sozinha, entao ela so aceita link http/https em\n// formato que ela entende e sem cabecalho protegido\n// (cookie, autorizacao, referer), que o receptor\n// padrao nao tem como mandar.\ninternal fun motivoNaoTransmite(\n    url: String,\n    headers: Map<String, String>,\n): String? {\n    val texto = url.trim()\n    val minusculo = texto.lowercase()\n    val caminho = minusculo.substringBefore("?")\n    if (texto.isBlank()) {\n        return "Este episódio não tem link pra transmitir pra TV."\n    }\n    if (minusculo.startsWith("magnet:") ||\n        caminho.endsWith(".torrent")\n    ) {\n        return "Torrent não transmite pra TV: ele toca pelo " +\n            "motor do celular. Escolha outro servidor pra " +\n            "assistir na TV."\n    }\n    if (minusculo.contains("localhost") ||\n        minusculo.contains("127.0.0.1")\n    ) {\n        return "Este servidor é local do celular e a TV não " +\n            "alcança ele. Escolha outro servidor pra " +\n            "assistir na TV."\n    }\n    if (!minusculo.startsWith("http://") &&\n        !minusculo.startsWith("https://")\n    ) {\n        return "Vídeo baixado ou arquivo do celular não " +\n            "transmite pra TV. Abra o episódio online pra " +\n            "assistir na TV."\n    }\n    if (caminho.endsWith(".mpd")) {\n        return "Este servidor usa DASH, que a TV não toca " +\n            "pelo receptor padrão. Escolha outro servidor " +\n            "ou qualidade pra assistir na TV."\n    }\n    val protegido = headers.keys.any { chave ->\n        chave.lowercase() in setOf(\n            "cookie",\n            "authorization",\n            "referer",\n        )\n    }\n    if (protegido) {\n        return "Este link é protegido pela fonte e a TV " +\n            "não consegue abrir ele sozinha. Escolha outro " +\n            "servidor pra assistir na TV."\n    }\n    val formatoRuim = listOf(\n        ".avi",\n        ".flv",\n        ".wmv",\n        ".rmvb",\n        ".ts",\n    ).any { caminho.endsWith(it) }\n    if (formatoRuim) {\n        return "A TV não entende o formato deste vídeo. " +\n            "Escolha outro servidor ou qualidade pra " +\n            "assistir na TV."\n    }\n    return null\n}\n\nprivate fun tipoConteudoCast(url: String): String {\n    val caminho = url.lowercase().substringBefore("?")\n    return when {\n        caminho.endsWith(".m3u8") -> "application/x-mpegURL"\n        caminho.endsWith(".webm") -> "video/webm"\n        caminho.endsWith(".mkv") -> "video/x-matroska"\n        caminho.endsWith(".mov") -> "video/quicktime"\n        else -> "video/mp4"\n    }\n}\n\ninternal class ControladorChromecast(context: Context) {\n\n    private val appContext = context.applicationContext\n\n    // Chamados na thread principal pelo Cast.\n    var onSessao: ((Boolean, String?) -> Unit)? = null\n    var onErro: ((String) -> Unit)? = null\n\n    private val castContext: CastContext? = runCatching {\n        CastContext.getSharedInstance(appContext)\n    }.getOrNull()\n\n    private var sessao: CastSession? =\n        castContext?.sessionManager?.currentCastSession\n\n    private var jaTransmitiu = false\n\n    private val retornoMidia = object : RemoteMediaClient.Callback() {\n        override fun onStatusUpdated() {\n            val cliente = cliente() ?: return\n            if (jaTransmitiu &&\n                cliente.playerState == MediaStatus.PLAYER_STATE_IDLE &&\n                cliente.idleReason == MediaStatus.IDLE_REASON_ERROR\n            ) {\n                jaTransmitiu = false\n                onErro?.invoke(\n                    "A TV não conseguiu tocar este vídeo. " +\n                        "Ele voltou pro celular; tente outro " +\n                        "servidor ou qualidade.",\n                )\n            }\n        }\n    }\n\n    private val ouvinteSessao =\n        object : SessionManagerListener<CastSession> {\n            override fun onSessionStarted(\n                session: CastSession,\n                sessionId: String,\n            ) {\n                sessao = session\n                registrarRetorno(session)\n                onSessao?.invoke(true, nome(session))\n            }\n\n            override fun onSessionResumed(\n                session: CastSession,\n                wasSuspended: Boolean,\n            ) {\n                sessao = session\n                registrarRetorno(session)\n                onSessao?.invoke(true, nome(session))\n            }\n\n            override fun onSessionEnded(\n                session: CastSession,\n                error: Int,\n            ) {\n                desregistrarRetorno(session)\n                sessao = null\n                jaTransmitiu = false\n                onSessao?.invoke(false, null)\n            }\n\n            override fun onSessionStartFailed(\n                session: CastSession,\n                error: Int,\n            ) {\n                sessao = null\n                onErro?.invoke(\n                    "Não consegui conectar na TV. Confira se " +\n                        "ela está ligada e na mesma rede Wi-Fi " +\n                        "do celular.",\n                )\n            }\n\n            override fun onSessionResumeFailed(\n                session: CastSession,\n                error: Int,\n            ) {\n                sessao = null\n                onErro?.invoke(\n                    "Não consegui voltar pra TV. Toque no " +\n                        "botão de transmitir e escolha a TV " +\n                        "de novo.",\n                )\n            }\n\n            override fun onSessionStarting(session: CastSession) = Unit\n\n            override fun onSessionEnding(session: CastSession) = Unit\n\n            override fun onSessionResuming(\n                session: CastSession,\n                sessionId: String,\n            ) = Unit\n\n            override fun onSessionSuspended(\n                session: CastSession,\n                reason: Int,\n            ) = Unit\n        }\n\n    init {\n        runCatching {\n            castContext?.sessionManager?.addSessionManagerListener(\n                ouvinteSessao,\n                CastSession::class.java,\n            )\n        }\n        sessao?.let { registrarRetorno(it) }\n    }\n\n    fun disponivel(): Boolean = castContext != null\n\n    fun conectado(): Boolean = sessao?.isConnected == true\n\n    fun nomeAparelho(): String? = sessao?.let { nome(it) }\n\n    private fun nome(session: CastSession): String? {\n        return runCatching {\n            session.castDevice?.friendlyName\n        }.getOrNull()?.takeIf { it.isNotBlank() }\n    }\n\n    private fun cliente(): RemoteMediaClient? {\n        return runCatching { sessao?.remoteMediaClient }\n            .getOrNull()\n    }\n\n    private fun registrarRetorno(session: CastSession) {\n        runCatching {\n            session.remoteMediaClient\n                ?.registerCallback(retornoMidia)\n        }\n    }\n\n    private fun desregistrarRetorno(session: CastSession) {\n        runCatching {\n            session.remoteMediaClient\n                ?.unregisterCallback(retornoMidia)\n        }\n    }\n\n    // Manda o episodio pra TV comecando na posicao\n    // atual do celular. Legenda externa so vai junto\n    // se for WebVTT por http, que e o que o receptor\n    // padrao entende; o resto fica so no celular.\n    fun transmitir(\n        url: String,\n        titulo: String?,\n        subtitulo: String?,\n        legendas: List<Pair<String, String>>,\n        posicaoMs: Long,\n        onResultado: (Boolean, String?) -> Unit,\n    ) {\n        val cliente = cliente()\n        if (cliente == null) {\n            onResultado(\n                false,\n                "Conecte numa TV primeiro, pelo botão de " +\n                    "transmitir.",\n            )\n            return\n        }\n        val metadados = MediaMetadata(MediaMetadata.MEDIA_TYPE_MOVIE)\n        if (!titulo.isNullOrBlank()) {\n            metadados.putString(MediaMetadata.KEY_TITLE, titulo)\n        }\n        if (!subtitulo.isNullOrBlank()) {\n            metadados.putString(\n                MediaMetadata.KEY_SUBTITLE,\n                subtitulo,\n            )\n        }\n        val faixasLegenda = legendas\n            .filter { (urlLegenda, _) ->\n                val caminho = urlLegenda.lowercase()\n                    .substringBefore("?")\n                (caminho.startsWith("http://") ||\n                    caminho.startsWith("https://")) &&\n                    caminho.endsWith(".vtt")\n            }\n            .mapIndexed { indice, (urlLegenda, idioma) ->\n                MediaTrack.Builder(\n                    (indice + 1).toLong(),\n                    MediaTrack.TYPE_TEXT,\n                )\n                    .setSubtype(MediaTrack.SUBTYPE_SUBTITLES)\n                    .setContentId(urlLegenda)\n                    .setContentType("text/vtt")\n                    .setLanguage(idioma.ifBlank { "pt" })\n                    .setName(idioma.uppercase().ifBlank { "PT" })\n                    .build()\n            }\n        val mediaInfo = MediaInfo.Builder(url)\n            .setStreamType(MediaInfo.STREAM_TYPE_BUFFERED)\n            .setContentType(tipoConteudoCast(url))\n            .setMetadata(metadados)\n            .apply {\n                if (faixasLegenda.isNotEmpty()) {\n                    setMediaTracks(faixasLegenda)\n                }\n            }\n            .build()\n        val opcoes = MediaLoadOptions.Builder()\n            .setAutoplay(true)\n            .setPlayPosition(posicaoMs.coerceAtLeast(0L))\n            .apply {\n                if (faixasLegenda.isNotEmpty()) {\n                    setActiveTrackIds(\n                        longArrayOf(faixasLegenda.first().id),\n                    )\n                }\n            }\n            .build()\n        jaTransmitiu = false\n        runCatching {\n            cliente.load(mediaInfo, opcoes)\n                .setResultCallback { resultado ->\n                    if (resultado.status.isSuccess) {\n                        jaTransmitiu = true\n                        onResultado(true, null)\n                    } else {\n                        onResultado(\n                            false,\n                            "A TV não conseguiu abrir este " +\n                                "vídeo. Ele continua no " +\n                                "celular; tente outro servidor " +\n                                "ou qualidade.",\n                        )\n                    }\n                }\n        }.onFailure {\n            onResultado(\n                false,\n                "Não consegui mandar o vídeo pra TV. Ele " +\n                    "continua no celular.",\n            )\n        }\n    }\n\n    fun alternarPausa(pausadoAgora: Boolean) {\n        runCatching {\n            if (pausadoAgora) cliente()?.play() else cliente()?.pause()\n        }\n    }\n\n    fun pausar() {\n        runCatching { cliente()?.pause() }\n    }\n\n    fun buscar(posicaoMs: Long) {\n        runCatching {\n            cliente()?.seek(\n                MediaSeekOptions.Builder()\n                    .setPosition(posicaoMs.coerceAtLeast(0L))\n                    .setResumeState(\n                        MediaSeekOptions.RESUME_STATE_UNCHANGED,\n                    )\n                    .build(),\n            )\n        }\n    }\n\n    fun pular(segundos: Int, posicaoAtualMs: Long, duracaoMs: Long) {\n        val destino = (posicaoAtualMs + segundos * 1000L)\n            .coerceAtLeast(0L)\n        buscar(\n            if (duracaoMs > 0) {\n                destino.coerceAtMost(duracaoMs)\n            } else {\n                destino\n            },\n        )\n    }\n\n    fun velocidade(valor: Double) {\n        runCatching { cliente()?.setPlaybackRate(valor) }\n    }\n\n    fun posicaoMs(): Long {\n        return runCatching {\n            cliente()?.approximateStreamPosition ?: 0L\n        }.getOrDefault(0L).coerceAtLeast(0L)\n    }\n\n    fun duracaoMs(): Long {\n        return runCatching {\n            cliente()?.streamDuration ?: 0L\n        }.getOrDefault(0L).coerceAtLeast(0L)\n    }\n\n    fun pausado(): Boolean {\n        return runCatching { cliente()?.isPaused ?: true }\n            .getOrDefault(true)\n    }\n\n    fun terminou(): Boolean {\n        val cliente = cliente() ?: return false\n        return runCatching {\n            cliente.playerState == MediaStatus.PLAYER_STATE_IDLE &&\n                cliente.idleReason ==\n                MediaStatus.IDLE_REASON_FINISHED\n        }.getOrDefault(false)\n    }\n\n    fun encerrarSessao() {\n        runCatching {\n            castContext?.sessionManager?.endCurrentSession(true)\n        }\n    }\n\n    fun liberar() {\n        sessao?.let { desregistrarRetorno(it) }\n        runCatching {\n            castContext?.sessionManager\n                ?.removeSessionManagerListener(\n                    ouvinteSessao,\n                    CastSession::class.java,\n                )\n        }\n    }\n\n    // Botao padrao do Cast: tocar abre a escolha da\n    // TV na rede e, conectado, o controle da sessao.\n    // Sem servicos do Google, devolve null e o\n    // player nem mostra o botao.\n    fun criarBotao(context: Context): MediaRouteButton? {\n        val contextoCast = castContext ?: return null\n        return runCatching {\n            MediaRouteButton(context).apply {\n                routeSelector = contextoCast.mergedSelector\n                setColorFilter(CorAndroid.WHITE)\n            }\n        }.getOrNull()\n    }\n}\n\n// Botao "TV" no topo do player, no mesmo desenho\n// das outras acoes (icone em cima, nome embaixo).\n@Composable\ninternal fun BotaoTransmitirTv(\n    controlador: ControladorChromecast,\n) {\n    if (!controlador.disponivel()) return\n    Column(\n        modifier = Modifier.padding(horizontal = 4.dp, vertical = 2.dp),\n        horizontalAlignment = Alignment.CenterHorizontally,\n    ) {\n        AndroidView(\n            factory = { contexto ->\n                controlador.criarBotao(contexto)\n                    ?: android.view.View(contexto)\n            },\n            modifier = Modifier.size(34.dp),\n        )\n        Text(\n            text = "TV",\n            color = Color.White,\n            style = MaterialTheme.typography.labelSmall,\n            maxLines = 1,\n        )\n    }\n}\n'


EDICOES = [
    (
        TOML,
        'versao mediarouter',
        'androidx-media3 = "1.8.0"\n',
        'androidx-media3 = "1.8.0"\nandroidx-mediarouter = "1.7.0"\n',
    ),
    (
        TOML,
        'versao cast',
        'photoView = "2.3.0"\n',
        'photoView = "2.3.0"\nplay-services-cast = "22.2.0"\n',
    ),
    (
        TOML,
        'bibliotecas cast e mediarouter',
        'androidx-media3-ui = { module = "androidx.media3:media3-ui", version.ref = "androidx-media3" }\n',
        'androidx-media3-ui = { module = "androidx.media3:media3-ui", version.ref = "androidx-media3" }\n# INKVERSE (auditoria 67): Chromecast no player\nandroidx-mediarouter = { module = "androidx.mediarouter:mediarouter", version.ref = "androidx-mediarouter" }\nplay-services-cast-framework = { module = "com.google.android.gms:play-services-cast-framework", version.ref = "play-services-cast" }\n',
    ),
    (
        GRADLE,
        'dependencias cast no app',
        '    implementation(libs.androidx.media3.ui)\n',
        '    implementation(libs.androidx.media3.ui)\n    // INKVERSE (auditoria 67): Chromecast no player\n    implementation(libs.androidx.mediarouter)\n    implementation(libs.play.services.cast.framework)\n',
    ),
    (
        MANIFEST,
        'provedor de opcoes do cast',
        '        <activity\n            android:name=".ui.player.PlayerActivity"\n',
        '        <!-- INKVERSE (auditoria 67): Chromecast no player -->\n        <meta-data\n            android:name="com.google.android.gms.cast.framework.OPTIONS_PROVIDER_CLASS_NAME"\n            android:value="eu.kanade.tachiyomi.ui.player.InkverseCastOptionsProvider" />\n\n        <activity\n            android:name=".ui.player.PlayerActivity"\n',
    ),
    (
        README,
        'credito chromecast',
        'A melhora de imagem Anime4K usa os shaders oficiais do [Anime4K](https://github.com/bloc97/Anime4K) (MIT), no padrão do AniZen/Aniyomi. Os tempos',
        'A melhora de imagem Anime4K usa os shaders oficiais do [Anime4K](https://github.com/bloc97/Anime4K) (MIT), no padrão do AniZen/Aniyomi. Transmitir pra TV usa o Google Cast (receptor padrão do Google), no padrão do AniZen/Aniyomi. Os tempos',
    ),
    (
        ACTIVITY,
        'import SideEffect',
        'import androidx.compose.runtime.LaunchedEffect\n',
        'import androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.SideEffect\n',
    ),
    (
        ACTIVITY,
        'estado do chromecast no player',
        '    var modoAnime4k by remember {\n        mutableStateOf(configPlayer.anime4k)\n    }\n',
        '    var modoAnime4k by remember {\n        mutableStateOf(configPlayer.anime4k)\n    }\n    // INKVERSE (auditoria 67): Chromecast. castAtivo\n    // ligado = o episodio toca na TV e os controles\n    // daqui (play, pausa, pulo, barra) mandam nela;\n    // o MPV fica pausado no celular. Ao desconectar,\n    // o episodio volta pro celular na mesma posicao.\n    var castAtivo by remember { mutableStateOf(false) }\n    var castNome by remember { mutableStateOf<String?>(null) }\n    val manterCastHolder = remember { booleanArrayOf(false) }\n    val controladorCast = remember {\n        ControladorChromecast(context)\n    }\n    DisposableEffect(controladorCast) {\n        onDispose { controladorCast.liberar() }\n    }\n',
    ),
    (
        ACTIVITY,
        'salvar posicao da tv',
        '    fun salvar() {\n        if (!destruido) {\n            runCatching { salvarPosicao(context, uri, motor, animeId, episodioId) }\n        }\n    }\n',
        '    fun salvar() {\n        if (destruido) return\n        if (castAtivo) {\n            // INKVERSE (auditoria 67): transmitindo, a\n            // posicao e a da TV, nao a do MPV pausado.\n            runCatching {\n                salvarPosicaoValores(\n                    context,\n                    uri,\n                    posicaoMs,\n                    duracaoMs,\n                    animeId,\n                    episodioId,\n                )\n            }\n        } else {\n            runCatching {\n                salvarPosicao(context, uri, motor, animeId, episodioId)\n            }\n        }\n    }\n',
    ),
    (
        ACTIVITY,
        'funcoes do chromecast',
        '    fun mostrarControles() {\n        controlesVisiveis = true\n        ultimaInteracao = System.currentTimeMillis()\n    }\n',
        '    fun mostrarControles() {\n        controlesVisiveis = true\n        ultimaInteracao = System.currentTimeMillis()\n    }\n\n    // INKVERSE (auditoria 67): comecar a transmitir o\n    // episodio atual pra TV conectada, na posicao em\n    // que ele esta no celular. Formato que a TV nao\n    // toca (torrent, servidor local, DASH, link\n    // protegido, arquivo baixado) avisa em portugues\n    // e desconecta, sem quebrar o player.\n    fun iniciarTransmissao(nome: String?) {\n        if (destruido || castAtivo) return\n        val motivo = motivoNaoTransmite(uri.toString(), headers)\n        if (motivo != null) {\n            aviso = motivo\n            mostrarControles()\n            controladorCast.encerrarSessao()\n            return\n        }\n        val estavaTocando = !pausado\n        runCatching { motor.setPropertyBoolean("pause", true) }\n        aviso = "Mandando pra TV..."\n        mostrarControles()\n        controladorCast.transmitir(\n            url = uri.toString(),\n            titulo = animeTitulo?.takeIf { it.isNotBlank() }\n                ?: titulo,\n            subtitulo = titulo?.takeIf {\n                it.isNotBlank() && it != animeTitulo\n            },\n            legendas = legendas,\n            posicaoMs = posicaoMs,\n        ) { ok, erro ->\n            if (destruido) return@transmitir\n            if (ok) {\n                castAtivo = true\n                castNome = nome ?: controladorCast.nomeAparelho()\n                pausado = false\n                PlayerActivity.tocandoAgora = true\n                aviso = "Transmitindo pra " +\n                    (castNome ?: "TV")\n            } else {\n                aviso = erro\n                if (estavaTocando) {\n                    runCatching {\n                        motor.setPropertyBoolean("pause", false)\n                    }\n                }\n            }\n            mostrarControles()\n        }\n    }\n\n    // Desconectou da TV: salva a posicao dela e o\n    // episodio volta pro celular no mesmo ponto.\n    fun encerrarTransmissaoLocal() {\n        if (!castAtivo) return\n        salvar()\n        castAtivo = false\n        castNome = null\n        if (!destruido) {\n            runCatching {\n                motor.setPropertyDouble(\n                    "time-pos",\n                    posicaoMs / 1000.0,\n                )\n                if (!pausado) {\n                    motor.setPropertyBoolean("pause", false)\n                }\n            }\n        }\n        aviso = "Transmissão encerrada; voltou pro celular"\n        mostrarControles()\n    }\n\n    // Buscar pra um tempo em segundos, na TV ou no\n    // celular, conforme onde o episodio esta tocando.\n    fun buscarParaSegundos(segundos: Double) {\n        if (castAtivo) {\n            controladorCast.buscar((segundos * 1000).toLong())\n        } else {\n            runCatching {\n                motor.setPropertyDouble("time-pos", segundos)\n            }\n        }\n    }\n\n    // Os retornos do Cast leem o estado atual da\n    // tela, entao sao renovados a cada recomposicao.\n    SideEffect {\n        controladorCast.onSessao = { conectado, nome ->\n            if (conectado) {\n                iniciarTransmissao(nome)\n            } else {\n                encerrarTransmissaoLocal()\n            }\n        }\n        controladorCast.onErro = { mensagem ->\n            if (!destruido) {\n                if (castAtivo) {\n                    encerrarTransmissaoLocal()\n                }\n                aviso = mensagem\n                mostrarControles()\n            }\n        }\n    }\n\n    // Trocar de episodio com a TV conectada: a sessao\n    // continua e o episodio novo ja vai pra TV.\n    LaunchedEffect(controladorCast) {\n        if (controladorCast.conectado()) {\n            iniciarTransmissao(controladorCast.nomeAparelho())\n        }\n    }\n',
    ),
    (
        ACTIVITY,
        'manter cast ao trocar de episodio',
        '        // Posicao/assistido do episodio atual ficam salvos antes\n        // de sair dele (o dispose do player antigo salva de novo).\n        salvar()\n',
        '        // Posicao/assistido do episodio atual ficam salvos antes\n        // de sair dele (o dispose do player antigo salva de novo).\n        // INKVERSE (auditoria 67): trocando de episodio a\n        // sessao da TV continua; so sair do player encerra.\n        manterCastHolder[0] = castAtivo\n        salvar()\n',
    ),
    (
        ACTIVITY,
        'loadfile pausado transmitindo',
        '                motor.command(\n                    "loadfile",\n                    caminho,\n                    "replace",\n                    "0",\n                    formatarOpcoes(opcoes),\n                )\n                motor.setPropertyBoolean("pause", false)\n',
        '                motor.command(\n                    "loadfile",\n                    caminho,\n                    "replace",\n                    "0",\n                    formatarOpcoes(opcoes),\n                )\n                // INKVERSE (auditoria 67): transmitindo\n                // pra TV, o MPV do celular fica pausado.\n                motor.setPropertyBoolean("pause", castAtivo)\n',
    ),
    (
        ACTIVITY,
        'encerrar cast ao sair do player',
        '    DisposableEffect(motor) {\n        onDispose {\n            salvar()\n',
        '    DisposableEffect(motor) {\n        onDispose {\n            salvar()\n            // INKVERSE (auditoria 67): sair do player\n            // encerra a transmissao; trocar de episodio\n            // mantem a sessao da TV.\n            if (castAtivo && !manterCastHolder[0]) {\n                controladorCast.encerrarSessao()\n            }\n',
    ),
    (
        ACTIVITY,
        'sair do app nao pausa a tv',
        '    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {\n        estavaTocandoAntesDeParar = !destruido && runCatching {\n            motor.getPropertyBoolean("pause") == false\n        }.getOrDefault(false)\n        salvar()\n        if (!destruido) {\n            runCatching { motor.setPropertyBoolean("pause", true) }\n        }\n    }\n',
        '    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {\n        estavaTocandoAntesDeParar = !destruido && !castAtivo &&\n            runCatching {\n                motor.getPropertyBoolean("pause") == false\n            }.getOrDefault(false)\n        salvar()\n        // INKVERSE (auditoria 67): transmitindo, sair\n        // do app nao pausa a TV; so o celular pausa.\n        if (!destruido && !castAtivo) {\n            runCatching { motor.setPropertyBoolean("pause", true) }\n        }\n    }\n',
    ),
    (
        ACTIVITY,
        'estado do player vindo da tv',
        '            val leitura = withContext(Dispatchers.IO) {\n                if (destruido) {\n                    null\n                } else {\n',
        '            // INKVERSE (auditoria 67): transmitindo, o\n            // estado (posicao, duracao, pausa, fim) vem\n            // da TV e o resto do ciclo fica igual,\n            // inclusive salvar historico e avancar.\n            val leitura = if (castAtivo) {\n                LeituraMotorPlayer(\n                    duracaoSeg = controladorCast.duracaoMs() / 1000.0,\n                    posicaoSeg = controladorCast.posicaoMs() / 1000.0,\n                    pausado = controladorCast.pausado(),\n                    pausadoCache = false,\n                    terminou = controladorCast.terminou(),\n                    capitulosLidos = null,\n                )\n            } else {\n                withContext(Dispatchers.IO) {\n                if (destruido) {\n                    null\n                } else {\n',
    ),
    (
        ACTIVITY,
        'fecha leitura da tv no ciclo',
        '                    }.getOrNull()\n                }\n            } ?: continue\n',
        '                    }.getOrNull()\n                }\n                }\n            } ?: continue\n',
    ),
    (
        ACTIVITY,
        'tv lenta nao vira erro',
        '                } else if (preparando == null &&\n                    ++ciclosSemDuracao > 60 && erroPlayer == null\n                ) {\n',
        '                } else if (!castAtivo && preparando == null &&\n                    ++ciclosSemDuracao > 60 && erroPlayer == null\n                ) {\n',
    ),
    (
        ACTIVITY,
        'pulo pendente so no celular',
        '                    if (puloPendenteSeg != 0) {\n',
        '                    if (!castAtivo && puloPendenteSeg != 0) {\n',
    ),
    (
        ACTIVITY,
        'filler so no celular',
        '                if (configPlayer.pularFiller &&\n                    capitulos.isNotEmpty() && duracaoMs > 0\n                ) {\n',
        '                if (!castAtivo && configPlayer.pularFiller &&\n                    capitulos.isNotEmpty() && duracaoMs > 0\n                ) {\n',
    ),
    (
        ACTIVITY,
        'temporizador pausa a tv',
        '                if (dormirFimEpisodio && terminouAgora) {\n                    dormirFimEpisodio = false\n                    avancoCancelado = true\n                    runCatching {\n                        motor.setPropertyBoolean("pause", true)\n                    }\n',
        '                if (dormirFimEpisodio && terminouAgora) {\n                    dormirFimEpisodio = false\n                    avancoCancelado = true\n                    if (castAtivo) {\n                        controladorCast.pausar()\n                    }\n                    runCatching {\n                        motor.setPropertyBoolean("pause", true)\n                    }\n',
    ),
    (
        ACTIVITY,
        'play e pausa na tv',
        '    fun alternarPausa() {\n        if (destruido) return\n',
        '    fun alternarPausa() {\n        if (destruido) return\n        if (castAtivo) {\n            controladorCast.alternarPausa(pausado)\n            pausado = !pausado\n            PlayerActivity.tocandoAgora = !pausado\n            mostrarControles()\n            return\n        }\n',
    ),
    (
        ACTIVITY,
        'pulo na tv',
        '    fun pular(segundos: Int) {\n        if (destruido) return\n',
        '    fun pular(segundos: Int) {\n        if (destruido) return\n        if (castAtivo) {\n            controladorCast.pular(segundos, posicaoMs, duracaoMs)\n            aviso = if (segundos > 0) "+${segundos}s" else "${segundos}s"\n            mostrarControles()\n            return\n        }\n',
    ),
    (
        ACTIVITY,
        'capitulo na tv',
        '            motor.setPropertyDouble("time-pos", capitulo.tempoSeg)\n',
        '            buscarParaSegundos(capitulo.tempoSeg)\n',
    ),
    (
        ACTIVITY,
        'aniskip na tv',
        '            runCatching {\n                motor.setPropertyDouble(\n                    "time-pos",\n                    destinoAniSkip.first,\n                )\n            }\n',
        '            buscarParaSegundos(destinoAniSkip.first)\n',
    ),
    (
        ACTIVITY,
        'tempos da fonte na tv',
        '            runCatching {\n                motor.setPropertyDouble(\n                    "time-pos",\n                    destinoFonte.first,\n                )\n            }\n',
        '            buscarParaSegundos(destinoFonte.first)\n',
    ),
    (
        ACTIVITY,
        'abertura por capitulo na tv',
        '            motor.setPropertyDouble("time-pos", destino.first)\n',
        '            buscarParaSegundos(destino.first)\n',
    ),
    (
        ACTIVITY,
        'aviso transmitindo no centro',
        '        if (carregando && erroPlayer == null) {\n',
        '        // INKVERSE (auditoria 67): transmitindo, a\n        // tela do celular mostra pra onde foi o\n        // episodio; os controles continuam mandando\n        // na TV.\n        if (castAtivo && !videoDesligado && !carregando) {\n            Column(\n                modifier = Modifier\n                    .fillMaxSize()\n                    .background(\n                        Brush.verticalGradient(\n                            listOf(\n                                Color(0xFF171B2B),\n                                Color(0xFF090B12),\n                            ),\n                        ),\n                    )\n                    .padding(32.dp),\n                verticalArrangement = Arrangement.Center,\n                horizontalAlignment = Alignment.CenterHorizontally,\n            ) {\n                Text(\n                    text = animeTitulo?.takeIf { it.isNotBlank() }\n                        ?: titulo.orEmpty(),\n                    color = Color.White,\n                    fontWeight = FontWeight.Bold,\n                    style = MaterialTheme.typography.headlineSmall,\n                    maxLines = 2,\n                    overflow = TextOverflow.Ellipsis,\n                )\n                Spacer(Modifier.height(8.dp))\n                Text(\n                    text = "Transmitindo pra " +\n                        (castNome ?: "TV"),\n                    color = Color(0xFF06B6D4),\n                    style = MaterialTheme.typography.bodyMedium,\n                )\n            }\n        }\n\n        if (carregando && erroPlayer == null) {\n',
    ),
    (
        ACTIVITY,
        'nome da tv no topo',
        '                        if (modoAnonimo) {\n                            Text(\n                                text = "Modo anônimo — não grava histórico",\n                                color = Color(0xFF06B6D4),\n                                style = MaterialTheme.typography.bodySmall,\n                                fontWeight = FontWeight.Bold,\n                                maxLines = 1,\n                            )\n                        }\n',
        '                        if (modoAnonimo) {\n                            Text(\n                                text = "Modo anônimo — não grava histórico",\n                                color = Color(0xFF06B6D4),\n                                style = MaterialTheme.typography.bodySmall,\n                                fontWeight = FontWeight.Bold,\n                                maxLines = 1,\n                            )\n                        }\n                        if (castAtivo) {\n                            Text(\n                                text = "Transmitindo pra " +\n                                    (castNome ?: "TV"),\n                                color = Color(0xFF06B6D4),\n                                style = MaterialTheme.typography.bodySmall,\n                                fontWeight = FontWeight.Bold,\n                                maxLines = 1,\n                            )\n                        }\n',
    ),
    (
        ACTIVITY,
        'botao transmitir no topo',
        '                    AcaoPlayer(\n                        texto = "Legendas",\n                        icone = MaterialSymbols.Rounded.Schedule,\n                    ) { abrirMenuFaixas() }\n',
        '                    BotaoTransmitirTv(controladorCast)\n                    AcaoPlayer(\n                        texto = "Legendas",\n                        icone = MaterialSymbols.Rounded.Schedule,\n                    ) { abrirMenuFaixas() }\n',
    ),
    (
        ACTIVITY,
        'barra de tempo na tv',
        '                                onSoltar = {\n                                    if (duracaoMs > 0 && !destruido) {\n                                        runCatching {\n                                            motor.setPropertyDouble(\n                                                "time-pos",\n                                                posicaoArrasto * duracaoMs / 1000.0,\n                                            )\n                                        }\n                                    }\n',
        '                                onSoltar = {\n                                    if (duracaoMs > 0 && !destruido) {\n                                        buscarParaSegundos(\n                                            posicaoArrasto * duracaoMs / 1000.0,\n                                        )\n                                    }\n',
    ),
    (
        ACTIVITY,
        'velocidade na tv',
        '                            if (!destruido) {\n                                runCatching {\n                                    motor.setPropertyDouble(\n                                        "speed",\n                                        velocidade.toDouble(),\n                                    )\n                                }\n                            }\n',
        '                            if (!destruido && castAtivo) {\n                                controladorCast.velocidade(\n                                    velocidade.toDouble(),\n                                )\n                            } else if (!destruido) {\n                                runCatching {\n                                    motor.setPropertyDouble(\n                                        "speed",\n                                        velocidade.toDouble(),\n                                    )\n                                }\n                            }\n',
    ),
    (
        ACTIVITY,
        'salvar posicao por valores',
        'private fun salvarPosicao(\n    context: Context,\n    uri: Uri,\n    motor: MPV,\n    animeId: Long = -1L,\n    episodioId: Long = -1L,\n) {\n',
        '// INKVERSE (auditoria 67): mesma gravacao de\n// historico/posicao do salvarPosicao, mas com os\n// valores ja lidos (os da TV ao transmitir).\nprivate fun salvarPosicaoValores(\n    context: Context,\n    uri: Uri,\n    posicaoMs: Long,\n    duracaoMs: Long,\n    animeId: Long = -1L,\n    episodioId: Long = -1L,\n) {\n    if (modoAnonimoAtivo(context)) return\n    if (duracaoMs <= 0) return\n    val terminou = posicaoMs >= duracaoMs - 5000\n    context.getSharedPreferences("inkverse_videos", 0).edit()\n        .putLong("ms:$uri", if (terminou) 0L else posicaoMs)\n        .apply()\n    if (terminou && episodioId >= 0) {\n        runCatching {\n            AnimeDownloads.apagarSeAssistido(context, episodioId)\n        }\n    }\n    if (animeId >= 0 && episodioId >= 0) {\n        val appContext = context.applicationContext\n        CoroutineScope(Dispatchers.IO).launch {\n            runCatching {\n                AnimeBanco.salvarProgresso(\n                    context = appContext,\n                    animeId = animeId,\n                    episodioId = episodioId,\n                    posicaoMs = posicaoMs,\n                    duracaoMs = duracaoMs,\n                )\n            }\n        }\n    }\n}\n\nprivate fun salvarPosicao(\n    context: Context,\n    uri: Uri,\n    motor: MPV,\n    animeId: Long = -1L,\n    episodioId: Long = -1L,\n) {\n',
    ),
]


def main() -> int:
    for arquivo in (ACTIVITY, TOML, GRADLE, MANIFEST, README):
        if not arquivo.exists():
            print(
                "erro: nao encontrado " + str(arquivo),
                file=sys.stderr,
            )
            return 1

    # Valida todas as edicoes antes de escrever
    # qualquer arquivo: pacote que falha no meio nao
    # deixa o repositorio pela metade.
    textos = {}
    pendentes = []
    for arquivo, marca, antes, depois in EDICOES:
        if arquivo not in textos:
            textos[arquivo] = arquivo.read_text(encoding="utf-8")
        texto = textos[arquivo]
        if depois in texto:
            print("ja aplicado: " + marca)
            continue
        if antes not in texto:
            print(
                "erro: ancora nao encontrada em " +
                arquivo.name + ": " + marca,
                file=sys.stderr,
            )
            return 1
        if texto.count(antes) != 1:
            print(
                "erro: ancora repetida em " +
                arquivo.name + ": " + marca,
                file=sys.stderr,
            )
            return 1
        textos[arquivo] = texto.replace(antes, depois, 1)
        pendentes.append(marca)

    if CHROMECAST.exists():
        atual = CHROMECAST.read_text(encoding="utf-8")
        if atual == ARQUIVO_CHROMECAST:
            print("ja aplicado: ChromecastPlayer.kt")
        else:
            CHROMECAST.write_text(
                ARQUIVO_CHROMECAST,
                encoding="utf-8",
            )
            print("aplicado: ChromecastPlayer.kt (reescrito)")
    else:
        CHROMECAST.write_text(
            ARQUIVO_CHROMECAST,
            encoding="utf-8",
        )
        print("aplicado: ChromecastPlayer.kt (novo)")

    for arquivo, texto in textos.items():
        arquivo.write_text(texto, encoding="utf-8")
    for marca in pendentes:
        print("aplicado: " + marca)
    return 0


if __name__ == "__main__":
    sys.exit(main())
