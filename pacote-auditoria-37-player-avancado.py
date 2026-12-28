#!/usr/bin/env python3
# INKVERSE pacote 37 - player avancado seguro (itens 17-31 da
# lista, so o direto e seguro): aparencia da legenda (cor,
# borda, fundo, fonte, posicao) em Configuracoes -> Player,
# proporcao da tela (ajustar/preencher/esticar) com botao no
# player e preferencia lembrada, temporizador pra dormir
# (15/30/45/60 min ou fim do episodio, pausa e nao avanca),
# captura de tela pra galeria e abrir em player externo.
# Comportamento de referencia: AniZen/Aniyomi (Apache 2.0,
# credito ja no README e reforcado aqui). Motor MPV intocado
# alem das propriedades; keeps intactos. Fora desta rodada:
# decodificador manual, capitulos/AniSkip, miniatura ao
# arrastar, filtros, Anime4K, editor mpv.conf/botoes,
# Chromecast. Idempotente e de estado parcialmente aplicado:
# edicao ja aplicada e reconhecida e pulada; ancora faltando
# sem a edicao aplicada aborta sem escrever nada.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
PREFS = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt"
SETTINGS = (
    "app/src/main/java/eu/kanade/presentation/more/settings/"
    "screen/SettingsPlayerScreen.kt"
)
PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
README = "README.md"

EDICOES = []


def edicao(arquivo, marcador, antigo, novo):
    EDICOES.append((arquivo, marcador, antigo, novo))


# --- PlayerPreferencias: novos campos (padrao = atual) ---
edicao(
    PREFS,
    "val corLegenda: String,",
    """    val pipAutomatico: Boolean,
)""",
    """    val pipAutomatico: Boolean,
    // INKVERSE (auditoria 37): aparencia da legenda e
    // proporcao da tela. "padrao"/100 = comportamento atual,
    // sem mandar propriedade nenhuma pro MPV.
    val corLegenda: String,
    val bordaLegenda: String,
    val fundoLegenda: String,
    val fonteLegenda: String,
    val posicaoLegenda: Int,
    val proporcaoTela: String,
)""",
)
edicao(
    PREFS,
    'guardado.getString("cor_legenda"',
    """            pipAutomatico = guardado.getBoolean("pip_automatico", false),
        )""",
    """            pipAutomatico = guardado.getBoolean("pip_automatico", false),
            corLegenda = guardado.getString("cor_legenda", "padrao")
                ?.takeIf { it in CORES_LEGENDA } ?: "padrao",
            bordaLegenda = guardado.getString("borda_legenda", "padrao")
                ?.takeIf { it in BORDAS_LEGENDA } ?: "padrao",
            fundoLegenda = guardado.getString("fundo_legenda", "padrao")
                ?.takeIf { it in FUNDOS_LEGENDA } ?: "padrao",
            fonteLegenda = guardado.getString("fonte_legenda", "padrao")
                ?.takeIf { it in FONTES_LEGENDA } ?: "padrao",
            posicaoLegenda = guardado.getInt("posicao_legenda", 100)
                .takeIf { it in POSICOES_LEGENDA } ?: 100,
            proporcaoTela = guardado.getString("proporcao_tela", "ajustar")
                ?.takeIf { it in PROPORCOES_TELA } ?: "ajustar",
        )""",
)
edicao(
    PREFS,
    "fun prefCorLegenda",
    """    private val VELOCIDADES = setOf(0.5f, 0.75f, 1f, 1.25f, 1.5f, 2f)""",
    """    fun prefCorLegenda(context: Context): Preference<String> {
        return prefTexto(context, "cor_legenda", "padrao")
    }

    fun prefBordaLegenda(context: Context): Preference<String> {
        return prefTexto(context, "borda_legenda", "padrao")
    }

    fun prefFundoLegenda(context: Context): Preference<String> {
        return prefTexto(context, "fundo_legenda", "padrao")
    }

    fun prefFonteLegenda(context: Context): Preference<String> {
        return prefTexto(context, "fonte_legenda", "padrao")
    }

    fun prefPosicaoLegenda(context: Context): Preference<Int> {
        return prefInteiro(context, "posicao_legenda", 100)
    }

    fun prefProporcaoTela(context: Context): Preference<String> {
        return prefTexto(context, "proporcao_tela", "ajustar")
    }

    // Botao de proporcao no player grava direto, pra lembrar
    // na proxima abertura (auditoria 37).
    fun salvarProporcaoTela(context: Context, valor: String) {
        if (valor in PROPORCOES_TELA) {
            prefs(context).edit().putString("proporcao_tela", valor).apply()
        }
    }

    private val VELOCIDADES = setOf(0.5f, 0.75f, 1f, 1.25f, 1.5f, 2f)""",
)
edicao(
    PREFS,
    "CORES_LEGENDA =",
    """    private val ORIENTACOES = setOf("paisagem", "livre", "retrato")""",
    """    private val ORIENTACOES = setOf("paisagem", "livre", "retrato")
    private val CORES_LEGENDA =
        setOf("padrao", "branco", "amarelo", "ciano", "verde", "rosa")
    private val BORDAS_LEGENDA =
        setOf("padrao", "sem", "fina", "normal", "grossa")
    private val FUNDOS_LEGENDA = setOf("padrao", "sem", "fundo")
    private val FONTES_LEGENDA = setOf("padrao", "sans", "serif", "mono")
    private val POSICOES_LEGENDA = setOf(100, 95, 90, 85, 80)
    private val PROPORCOES_TELA = setOf("ajustar", "preencher", "esticar")""",
)

