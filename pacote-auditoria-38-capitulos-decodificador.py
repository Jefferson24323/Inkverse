#!/usr/bin/env python3
# INKVERSE pacote 38 - capitulos, decodificador e filtros:
# capitulos do MPV (chapter-list) com folha de lista na
# fileira e em Mais opcoes, botao Pular abertura que pula
# pro fim do capitulo de abertura/encerramento quando o
# titulo reconhece (OP, opening, intro, ED, ending,
# encerramento) e mantem o +85s configurado sem capitulo
# reconhecido; decodificador manual em Configuracoes ->
# Player (automatico auto-copy, hardware mediacodec-copy,
# hardware direto mediacodec, software no); filtros de
# imagem do MPV (brightness/contrast/saturation/gamma).
# Comportamento de referencia: AniZen/Aniyomi (Apache 2.0,
# credito ja no README e reforcado aqui). Sem capitulos,
# sem botao de capitulos (nada de botao morto). Keeps do
# MPV intactos. Idempotente e de estado parcialmente
# aplicado: edicao ja aplicada e reconhecida e pulada;
# ancora faltando sem a edicao aplicada aborta sem
# escrever nada. Construido sobre o pacote 37.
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
    "val decodificador: String,",
    """    val proporcaoTela: String,
)""",
    """    val proporcaoTela: String,
    // INKVERSE (auditoria 38): decodificador manual e
    // filtros de imagem. "automatico"/0 = comportamento
    // atual (hwdec auto-copy, sem mandar filtro nenhum).
    val decodificador: String,
    val brilhoImagem: Int,
    val contrasteImagem: Int,
    val saturacaoImagem: Int,
    val gamaImagem: Int,
)""",
)
edicao(
    PREFS,
    'guardado.getString("decodificador"',
    """            proporcaoTela = guardado.getString("proporcao_tela", "ajustar")
                ?.takeIf { it in PROPORCOES_TELA } ?: "ajustar",
        )""",
    """            proporcaoTela = guardado.getString("proporcao_tela", "ajustar")
                ?.takeIf { it in PROPORCOES_TELA } ?: "ajustar",
            decodificador = guardado.getString("decodificador", "automatico")
                ?.takeIf { it in DECODIFICADORES } ?: "automatico",
            brilhoImagem = guardado.getInt("brilho_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            contrasteImagem = guardado.getInt("contraste_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            saturacaoImagem = guardado.getInt("saturacao_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            gamaImagem = guardado.getInt("gama_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
        )""",
)
edicao(
    PREFS,
    "fun prefDecodificador",
    """    private val VELOCIDADES = setOf(0.5f, 0.75f, 1f, 1.25f, 1.5f, 2f)""",
    """    fun prefDecodificador(context: Context): Preference<String> {
        return prefTexto(context, "decodificador", "automatico")
    }

    fun prefBrilhoImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "brilho_imagem", 0)
    }

    fun prefContrasteImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "contraste_imagem", 0)
    }

    fun prefSaturacaoImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "saturacao_imagem", 0)
    }

    fun prefGamaImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "gama_imagem", 0)
    }

    private val VELOCIDADES = setOf(0.5f, 0.75f, 1f, 1.25f, 1.5f, 2f)""",
)
edicao(
    PREFS,
    "DECODIFICADORES =",
    """    private val PROPORCOES_TELA = setOf("ajustar", "preencher", "esticar")""",
    """    private val PROPORCOES_TELA = setOf("ajustar", "preencher", "esticar")
    private val DECODIFICADORES = setOf(
        "automatico",
        "hardware",
        "hardware_direto",
        "software",
    )
    private val FILTROS_IMAGEM = setOf(-50, -25, 0, 25, 50)""",
)

