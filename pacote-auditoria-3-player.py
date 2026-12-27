#!/usr/bin/env python3
"""INKVERSE auditoria 3: melhorias do player MPV.

Sobre a main 10e23cd e DEPOIS do pacote servidor-local (que sobe
antes e mexe no player por causa do placeholder localhost:1): as
ancoras aqui sao trechos que aquele pacote nao toca, entao este
nao desfaz servidor local, posicao salva, historico, headers,
legendas externas nem gestos. So PlayerActivity.kt e o manifest
(PiP). Idempotente e de estado parcialmente aplicado: cada edicao
reconhece o proprio marcador e continua.

O que entra, no padrao AniZen/Aniyomi:
1. Menu "Faixas": audio e legenda lidos de track-list/count e
   track-list/N/{type,id,lang,title,external,selected} (a lib
   aniyomi-mpv-lib v0.2.3 expoe getPropertyInt/String/Boolean/
   Double; nao ha getPropertyNode evidenciado), troca aid/sid e
   tem "Desligar legenda" (sid=no).
2. Botao "+85s" (pular abertura) junto dos -10s/+10s.
3. Robustez: polling com runCatching e flag de destruido (nao le
   o MPV depois do nativeDestroy), erro de 30s limpa se a duracao
   aparecer, link colado validado (http/https/content/file) com
   mensagem em PT, ON_STOP pausa e ON_START retoma se estava
   tocando, foco de audio basico (perde = pausa, volta = retoma).
4. PiP: supportsPictureInPicture no manifest + botao "PiP" com
   checagem de feature do aparelho; controles somem na janela PiP
   e o ON_STOP nao dispara nela, entao continua tocando.

Sem icone novo: o modulo material-symbols do repo nao tem
subtitles/audiotrack/picture-in-picture, entao os botoes sao de
texto, igual aos -10s/+10s e ao de velocidade que ja existem.
"""

from pathlib import Path
import sys

PLAYER = Path(
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
)
MANIFEST = Path("app/src/main/AndroidManifest.xml")


def aplicar(texto, antigo, novo, marcador, rotulo):
    if marcador in texto:
        print(f"  ja aplicado: {rotulo}")
        return texto
    if antigo not in texto:
        print(f"ERRO: trecho nao encontrado: {rotulo}")
        sys.exit(1)
    print(f"  aplicando: {rotulo}")
    return texto.replace(antigo, novo, 1)


def corrigir_imports(texto):
    texto = aplicar(
        texto,
        "import android.app.Activity\n",
        "import android.app.Activity\n"
        "import android.app.PictureInPictureParams\n",
        "import android.app.PictureInPictureParams",
        "imports: PictureInPictureParams",
    )
    texto = aplicar(
        texto,
        "import android.content.pm.ActivityInfo\n",
        "import android.content.pm.ActivityInfo\n"
        "import android.content.pm.PackageManager\n",
        "import android.content.pm.PackageManager",
        "imports: PackageManager",
    )
    texto = aplicar(
        texto,
        "import android.media.AudioManager\n",
        "import android.media.AudioAttributes\n"
        "import android.media.AudioFocusRequest\n"
        "import android.media.AudioManager\n",
        "import android.media.AudioFocusRequest",
        "imports: foco de audio",
    )
    texto = aplicar(
        texto,
        "import android.os.Bundle\n",
        "import android.os.Bundle\n"
        "import android.os.Handler\n"
        "import android.os.Looper\n",
        "import android.os.Handler",
        "imports: Handler/Looper",
    )
    texto = aplicar(
        texto,
        "import android.view.WindowManager\n",
        "import android.util.Rational\n"
        "import android.view.WindowManager\n",
        "import android.util.Rational",
        "imports: Rational (aspecto PiP)",
    )
    texto = aplicar(
        texto,
        "import androidx.compose.foundation.background\n",
        "import androidx.compose.foundation.background\n"
        "import androidx.compose.foundation.clickable\n",
        "import androidx.compose.foundation.clickable",
        "imports: clickable",
    )
    texto = aplicar(
        texto,
        "import androidx.compose.foundation.shape.RoundedCornerShape\n",
        "import androidx.compose.foundation.rememberScrollState\n"
        "import androidx.compose.foundation.shape.RoundedCornerShape\n"
        "import androidx.compose.foundation.verticalScroll\n",
        "import androidx.compose.foundation.verticalScroll",
        "imports: rolagem do menu de faixas",
    )
    texto = aplicar(
        texto,
        "import androidx.compose.material3.Button\n",
        "import androidx.compose.material3.AlertDialog\n"
        "import androidx.compose.material3.Button\n",
        "import androidx.compose.material3.AlertDialog",
        "imports: AlertDialog",
    )
    texto = aplicar(
        texto,
        "import androidx.compose.material3.Slider\n",
        "import androidx.compose.material3.RadioButton\n"
        "import androidx.compose.material3.Slider\n",
        "import androidx.compose.material3.RadioButton",
        "imports: RadioButton",
    )
    return texto