# --- SettingsPlayerScreen: opcoes novas ---
edicao(
    SETTINGS,
    "cor/borda/fundo/fonte/posicao da legenda",
    """// AniZen/Aniyomi. So preferencia com acao real no player atual;
// o que o player ainda nao tem (capitulos, qualidade HLS,
// fonte/cor da legenda) fica de fora em vez de virar botao
// morto. Os padroes sao o comportamento de antes do pacote.""",
    """// AniZen/Aniyomi. So preferencia com acao real no player atual;
// o que o player ainda nao tem (capitulos, qualidade HLS)
// fica de fora em vez de virar botao morto. Os padroes sao o
// comportamento de antes do pacote. Auditoria 37 soma
// cor/borda/fundo/fonte/posicao da legenda e proporcao da
// tela, no mesmo padrao.""",
)
edicao(
    SETTINGS,
    "prefCorLegenda(context)",
    """                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefIdiomaLegenda(context),""",
    """                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefCorLegenda(context),
                        entries = mapOf(
                            "padrao" to "Padrão do vídeo",
                            "branco" to "Branco",
                            "amarelo" to "Amarelo",
                            "ciano" to "Ciano",
                            "verde" to "Verde",
                            "rosa" to "Rosa",
                        ),
                        title = "Cor da legenda",
                        subtitle = "Cor do texto da legenda: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefBordaLegenda(context),
                        entries = mapOf(
                            "padrao" to "Padrão do vídeo",
                            "sem" to "Sem borda",
                            "fina" to "Borda fina",
                            "normal" to "Borda normal",
                            "grossa" to "Borda grossa",
                        ),
                        title = "Borda da legenda",
                        subtitle = "Contorno em volta das letras: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefFundoLegenda(context),
                        entries = mapOf(
                            "padrao" to "Padrão do vídeo",
                            "sem" to "Sem fundo",
                            "fundo" to "Fundo escuro atrás do texto",
                        ),
                        title = "Fundo da legenda",
                        subtitle = "Caixa escura atrás da legenda: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefFonteLegenda(context),
                        entries = mapOf(
                            "padrao" to "Padrão do vídeo",
                            "sans" to "Sem serifa (limpa)",
                            "serif" to "Com serifa (clássica)",
                            "mono" to "Monoespaçada",
                        ),
                        title = "Fonte da legenda",
                        subtitle = "Letra da legenda: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefPosicaoLegenda(context),
                        entries = mapOf(
                            100 to "Embaixo (padrão)",
                            95 to "Um pouco acima",
                            90 to "Acima",
                            85 to "Bem acima",
                            80 to "Perto do meio",
                        ),
                        title = "Posição da legenda",
                        subtitle = "Altura da legenda na tela: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefIdiomaLegenda(context),""",
)
edicao(
    SETTINGS,
    "prefProporcaoTela(context)",
    """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),""",
    """                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefProporcaoTela(context),
                        entries = mapOf(
                            "ajustar" to "Ajustar (padrão, sem cortar)",
                            "preencher" to "Preencher (corta as bordas)",
                            "esticar" to "Esticar (deforma a imagem)",
                        ),
                        title = "Proporção da tela",
                        subtitle = "Também muda no botão Tela do player: %s",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),""",
)