# --- SettingsPlayerScreen: grupo novo ---
edicao(
    SETTINGS,
    "decodificador e filtros de imagem",
    """// AniZen/Aniyomi. So preferencia com acao real no player atual;
// o que o player ainda nao tem (capitulos, qualidade HLS)
// fica de fora em vez de virar botao morto. Os padroes sao o
// comportamento de antes do pacote. Auditoria 37 soma
// cor/borda/fundo/fonte/posicao da legenda e proporcao da
// tela, no mesmo padrao.""",
    """// AniZen/Aniyomi. So preferencia com acao real no player atual;
// o que o player ainda nao tem (qualidade HLS) fica de fora
// em vez de virar botao morto. Os padroes sao o comportamento
// de antes do pacote. Auditoria 37 soma cor/borda/fundo/
// fonte/posicao da legenda e proporcao da tela; auditoria 38
// soma decodificador e filtros de imagem, no mesmo padrao.""",
)
edicao(
    SETTINGS,
    "prefDecodificador(context)",
    """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),
                        title = "PiP automático ao sair",
                        subtitle = "Sair do app com o episódio tocando abre a " +
                            "janelinha flutuante (PiP)",
                    ),
                ),
            ),""",
    """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),
                        title = "PiP automático ao sair",
                        subtitle = "Sair do app com o episódio tocando abre a " +
                            "janelinha flutuante (PiP)",
                    ),
                ),
            ),
            Preference.PreferenceGroup(
                title = "Imagem e decodificador",
                preferenceItems = listOf(
                    Preference.PreferenceItem.InfoPreference(
                        "Decodificador e filtros valem na próxima " +
                            "abertura do episódio. O decodificador por " +
                            "software pode gastar mais bateria e esquentar " +
                            "o aparelho; use só se a imagem travar ou " +
                            "ficar preta.",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefDecodificador(context),
                        entries = mapOf(
                            "automatico" to "Automático (padrão)",
                            "hardware" to "Hardware",
                            "hardware_direto" to
                                "Hardware direto (pode falhar em alguns vídeos)",
                            "software" to
                                "Software (pode gastar mais bateria)",
                        ),
                        title = "Decodificador de vídeo",
                        subtitle = "Como o vídeo é decodificado: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefBrilhoImagem(context),
                        entries = mapOf(
                            -50 to "-50 (bem mais escuro)",
                            -25 to "-25 (mais escuro)",
                            0 to "Normal (padrão)",
                            25 to "+25 (mais claro)",
                            50 to "+50 (bem mais claro)",
                        ),
                        title = "Brilho da imagem",
                        subtitle = "Brilho do vídeo: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefContrasteImagem(context),
                        entries = mapOf(
                            -50 to "-50 (bem menos contraste)",
                            -25 to "-25 (menos contraste)",
                            0 to "Normal (padrão)",
                            25 to "+25 (mais contraste)",
                            50 to "+50 (bem mais contraste)",
                        ),
                        title = "Contraste da imagem",
                        subtitle = "Contraste do vídeo: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefSaturacaoImagem(context),
                        entries = mapOf(
                            -50 to "-50 (cores bem apagadas)",
                            -25 to "-25 (cores apagadas)",
                            0 to "Normal (padrão)",
                            25 to "+25 (cores mais vivas)",
                            50 to "+50 (cores bem vivas)",
                        ),
                        title = "Saturação da imagem",
                        subtitle = "Força das cores do vídeo: %s",
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefGamaImagem(context),
                        entries = mapOf(
                            -50 to "-50 (sombras bem mais escuras)",
                            -25 to "-25 (sombras mais escuras)",
                            0 to "Normal (padrão)",
                            25 to "+25 (sombras mais claras)",
                            50 to "+50 (sombras bem mais claras)",
                        ),
                        title = "Gama da imagem",
                        subtitle = "Clareia ou escurece as sombras: %s",
                    ),
                ),
            ),""",
)

# --- PlayerActivity: import do icone de capitulos ---
edicao(
    PLAYER,
    "rounded.Bookmark",
    "import mihon.icons.materialsymbols.rounded.Block\n",
    "import mihon.icons.materialsymbols.rounded.Block\n"
    "import mihon.icons.materialsymbols.rounded.Bookmark\n",
)

# --- PlayerActivity: hwdec pela preferencia ---
edicao(
    PLAYER,
    '"mediacodec-copy"',
    """        setVo("gpu")
        motor.setOptionString("profile", "fast")
        motor.setOptionString("hwdec", "auto-copy")
        motor.setOptionString("idle", "yes")
        motor.setOptionString("ytdl", "no")
        motor.setOptionString("keep-open", "yes")
        motor.setOptionString("demuxer-max-bytes", "${64 * 1024 * 1024}")
        motor.setOptionString("demuxer-max-back-bytes", "${64 * 1024 * 1024}")
        val config = PlayerPreferencias.ler(context)""",
    """        setVo("gpu")
        val config = PlayerPreferencias.ler(context)
        motor.setOptionString("profile", "fast")
        // INKVERSE (auditoria 38): decodificador manual pelo
        // hwdec do MPV, igual ao AniZen/Aniyomi. Automatico e
        // o auto-copy de antes; hardware direto nao copia a
        // imagem e pode falhar em alguns videos; software
        // (no) decodifica na CPU e gasta mais bateria. Vale
        // na abertura, por isso fica em Configuracoes.
        motor.setOptionString(
            "hwdec",
            when (config.decodificador) {
                "hardware" -> "mediacodec-copy"
                "hardware_direto" -> "mediacodec"
                "software" -> "no"
                else -> "auto-copy"
            },
        )
        motor.setOptionString("idle", "yes")
        motor.setOptionString("ytdl", "no")
        motor.setOptionString("keep-open", "yes")
        motor.setOptionString("demuxer-max-bytes", "${64 * 1024 * 1024}")
        motor.setOptionString("demuxer-max-back-bytes", "${64 * 1024 * 1024}")""",
)