def corrigir_escolher_video(texto):
    texto = aplicar(
        texto,
        '    var link by remember { mutableStateOf("") }\n',
        '    var link by remember { mutableStateOf("") }\n'
        "    var erroLink by remember { mutableStateOf<String?>(null) }\n",
        "var erroLink",
        "link: estado do erro",
    )
    texto = aplicar(
        texto,
        "            onValueChange = { link = it },\n",
        "            onValueChange = {\n"
        "                link = it\n"
        "                erroLink = null\n"
        "            },\n",
        "erroLink = null",
        "link: limpa o erro ao digitar",
    )
    texto = aplicar(
        texto,
        """        Spacer(Modifier.height(16.dp))
        Button(
            onClick = { if (link.isNotBlank()) onAssistir(link.trim().toUri()) },""",
        """        erroLink?.let { mensagem ->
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
            },""",
        "val uriLink = validarLinkVideo(link)",
        "link: valida antes de assistir",
    )
    return texto


def corrigir_estado_e_ciclo(texto):
    texto = aplicar(
        texto,
        "    var ultimaInteracao by remember { mutableLongStateOf(System.currentTimeMillis()) }\n",
        "    var ultimaInteracao by remember { mutableLongStateOf(System.currentTimeMillis()) }\n"
        "    var destruido by remember { mutableStateOf(false) }\n"
        "    var menuFaixasAberto by remember { mutableStateOf(false) }\n"
        "    var faixasAudio by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }\n"
        "    var faixasLegenda by remember { mutableStateOf<List<FaixaPlayer>>(emptyList()) }\n"
        "    var legendaDesligada by remember { mutableStateOf(false) }\n"
        "    var emPip by remember { mutableStateOf(false) }\n"
        "    var estavaTocandoAntesDeParar by remember { mutableStateOf(false) }\n"
        "    var retomarAoGanharFoco by remember { mutableStateOf(false) }\n",
        "var menuFaixasAberto",
        "player: estados novos",
    )
    texto = aplicar(
        texto,
        """    fun salvar() {
        salvarPosicao(context, uri, motor, animeId, episodioId)
    }""",
        """    fun salvar() {
        if (!destruido) {
            runCatching { salvarPosicao(context, uri, motor, animeId, episodioId) }
        }
    }""",
        "runCatching { salvarPosicao(context, uri, motor, animeId, episodioId) }",
        "player: salvar protegido",
    )
    texto = aplicar(
        texto,
        """    DisposableEffect(motor) {
        onDispose {
            salvar()
            runCatching { motor.command("stop") }""",
        """    DisposableEffect(motor) {
        onDispose {
            salvar()
            // Depois daqui ninguem le o MPV: polling, gestos e
            // foco de audio checam esta flag antes de tocar nele.
            destruido = true
            runCatching { motor.command("stop") }""",
        "destruido = true",
        "player: flag de destruido antes do nativeDestroy",
    )
    texto = aplicar(
        texto,
        """    LifecycleEventEffect(Lifecycle.Event.ON_STOP) {
        salvar()
        motor.setPropertyBoolean("pause", true)
    }""",
        """    // Foco de audio basico: outro app tocando pausa aqui e,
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
                                AudioManager.AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK -> {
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
        estavaTocandoAntesDeParar = !destruido && runCatching {
            motor.getPropertyBoolean("pause") == false
        }.getOrDefault(false)
        salvar()
        if (!destruido) {
            runCatching { motor.setPropertyBoolean("pause", true) }
        }
    }
    LifecycleEventEffect(Lifecycle.Event.ON_START) {
        if (estavaTocandoAntesDeParar && !destruido) {
            estavaTocandoAntesDeParar = false
            runCatching { motor.setPropertyBoolean("pause", false) }
        }
    }""",
        "val pedidoFoco",
        "player: foco de audio + pausa/retoma no ciclo de vida",
    )
    return texto


