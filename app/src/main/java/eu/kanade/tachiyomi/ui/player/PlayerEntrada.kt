package eu.kanade.tachiyomi.ui.player

import android.content.Context
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import `is`.xyz.mpv.BaseMPVView
import `is`.xyz.mpv.MPV
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import tachiyomi.i18n.MR
import tachiyomi.presentation.core.i18n.stringResource
import java.io.File

// INKVERSE pacote 259: alternativa de
// servidor/qualidade do episodio em exibicao, pra
// folha HQ e pra queda automatica quando uma falha.
internal data class AlternativaVideoPlayer(
    val servidor: String,
    val titulo: String,
    val url: String,
    val resolucao: Int?,
    val bitrate: Int?,
    val preferido: Boolean,
    val headers: Map<String, String>,
    val legendas: List<Pair<String, String>>,
    val audios: List<Pair<String, String>>,
    val mpvArgs: List<Pair<String, String>>,
    val timestamps: List<Triple<Double, Double, String>>,
)

/** Episodio em exibicao no player (auditoria 6). */
internal data class EstadoEpisodioPlayer(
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
    val alternativas: List<AlternativaVideoPlayer> = emptyList(),
    val urlsTentadas: Set<String> = emptySet(),
)

@Composable
internal fun TelaPlayerInkverse(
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
    alternativasIniciais: List<AlternativaVideoPlayer> = emptyList(),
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
                    alternativas = alternativasIniciais,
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
                text = stringResource(MR.strings.ink_o_motor_de_video_nao_carregou_neste),
                color = Color.White,
                style = MaterialTheme.typography.bodyLarge,
            )
            Spacer(Modifier.height(16.dp))
            Button(onClick = onVoltar) {
                Text(stringResource(MR.strings.ink_voltar))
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
                    alternativas = estadoAtual.alternativas,
                    urlsTentadas = estadoAtual.urlsTentadas,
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
internal fun EscolherVideoInkverse(onAssistir: (Uri) -> Unit, onVoltar: () -> Unit) {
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
            text = stringResource(MR.strings.ink_player_de_video),
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold,
            color = Color.White,
        )
        Text(
            text = stringResource(MR.strings.ink_cole_o_link_direto_de_um_video),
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
            label = { Text(stringResource(MR.strings.ink_link_do_video)) },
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
            Text(text = stringResource(MR.strings.ink_assistir), color = Color.White)
        }
        Spacer(Modifier.height(8.dp))
        TextButton(
            onClick = { seletorArquivo.launch(arrayOf("video/*")) },
            modifier = Modifier.fillMaxWidth(),
        ) {
            Text(text = stringResource(MR.strings.ink_abrir_arquivo_do_celular))
        }
        TextButton(onClick = onVoltar, modifier = Modifier.fillMaxWidth()) {
            Text(text = stringResource(MR.strings.ink_voltar))
        }
    }
}

// INKVERSE (auditoria 44): marca de queda carregando.
// Gravada com commit antes do loadfile; se o processo
// morrer no carregamento (crash nativo do decoder),
// a proxima abertura le a marca e usa software.
internal fun limparMarcaQueda(context: Context) {
    runCatching {
        context.getSharedPreferences("inkverse_player", 0)
            .edit().putBoolean("caiu_carregando", false)
            .commit()
    }
}

/** Superficie do MPV com as opcoes que o AniZen usa. */
internal class InkverseMPVView(context: Context) : BaseMPVView(context, null) {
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
        // INKVERSE (sugestoes 9): atraso padrao do
        // audio; o ajuste lembrado por anime entra
        // por cima assim que o episodio abre.
        opcao(
            "audio-delay",
            (config.atrasoAudioMs / 1000.0).toString(),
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
            // INKVERSE pacote 347: proporcao fixa
            // personalizada, igual as salvas do
            // AniZen (video-aspect-override).
            "16_9" -> {
                opcao("keepaspect", "yes")
                opcao("panscan", "0")
                opcao("video-aspect-override", "1.7778")
            }
            "4_3" -> {
                opcao("keepaspect", "yes")
                opcao("panscan", "0")
                opcao("video-aspect-override", "1.3333")
            }
            "21_9" -> {
                opcao("keepaspect", "yes")
                opcao("panscan", "0")
                opcao("video-aspect-override", "2.3333")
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
        if (config.matizImagem != 0) {
            opcao("hue", config.matizImagem.toString())
        }
        if (config.nitidezImagem != 0) {
            opcao("sharpen", config.nitidezImagem.toString())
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
        // INKVERSE pacote 347: o teto de volume
        // cobre o boost inicial e o gesto ate
        // 200%, igual ao boost do AniZen.
        val tetoVolume = maxOf(
            100 + config.boostAudio,
            config.volumeMaximoGesto,
        )
        if (tetoVolume > 100) {
            opcao("volume-max", tetoVolume.toString())
        }
        if (config.boostAudio > 0) {
            opcao("volume", (100 + config.boostAudio).toString())
        }
        // INKVERSE (sugestoes 12): modo noite de
        // volume. O dynaudnorm do MPV iguala o som:
        // explosao nao acorda e a fala baixa
        // continua ouvivel. Filtro com rotulo
        // proprio (@inkverse-noite), pra ligar e
        // desligar na hora sem mexer em outro
        // filtro. Nao briga com o boost (volume
        // geral) nem com a correcao de tom
        // (velocidade): cada um cuida de uma coisa.
        if (config.modoNoiteVolume) {
            opcao(
                "af",
                "@inkverse-noite:dynaudnorm=" +
                    "f=200:g=15:p=0.95",
            )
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
        // INKVERSE pacote 354: mpv.conf do arquivo na
        // pasta mpv-config, depois do editor. Ja vem
        // validado igual ao editor; invalido nao entra
        // e nao apaga nada do editor.
        for (itemArquivo in MpvConfigUsuario.opcoesMpvConf(context)) {
            opcao(itemArquivo.chave, itemArquivo.valor)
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
            Anime4k.aplicar(
                motor,
                context,
                if (config.anime4kAdaptativo) {
                    Anime4k.modoAdaptativo(
                        config.anime4k,
                        motor.getPropertyInt("dheight") ?: 0,
                    )
                } else {
                    config.anime4k
                },
            )
        }
    }
}