# --- PlayerActivity: filtros de imagem na abertura ---
edicao(
    PLAYER,
    '"brightness"',
    """        motor.setOptionString("sub-auto", "fuzzy")""",
    """        // INKVERSE (auditoria 38): filtros de imagem do MPV
        // (brightness/contrast/saturation/gamma, -100 a 100),
        // igual ao AniZen/Aniyomi. Zero nao manda nada e a
        // imagem fica a original do video.
        if (config.brilhoImagem != 0) {
            motor.setOptionString(
                "brightness",
                config.brilhoImagem.toString(),
            )
        }
        if (config.contrasteImagem != 0) {
            motor.setOptionString(
                "contrast",
                config.contrasteImagem.toString(),
            )
        }
        if (config.saturacaoImagem != 0) {
            motor.setOptionString(
                "saturation",
                config.saturacaoImagem.toString(),
            )
        }
        if (config.gamaImagem != 0) {
            motor.setOptionString("gamma", config.gamaImagem.toString())
        }
        motor.setOptionString("sub-auto", "fuzzy")""",
)

# --- PlayerActivity: estado dos capitulos ---
edicao(
    PLAYER,
    "var menuCapitulosAberto",
    """    var dormirRestanteSeg by remember { mutableLongStateOf(0L) }""",
    """    var dormirRestanteSeg by remember { mutableLongStateOf(0L) }
    // INKVERSE (auditoria 38): capitulos do episodio e a
    // folha deles. Lista vazia = sem botao de capitulos.
    var menuCapitulosAberto by remember { mutableStateOf(false) }
    var capitulos by remember {
        mutableStateOf<List<CapituloPlayer>>(emptyList())
    }""",
)

# --- PlayerActivity: leitura periodica dos capitulos ---
edicao(
    PLAYER,
    "var ciclosCapitulos",
    """        var ciclosSalvando = 0
        var ciclosSemDuracao = 0""",
    """        var ciclosSalvando = 0
        var ciclosSemDuracao = 0
        // Comeca no limite pra ler os capitulos ja no
        // primeiro ciclo com duracao (auditoria 38).
        var ciclosCapitulos = 10""",
)
edicao(
    PLAYER,
    "ciclosCapitulos >= 10",
    """                carregando = (motor.getPropertyBoolean("paused-for-cache") ?: false) ||""",
    """                // Capitulos (auditoria 38): le quando a lista
                // esta vazia, tentando de novo a cada 5s se o
                // video demorar a entregar os capitulos. Com
                // capitulos lidos nao rele aqui; abrir Mais
                // opcoes ou a folha rele na hora.
                if (capitulos.isEmpty() && duracaoMs > 0 &&
                    ++ciclosCapitulos >= 10
                ) {
                    ciclosCapitulos = 0
                    capitulos = lerCapitulos(motor)
                }
                carregando = (motor.getPropertyBoolean("paused-for-cache") ?: false) ||""",
)
edicao(
    PLAYER,
    "!menuCapitulosAberto",
    """                if (controlesVisiveis && !pausado && !menuFaixasAberto &&
                    !menuEpisodiosAberto && !menuMaisAberto && !emPip &&""",
    """                if (controlesVisiveis && !pausado && !menuFaixasAberto &&
                    !menuEpisodiosAberto && !menuMaisAberto &&
                    !menuCapitulosAberto && !emPip &&""",
)

# --- PlayerActivity: acoes de capitulo ---
edicao(
    PLAYER,
    "fun abrirMenuCapitulos",
    """    // propriedade e "aid" ou "sid"; id null desliga (sid=no).""",
    """    // INKVERSE (auditoria 38): capitulos do episodio. A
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
            motor.setPropertyDouble("time-pos", capitulo.tempoSeg)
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
            motor.setPropertyDouble("time-pos", destino.first)
        }
        aviso = if (destino.second == "encerramento") {
            "Pulou o encerramento"
        } else {
            "Pulou a abertura"
        }
        mostrarControles()
    }

    fun rotuloPuloAbertura(): String {
        val destino = destinoPuloCapitulo(
            capitulos,
            posicaoMs / 1000.0,
            duracaoMs / 1000.0,
        )
        return if (destino?.second == "encerramento") {
            "Pular encerramento"
        } else {
            "Pular abertura"
        }
    }

    // propriedade e "aid" ou "sid"; id null desliga (sid=no).""",
)