def corrigir_polling_e_acoes(texto):
    texto = aplicar(
        texto,
        """    // Estado do motor + salvamento periodico (historico/continuar).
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
    }""",
        """    // Estado do motor + salvamento periodico (historico/continuar).
    // Protegido: para na flag de destruido e nenhuma leitura do
    // MPV derruba a tela se o motor ja tiver sido encerrado.
    LaunchedEffect(motor) {
        var ciclosSalvando = 0
        var ciclosSemDuracao = 0
        while (!destruido) {
            delay(500)
            if (destruido) break
            runCatching {
                val duracao = (motor.getPropertyDouble("duration") ?: 0.0)
                val posicao = (motor.getPropertyDouble("time-pos") ?: 0.0)
                duracaoMs = (duracao * 1000).toLong()
                if (!arrastandoBarra) posicaoMs = (posicao * 1000).toLong()
                pausado = motor.getPropertyBoolean("pause") ?: true
                emPip = activity?.isInPictureInPictureMode == true
                if (duracaoMs > 0) {
                    ciclosSemDuracao = 0
                    // Demorou, mas abriu: o erro dos 30s sai da tela.
                    if (erroPlayer != null) erroPlayer = null
                } else if (++ciclosSemDuracao > 60 && erroPlayer == null) {
                    erroPlayer = "Não consegui tocar este vídeo. " +
                        "Volte e tente outro servidor ou qualidade."
                }
                carregando = (motor.getPropertyBoolean("paused-for-cache") ?: false) ||
                    (duracaoMs <= 0 && erroPlayer == null)
                if (++ciclosSalvando >= 10) {
                    ciclosSalvando = 0
                    if (!pausado) salvar()
                }
                if (controlesVisiveis && !pausado && !menuFaixasAberto && !emPip &&
                    System.currentTimeMillis() - ultimaInteracao > 3500
                ) {
                    controlesVisiveis = false
                }
            }
        }
    }""",
        "while (!destruido)",
        "polling: runCatching + destruido + erro limpa com duracao",
    )
    texto = aplicar(
        texto,
        """    fun alternarPausa() {
        val novo = !(motor.getPropertyBoolean("pause") ?: true)
        motor.setPropertyBoolean("pause", novo)
        pausado = novo
        mostrarControles()
    }

    fun pular(segundos: Int) {
        motor.command("seek", segundos.toString(), "relative")
        aviso = if (segundos > 0) "+${segundos}s" else "${segundos}s"
        mostrarControles()
    }""",
        """    fun alternarPausa() {
        if (destruido) return
        val novo = runCatching {
            val estado = !(motor.getPropertyBoolean("pause") ?: true)
            motor.setPropertyBoolean("pause", estado)
            estado
        }.getOrNull() ?: return
        pausado = novo
        mostrarControles()
    }

    fun pular(segundos: Int) {
        if (destruido) return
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
    }""",
        "fun abrirMenuFaixas()",
        "acoes: pausa/pular protegidos, faixas e PiP",
    )
    return texto


def corrigir_controles(texto):
    texto = aplicar(
        texto,
        """                    ) {
                        Text(text = "${velocidade}x", color = Color.White)
                    }
                }""",
        """                    ) {
                        Text(text = "${velocidade}x", color = Color.White)
                    }
                    TextButton(onClick = { abrirMenuFaixas() }) {
                        Text(text = "Faixas", color = Color.White)
                    }
                    TextButton(onClick = { entrarPip() }) {
                        Text(text = "PiP", color = Color.White)
                    }
                }""",
        'Text(text = "Faixas", color = Color.White)',
        "controles: botoes Faixas e PiP",
    )
    texto = aplicar(
        texto,
        """                    TextButton(onClick = { pular(10) }) {
                        Text(text = "+10s", color = Color.White)
                    }""",
        """                    TextButton(onClick = { pular(10) }) {
                        Text(text = "+10s", color = Color.White)
                    }
                    // Pular abertura, padrao dos apps de anime.
                    TextButton(onClick = { pular(85) }) {
                        Text(text = "+85s", color = Color.White)
                    }""",
        'Text(text = "+85s", color = Color.White)',
        "controles: botao +85s",
    )
    texto = aplicar(
        texto,
        "        if (controlesVisiveis && erroPlayer == null) {",
        "        if (controlesVisiveis && erroPlayer == null && !emPip) {",
        "controlesVisiveis && erroPlayer == null && !emPip",
        "controles: somem na janela PiP",
    )
    texto = aplicar(
        texto,
        """                        onValueChangeFinished = {
                            if (duracaoMs > 0) {
                                motor.setPropertyDouble(
                                    "time-pos",
                                    posicaoArrasto * duracaoMs / 1000.0,
                                )
                            }""",
        """                        onValueChangeFinished = {
                            if (duracaoMs > 0 && !destruido) {
                                runCatching {
                                    motor.setPropertyDouble(
                                        "time-pos",
                                        posicaoArrasto * duracaoMs / 1000.0,
                                    )
                                }
                            }""",
        "if (duracaoMs > 0 && !destruido)",
        "controles: busca na barra protegida",
    )
    texto = aplicar(
        texto,
        "        if (erroPlayer != null) {",
        """        if (menuFaixasAberto) {
            AlertDialog(
                onDismissRequest = {
                    menuFaixasAberto = false
                    mostrarControles()
                },
                title = { Text(text = "Faixas") },
                text = {
                    Column(
                        modifier = Modifier.verticalScroll(rememberScrollState()),
                    ) {
                        Text(text = "Áudio", fontWeight = FontWeight.Bold)
                        if (faixasAudio.isEmpty()) {
                            Text(text = "Nenhuma faixa de áudio encontrada.")
                        }
                        faixasAudio.forEach { faixa ->
                            LinhaFaixa(
                                rotulo = faixa.rotulo,
                                selecionada = faixa.selecionada,
                                onClick = { escolherFaixa("aid", faixa.id) },
                            )
                        }
                        Spacer(Modifier.height(16.dp))
                        Text(text = "Legenda", fontWeight = FontWeight.Bold)
                        LinhaFaixa(
                            rotulo = "Desligar legenda",
                            selecionada = legendaDesligada,
                            onClick = { escolherFaixa("sid", null) },
                        )
                        if (faixasLegenda.isEmpty()) {
                            Text(text = "Nenhuma legenda encontrada.")
                        }
                        faixasLegenda.forEach { faixa ->
                            LinhaFaixa(
                                rotulo = faixa.rotulo,
                                selecionada = faixa.selecionada,
                                onClick = { escolherFaixa("sid", faixa.id) },
                            )
                        }
                    }
                },
                confirmButton = {
                    TextButton(
                        onClick = {
                            menuFaixasAberto = false
                            mostrarControles()
                        },
                    ) {
                        Text(text = "Fechar")
                    }
                },
            )
        }

        if (erroPlayer != null) {""",
        "if (menuFaixasAberto) {",
        "controles: menu de faixas de audio e legenda",
    )
    return texto