# --- PlayerActivity: imports ---
edicao(
    PLAYER,
    "import android.content.ContentValues",
    "import android.content.Context\n",
    "import android.content.ContentValues\nimport android.content.Context\n",
)
edicao(
    PLAYER,
    "import android.content.Intent",
    "import android.content.ContextWrapper\n",
    "import android.content.ContextWrapper\nimport android.content.Intent\n",
)
edicao(
    PLAYER,
    "import android.os.Build",
    "import android.os.Bundle\n",
    "import android.os.Build\nimport android.os.Bundle\n",
)
edicao(
    PLAYER,
    "import android.os.Environment",
    "import android.os.Bundle\n",
    "import android.os.Bundle\nimport android.os.Environment\n",
)
edicao(
    PLAYER,
    "import android.provider.MediaStore",
    "import android.os.ParcelFileDescriptor\n",
    "import android.os.ParcelFileDescriptor\nimport android.provider.MediaStore\n",
)
edicao(
    PLAYER,
    "import androidx.core.content.FileProvider",
    "import androidx.core.net.toUri\n",
    "import androidx.core.content.FileProvider\nimport androidx.core.net.toUri\n",
)
edicao(
    PLAYER,
    "rounded.Crop",
    "import mihon.icons.materialsymbols.rounded.Check\n",
    "import mihon.icons.materialsymbols.rounded.Check\n"
    "import mihon.icons.materialsymbols.rounded.Crop\n",
)
edicao(
    PLAYER,
    "rounded.MoreVert",
    "import mihon.icons.materialsymbols.rounded.MobileRotate\n",
    "import mihon.icons.materialsymbols.rounded.MobileRotate\n"
    "import mihon.icons.materialsymbols.rounded.MoreVert\n",
)

# --- PlayerActivity: opcoes MPV na abertura ---
edicao(
    PLAYER,
    '"sub-color"',
    """        motor.setOptionString("sub-auto", "fuzzy")""",
    """        // INKVERSE (auditoria 37): aparencia da legenda pelas
        // propriedades do MPV (sub-color, sub-border-size,
        // sub-back-color, sub-font, sub-pos), igual ao
        // AniZen/Aniyomi. "padrao"/100 nao manda nada e o
        // comportamento fica o de antes. Legenda estilizada
        // (ASS) pode manter o estilo proprio dela.
        when (config.corLegenda) {
            "branco" -> motor.setOptionString("sub-color", "#FFFFFFFF")
            "amarelo" -> motor.setOptionString("sub-color", "#FFFFFF00")
            "ciano" -> motor.setOptionString("sub-color", "#FF00E5FF")
            "verde" -> motor.setOptionString("sub-color", "#FF69F0AE")
            "rosa" -> motor.setOptionString("sub-color", "#FFFF80AB")
        }
        when (config.bordaLegenda) {
            "sem" -> motor.setOptionString("sub-border-size", "0")
            "fina" -> motor.setOptionString("sub-border-size", "1.5")
            "normal" -> motor.setOptionString("sub-border-size", "3")
            "grossa" -> motor.setOptionString("sub-border-size", "5")
            else -> Unit
        }
        if (config.bordaLegenda != "padrao") {
            motor.setOptionString("sub-border-color", "#FF000000")
        }
        when (config.fundoLegenda) {
            "sem" -> motor.setOptionString("sub-back-color", "#00000000")
            "fundo" -> motor.setOptionString("sub-back-color", "#99000000")
            else -> Unit
        }
        when (config.fonteLegenda) {
            "sans" -> motor.setOptionString("sub-font", "sans-serif")
            "serif" -> motor.setOptionString("sub-font", "serif")
            "mono" -> motor.setOptionString("sub-font", "monospace")
            else -> Unit
        }
        if (config.posicaoLegenda != 100) {
            motor.setOptionString(
                "sub-pos",
                config.posicaoLegenda.toString(),
            )
        }
        // Proporcao lembrada: panscan/keepaspect do MPV.
        when (config.proporcaoTela) {
            "preencher" -> {
                motor.setOptionString("keepaspect", "yes")
                motor.setOptionString("panscan", "1")
            }
            "esticar" -> {
                motor.setOptionString("keepaspect", "no")
                motor.setOptionString("panscan", "0")
            }
            else -> {
                motor.setOptionString("keepaspect", "yes")
                motor.setOptionString("panscan", "0")
            }
        }
        motor.setOptionString("sub-auto", "fuzzy")""",
)

# --- PlayerActivity: estados novos ---
edicao(
    PLAYER,
    "var menuMaisAberto",
    """    var menuEpisodiosAberto by remember { mutableStateOf(false) }""",
    """    var menuEpisodiosAberto by remember { mutableStateOf(false) }
    // INKVERSE (auditoria 37): folha Mais opcoes, proporcao
    // atual e temporizador pra dormir.
    var menuMaisAberto by remember { mutableStateOf(false) }
    var proporcaoTela by remember {
        mutableStateOf(configPlayer.proporcaoTela)
    }
    var dormirAteMs by remember { mutableStateOf<Long?>(null) }
    var dormirFimEpisodio by remember { mutableStateOf(false) }
    var dormirRestanteSeg by remember { mutableLongStateOf(0L) }""",
)