# --- PlayerActivity: botao Pular abertura por capitulo ---
edicao(
    PLAYER,
    "text = rotuloPuloAbertura(),",
    """                                .clickable {
                                    pular(configPlayer.pularAberturaSegundos)
                                }
                                .padding(horizontal = 14.dp, vertical = 7.dp),
                        ) {
                            Text(
                                text = "Pular abertura",""",
    """                                .clickable { pularAberturaOuCapitulo() }
                                .padding(horizontal = 14.dp, vertical = 7.dp),
                        ) {
                            Text(
                                text = rotuloPuloAbertura(),""",
)

# --- PlayerActivity: botao Capitulos na fileira ---
edicao(
    PLAYER,
    'texto = "Capítulos",',
    """                        AcaoPlayer(
                            texto = "Áudio e legendas",""",
    """                        if (capitulos.isNotEmpty()) {
                            AcaoPlayer(
                                texto = "Capítulos",
                                icone = MaterialSymbols.Rounded.Bookmark,
                            ) { abrirMenuCapitulos() }
                        }
                        AcaoPlayer(
                            texto = "Áudio e legendas",""",
)

# --- PlayerActivity: capitulos frescos ao abrir Mais opcoes ---
edicao(
    PLAYER,
    "Capitulos frescos ao abrir Mais opcoes",
    """                        AcaoPlayer(
                            texto = "Mais opções",
                            icone = MaterialSymbols.Rounded.MoreVert,
                        ) {
                            menuMaisAberto = true
                            mostrarControles()
                        }""",
    """                        AcaoPlayer(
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
                        }""",
)

# --- PlayerActivity: linha de capitulos em Mais opcoes ---
edicao(
    PLAYER,
    'rotulo = "Capítulos do episódio",',
    """                    LinhaFaixa(
                        rotulo = "Captura de tela (salva na galeria)",""",
    """                    if (capitulos.isNotEmpty()) {
                        LinhaFaixa(
                            rotulo = "Capítulos do episódio",
                            selecionada = false,
                            onClick = { abrirMenuCapitulos() },
                        )
                    }
                    LinhaFaixa(
                        rotulo = "Captura de tela (salva na galeria)",""",
)

# --- PlayerActivity: folha de capitulos ---
edicao(
    PLAYER,
    "if (menuCapitulosAberto) {",
    """        if (menuEpisodiosAberto) {""",
    """        // Folha de capitulos (auditoria 38): titulo, tempo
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

        if (menuEpisodiosAberto) {""",
)

# --- PlayerActivity: leitura e regras dos capitulos ---
edicao(
    PLAYER,
    "data class CapituloPlayer",
    """/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */""",
    """// INKVERSE (auditoria 38): capitulo do MPV, ja com o tipo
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

// Reconhece abertura/encerramento pelo titulo, por palavra
// inteira: OP, opening, intro e abertura; ED, ending e
// encerramento (com numero colado, tipo OP1/ED2). Palavra
// inteira evita falso positivo em titulo comum, tipo
// "Episode" ou "Introducao" nao contam.
private fun tipoCapitulo(titulo: String): String? {
    if (titulo.isBlank()) return null
    val palavras = titulo.lowercase()
        .split(Regex("[^a-z0-9]+"))
        .filter { it.isNotEmpty() }
    val abertura = palavras.any { palavra ->
        palavra in setOf("opening", "intro", "abertura") ||
            palavra.matches(Regex("op[0-9]*"))
    }
    if (abertura) return "abertura"
    val encerramento = palavras.any { palavra ->
        palavra in setOf("ending", "encerramento") ||
            palavra.matches(Regex("ed[0-9]*"))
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

/** Faixa de audio ou legenda do MPV, ja com rotulo pronto. */""",
)

# --- README: credito do comportamento de referencia ---
edicao(
    README,
    "capitulos com pulo de abertura",
    "player externo) seguem o comportamento do ",
    "player externo, capitulos com pulo de abertura/"
    "encerramento, decodificador manual e filtros de "
    "imagem) seguem o comportamento do ",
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
        print("Pacote 38 NAO aplicado, nada foi escrito:")
        for erro in erros:
            print(" - " + erro)
        return 1
    for arquivo, texto in textos.items():
        if texto is not None:
            (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    print(
        "Pacote 38 aplicado: %d edicoes novas, %d ja estavam."
        % (aplicadas, ja)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