def corrigir_auxiliares(texto):
    texto = aplicar(
        texto,
        "/** Link, arquivo ou content:// viram caminho que o MPV abre. */",
        """/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */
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
            .clickable { onClick() }
            .padding(vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        RadioButton(selected = selecionada, onClick = onClick)
        Text(text = rotulo, modifier = Modifier.padding(start = 8.dp))
    }
}

/** Link colado so vale http/https com host, content:// ou file://. */
private fun validarLinkVideo(link: String): Uri? {
    val texto = link.trim()
    if (texto.isEmpty() || texto.any { it.isWhitespace() }) return null
    val uri = runCatching { texto.toUri() }.getOrNull() ?: return null
    return when (uri.scheme?.lowercase()) {
        "http", "https" -> uri.takeIf { !it.host.isNullOrBlank() }
        "content", "file" -> uri
        else -> null
    }
}

/** Link, arquivo ou content:// viram caminho que o MPV abre. */""",
        "private fun lerFaixas(motor: MPV)",
        "auxiliares: FaixaPlayer, lerFaixas, LinhaFaixa, validarLinkVideo",
    )
    texto = aplicar(
        texto,
        """    val posicaoMs = ((motor.getPropertyDouble("time-pos") ?: 0.0) * 1000).toLong()
    val duracaoMs = ((motor.getPropertyDouble("duration") ?: 0.0) * 1000).toLong()""",
        """    val posicaoMs = (runCatching {
        motor.getPropertyDouble("time-pos")
    }.getOrNull() ?: 0.0).let { (it * 1000).toLong() }
    val duracaoMs = (runCatching {
        motor.getPropertyDouble("duration")
    }.getOrNull() ?: 0.0).let { (it * 1000).toLong() }""",
        'runCatching {\n        motor.getPropertyDouble("time-pos")',
        "auxiliares: salvarPosicao protegido",
    )
    return texto


def corrigir_player() -> None:
    texto = PLAYER.read_text(encoding="utf-8")
    texto = corrigir_imports(texto)
    texto = corrigir_escolher_video(texto)
    texto = corrigir_estado_e_ciclo(texto)
    texto = corrigir_polling_e_acoes(texto)
    texto = corrigir_controles(texto)
    texto = corrigir_auxiliares(texto)
    PLAYER.write_text(texto, encoding="utf-8")
    print("PlayerActivity.kt: faixas, +85s, robustez e PiP prontos.")


def corrigir_manifest() -> None:
    texto = MANIFEST.read_text(encoding="utf-8")
    texto = aplicar(
        texto,
        """            android:label="Player de vídeo"
            android:theme="@style/Theme.Tachiyomi" />""",
        """            android:label="Player de vídeo"
            android:resizeableActivity="true"
            android:supportsPictureInPicture="true"
            android:theme="@style/Theme.Tachiyomi" />""",
        "android:supportsPictureInPicture",
        "manifest: PiP no player",
    )
    MANIFEST.write_text(texto, encoding="utf-8")
    print("AndroidManifest.xml: PiP liberado no player.")


def main() -> int:
    for alvo in (PLAYER, MANIFEST):
        if not alvo.exists():
            print(f"ERRO: {alvo} nao encontrado (rode na raiz do repo).")
            return 1
    corrigir_player()
    corrigir_manifest()
    return 0


if __name__ == "__main__":
    sys.exit(main())