# --- PlayerActivity: fim do episodio respeita o temporizador ---
edicao(
    PLAYER,
    "dormirFimEpisodio && terminouAgora",
    """                if (terminouAgora && configPlayer.avancoAutomatico &&
                    !avancoCancelado &&""",
    """                // Temporizador no fim do episodio: pausa aqui
                // e nao avanca pro proximo (auditoria 37).
                if (dormirFimEpisodio && terminouAgora) {
                    dormirFimEpisodio = false
                    avancoCancelado = true
                    runCatching {
                        motor.setPropertyBoolean("pause", true)
                    }
                    aviso = "Temporizador pra dormir: pausado " +
                        "no fim do episódio"
                    salvar()
                }
                if (terminouAgora && configPlayer.avancoAutomatico &&
                    !avancoCancelado && !dormirFimEpisodio &&""",
)
edicao(
    PLAYER,
    "!menuMaisAberto && !emPip",
    """                if (controlesVisiveis && !pausado && !menuFaixasAberto &&
                    !menuEpisodiosAberto && !emPip &&""",
    """                if (controlesVisiveis && !pausado && !menuFaixasAberto &&
                    !menuEpisodiosAberto && !menuMaisAberto && !emPip &&""",
)
edicao(
    PLAYER,
    "texto.length > 30",
    """    LaunchedEffect(aviso) {
        if (aviso != null) {
            delay(900)
            aviso = null
        }
    }""",
    """    LaunchedEffect(aviso) {
        val texto = aviso
        if (texto != null) {
            // Aviso longo (captura, player externo) fica mais.
            delay(if (texto.length > 30) 2800 else 900)
            if (aviso == texto) aviso = null
        }
    }""",
)

# --- PlayerActivity: acoes novas (antes do Box principal) ---
edicao(
    PLAYER,
    "fun alternarProporcao()",
    """    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black),
    ) {""",
    """    // INKVERSE (auditoria 37): proporcao alterna no botao e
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

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black),
    ) {""",
)

# --- PlayerActivity: botoes Tela e Mais na fileira ---
edicao(
    PLAYER,
    "texto = \"Mais opções\"",
    """                        AcaoPlayer(
                            texto = if (videoDesligado) {""",
    """                        AcaoPlayer(
                            texto = "Tela: " +
                                rotuloProporcao(proporcaoTela),
                            icone = MaterialSymbols.Rounded.Crop,
                        ) { alternarProporcao() }
                        AcaoPlayer(
                            texto = "Mais opções",
                            icone = MaterialSymbols.Rounded.MoreVert,
                        ) {
                            menuMaisAberto = true
                            mostrarControles()
                        }
                        AcaoPlayer(
                            texto = if (videoDesligado) {""",
)

# --- PlayerActivity: indicador + folha Mais opcoes ---
edicao(
    PLAYER,
    "if (menuMaisAberto) {",
    """        if (menuEpisodiosAberto) {""",
    """        // Indicador discreto do temporizador (auditoria 37).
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
                    Spacer(Modifier.height(20.dp))
                }
            }
        }

        if (menuEpisodiosAberto) {""",
)

# --- PlayerActivity: helpers de proporcao e galeria ---
edicao(
    PLAYER,
    "fun aplicarProporcao(",
    """/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */""",
    """// INKVERSE (auditoria 37): proporcao pelas propriedades do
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

/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */""",
)

# --- README: credito do comportamento de referencia ---
edicao(
    README,
    "opcoes avancadas do player",
    "O player de video usa o motor",
    "As opcoes avancadas do player (aparencia da legenda, "
    "proporcao da tela, temporizador pra dormir, captura de "
    "tela e player externo) seguem o comportamento do "
    "AniZen/Aniyomi. O player de video usa o motor",
)


def main():
    textos = {}
    erros = []
    aplicadas = 0
    ja = 0
    for arquivo, marcador, antigo, novo in EDICOES:
        if arquivo not in textos:
            caminho = RAIZ / arquivo
            if not caminho.exists():
                erros.append("arquivo nao encontrado: " + arquivo)
                textos[arquivo] = None
                continue
            textos[arquivo] = caminho.read_text(encoding="utf-8")
        texto = textos[arquivo]
        if texto is None:
            continue
        if marcador in texto:
            ja += 1
            continue
        if antigo not in texto:
            erros.append(
                "ancora nao encontrada em " + arquivo + ": " + marcador
            )
            continue
        textos[arquivo] = texto.replace(antigo, novo, 1)
        aplicadas += 1
    if erros:
        print("Pacote 37 NAO aplicado, nada foi escrito:")
        for erro in erros:
            print(" - " + erro)
        return 1
    for arquivo, texto in textos.items():
        if texto is not None:
            (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    print(
        "Pacote 37 aplicado: %d edicoes novas, %d ja estavam."
        % (aplicadas, ja)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
