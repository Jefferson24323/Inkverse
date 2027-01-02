# Pacote 347 - Player: filtros de
# imagem, Anime4K adaptativo, volume
# ate 200%, proporcao personalizada e
# botoes configuraveis.
#
# "Proximo" dele de 2027-01-02 01:57,
# continuando a fila registrada do
# AniZen (339): a fatia do player.
#
# AniZen conferido no repositorio
# (github.com/salmanbappi/AniZen,
# LICENSE Apache 2.0, adaptar com
# credito): painel de filtros com
# brilho, saturacao, contraste, gama,
# matiz e nitidez (VideoFilters) e
# deband; Anime4K com modos e
# qualidades e o interruptor de
# escala adaptativa; volume com boost
# acima do maximo do aparelho
# (volumeBoostCap, volume-max do MPV);
# proporcoes personalizadas salvas
# aplicadas com video-aspect-override;
# botoes do player configuraveis por
# regiao.
#
# Aqui ja existia: brilho, contraste,
# saturacao e gama nas Configuracoes,
# deband liga/desliga, Anime4K
# rapido/equilibrado/qualidade
# desligado por padrao, boost de
# volume inicial, proporcao
# ajustar/preencher/esticar e botoes
# extras ligaveis em Mais opcoes.
# Faltava: matiz e nitidez, Anime4K
# adaptativo de verdade (no AniZen o
# interruptor promete ajustar pela
# altura/peso do video), gesto de
# volume passando do maximo do
# aparelho ate 200%, proporcao fixa
# personalizada (16:9, 4:3, 21:9) e
# ligar/desligar os botoes HQ e
# Transmitir do topo. Nada automatico
# nasce ligado: adaptativo desligado,
# volume do gesto no maximo de hoje
# (100%) e botoes como estao.
# Reordenar botoes por regiao, igual
# ao editor do AniZen, fica registrado
# na fila.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 346\n" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 346 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, ancora, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(ancora) != 1:
        print(f"Ancora nao unica em {caminho}: {ancora[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(ancora, novo), encoding="utf-8")


PREFS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerPreferencias.kt"
)
ENTRADA = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerEntrada.kt"
)
AJUDANTES = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerAjudantes.kt"
)
ANIME4K = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/Anime4k.kt"
)
ACTIVITY = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/"
    "player/PlayerActivity.kt"
)
CONFIG = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

# 1) Preferencias novas no ConfigPlayer:
#    matiz, nitidez, Anime4K adaptativo,
#    teto do gesto de volume e botoes
#    do topo ligaveis.
editar(
    PREFS,
    "    val gamaImagem: Int,\n",
    "    val gamaImagem: Int,\n"
    "    // INKVERSE pacote 347: matiz e nitidez,\n"
    "    // completando os filtros do AniZen.\n"
    "    // Zero = imagem original.\n"
    "    val matizImagem: Int = 0,\n"
    "    val nitidezImagem: Int = 0,\n",
)
editar(
    PREFS,
    "    val evitarRecorteTela: Boolean = false,\n)\n",
    "    val evitarRecorteTela: Boolean = false,\n"
    "    // INKVERSE pacote 347: Anime4K adaptativo\n"
    "    // (desligado por padrao), teto do gesto de\n"
    "    // volume (100 = maximo do aparelho, como\n"
    "    // hoje; 150/200 passam dele) e botoes HQ e\n"
    "    // Transmitir do topo ligaveis.\n"
    "    val anime4kAdaptativo: Boolean = false,\n"
    "    val volumeMaximoGesto: Int = 100,\n"
    "    val mostrarBotaoHq: Boolean = true,\n"
    "    val mostrarBotaoTransmitir: Boolean = true,\n"
    ")\n",
)
editar(
    PREFS,
    """            gamaImagem = guardado.getInt("gama_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
""",
    """            gamaImagem = guardado.getInt("gama_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            matizImagem = guardado.getInt("matiz_imagem", 0)
                .takeIf { it in FILTROS_IMAGEM } ?: 0,
            nitidezImagem = guardado.getInt("nitidez_imagem", 0)
                .takeIf { it in NITIDEZ_IMAGEM } ?: 0,
""",
)
editar(
    PREFS,
    """            evitarRecorteTela = guardado.getBoolean(
                "evitar_recorte_tela",
                false,
            ),
""",
    """            evitarRecorteTela = guardado.getBoolean(
                "evitar_recorte_tela",
                false,
            ),
            anime4kAdaptativo = guardado.getBoolean(
                "anime4k_adaptativo",
                false,
            ),
            volumeMaximoGesto = guardado.getInt(
                "volume_maximo_gesto",
                100,
            ).takeIf { it in VOLUMES_MAXIMO_GESTO } ?: 100,
            mostrarBotaoHq = guardado.getBoolean(
                "mostrar_botao_hq",
                true,
            ),
            mostrarBotaoTransmitir = guardado.getBoolean(
                "mostrar_botao_transmitir",
                true,
            ),
""",
)
editar(
    PREFS,
    """    fun prefGamaImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "gama_imagem", 0)
    }
""",
    """    fun prefGamaImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "gama_imagem", 0)
    }

    fun prefMatizImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "matiz_imagem", 0)
    }

    fun prefNitidezImagem(context: Context): Preference<Int> {
        return prefInteiro(context, "nitidez_imagem", 0)
    }

    fun prefAnime4kAdaptativo(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "anime4k_adaptativo",
            false,
        )
    }

    fun prefVolumeMaximoGesto(
        context: Context,
    ): Preference<Int> {
        return prefInteiro(context, "volume_maximo_gesto", 100)
    }

    fun prefMostrarBotaoHq(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(context, "mostrar_botao_hq", true)
    }

    fun prefMostrarBotaoTransmitir(
        context: Context,
    ): Preference<Boolean> {
        return prefInterruptor(
            context,
            "mostrar_botao_transmitir",
            true,
        )
    }
""",
)
editar(
    PREFS,
    '    private val PROPORCOES_TELA = setOf("ajustar", "preencher", "esticar")\n',
    "    private val PROPORCOES_TELA = setOf(\n"
    '        "ajustar",\n'
    '        "preencher",\n'
    '        "esticar",\n'
    '        "16_9",\n'
    '        "4_3",\n'
    '        "21_9",\n'
    "    )\n",
)
editar(
    PREFS,
    "    private val FILTROS_IMAGEM = setOf(-50, -25, 0, 25, 50)\n",
    "    private val FILTROS_IMAGEM = setOf(-50, -25, 0, 25, 50)\n"
    "    private val NITIDEZ_IMAGEM = setOf(-5, -2, 0, 2, 5)\n"
    "    private val VOLUMES_MAXIMO_GESTO = setOf(100, 150, 200)\n",
)

# 2) Anime4K adaptativo: o modo escolhido
#    e teto; video alto usa modo mais
#    leve pra nao pesar nem travar.
editar(
    ANIME4K,
    "    private val CADEIAS: Map<String, List<String>> = mapOf(\n",
    "    // INKVERSE pacote 347: adaptativo igual ao\n"
    "    // interruptor do AniZen, valendo de verdade:\n"
    "    // o modo escolhido e o teto e video alto\n"
    "    // desce pra modo mais leve. Altura zero\n"
    "    // (ainda carregando) mantem o escolhido.\n"
    "    fun modoAdaptativo(modo: String, alturaVideo: Int): String {\n"
    "        return when {\n"
    '            modo == "desligado" || alturaVideo <= 0 -> modo\n'
    '            alturaVideo >= 1080 -> "rapido"\n'
    '            alturaVideo >= 720 && modo == "qualidade" ->\n'
    '                "equilibrado"\n'
    "            else -> modo\n"
    "        }\n"
    "    }\n"
    "\n"
    "    private val CADEIAS: Map<String, List<String>> = mapOf(\n",
)

# 3) Entrada do player: matiz e nitidez,
#    proporcao personalizada, teto de
#    volume e Anime4K adaptativo.
editar(
    ENTRADA,
    """        if (config.gamaImagem != 0) {
            opcao("gamma", config.gamaImagem.toString())
        }
""",
    """        if (config.gamaImagem != 0) {
            opcao("gamma", config.gamaImagem.toString())
        }
        if (config.matizImagem != 0) {
            opcao("hue", config.matizImagem.toString())
        }
""",
)
editar(
    ENTRADA,
    """        if (config.matizImagem != 0) {
            opcao("hue", config.matizImagem.toString())
        }
""",
    """        if (config.matizImagem != 0) {
            opcao("hue", config.matizImagem.toString())
        }
        if (config.nitidezImagem != 0) {
            opcao("sharpen", config.nitidezImagem.toString())
        }
""",
)
editar(
    ENTRADA,
    """            "esticar" -> {
                opcao("keepaspect", "no")
                opcao("panscan", "0")
            }
            else -> {
                opcao("keepaspect", "yes")
                opcao("panscan", "0")
            }
""",
    """            "esticar" -> {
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
""",
)
editar(
    ENTRADA,
    """        if (config.boostAudio > 0) {
            opcao("volume-max", "250")
            opcao("volume", (100 + config.boostAudio).toString())
        }
""",
    """        // INKVERSE pacote 347: o teto de volume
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
""",
)
editar(
    ENTRADA,
    "            Anime4k.aplicar(motor, context, config.anime4k)\n",
    "            Anime4k.aplicar(\n"
    "                motor,\n"
    "                context,\n"
    "                if (config.anime4kAdaptativo) {\n"
    "                    Anime4k.modoAdaptativo(\n"
    "                        config.anime4k,\n"
    '                        motor.getPropertyInt("dheight") ?: 0,\n'
    "                    )\n"
    "                } else {\n"
    "                    config.anime4k\n"
    "                },\n"
    "            )\n",
)

# 4) Proporcao personalizada tambem na
#    troca dentro do player, com rotulo.
editar(
    AJUDANTES,
    """            "esticar" -> {
                motor.setPropertyString("keepaspect", "no")
                motor.setPropertyDouble("panscan", 0.0)
            }
            else -> {
                motor.setPropertyString("keepaspect", "yes")
                motor.setPropertyDouble("panscan", 0.0)
            }
""",
    """            "esticar" -> {
                motor.setPropertyString("keepaspect", "no")
                motor.setPropertyDouble("panscan", 0.0)
                motor.setPropertyDouble(
                    "video-aspect-override",
                    -1.0,
                )
            }
            // INKVERSE pacote 347: proporcao fixa
            // personalizada, igual as salvas do
            // AniZen.
            "16_9", "4_3", "21_9" -> {
                motor.setPropertyString("keepaspect", "yes")
                motor.setPropertyDouble("panscan", 0.0)
                motor.setPropertyDouble(
                    "video-aspect-override",
                    when (modo) {
                        "16_9" -> 16.0 / 9.0
                        "4_3" -> 4.0 / 3.0
                        else -> 21.0 / 9.0
                    },
                )
            }
            else -> {
                motor.setPropertyString("keepaspect", "yes")
                motor.setPropertyDouble("panscan", 0.0)
                motor.setPropertyDouble(
                    "video-aspect-override",
                    -1.0,
                )
            }
""",
)
editar(
    AJUDANTES,
    """        "preencher" -> "Preencher"
        "esticar" -> "Esticar"
        else -> "Ajustar"
""",
    """        "preencher" -> "Preencher"
        "esticar" -> "Esticar"
        "16_9" -> "16:9"
        "4_3" -> "4:3"
        "21_9" -> "21:9"
        else -> "Ajustar"
""",
)

# 5) Player: adaptativo quando a altura
#    chega, gesto de volume ate o teto
#    e botoes do topo ligaveis.
editar(
    ACTIVITY,
    """    var modoAnime4k by remember {
        mutableStateOf(configPlayer.anime4k)
    }
""",
    """    var modoAnime4k by remember {
        mutableStateOf(configPlayer.anime4k)
    }
    // INKVERSE pacote 347: guarda do adaptativo,
    // pra reaplicar uma vez quando a altura do
    // video chega.
    var anime4kAdaptado347 by remember(uri) {
        mutableStateOf(false)
    }
""",
)
editar(
    ACTIVITY,
    "                        PlayerActivity.dimensoesAgora = dimensoesVideo\n",
    "                        PlayerActivity.dimensoesAgora = dimensoesVideo\n"
    "                        if (configPlayer.anime4kAdaptativo &&\n"
    '                            modoAnime4k != "desligado" &&\n'
    "                            !anime4kAdaptado347 && !destruido\n"
    "                        ) {\n"
    "                            anime4kAdaptado347 = true\n"
    "                            Anime4k.aplicar(\n"
    "                                motor,\n"
    "                                context,\n"
    "                                Anime4k.modoAdaptativo(\n"
    "                                    modoAnime4k,\n"
    "                                    leitura.alturaVideo,\n"
    "                                ),\n"
    "                            )\n"
    "                        }\n",
)
editar(
    ACTIVITY,
    """                        val passo = if (arrasto < 0) 1 else -1
                        val novo = (atual + passo).coerceIn(0, maximo)
                        audio.setStreamVolume(
                            AudioManager.STREAM_MUSIC,
                            novo,
                            0,
                        )
                        aviso = "Volume " +
                            "${(novo * 100 / maximo.coerceAtLeast(1))}%"
""",
    """                        val passo = if (arrasto < 0) 1 else -1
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
""",
)
editar(
    ACTIVITY,
    "                    BotaoTransmitirTv(controladorCast)\n",
    "                    if (configPlayer.mostrarBotaoTransmitir) {\n"
    "                        BotaoTransmitirTv(controladorCast)\n"
    "                    }\n",
)
editar(
    ACTIVITY,
    "                    if (alternativas.isNotEmpty() || fonteId >= 0) {\n",
    "                    if (configPlayer.mostrarBotaoHq &&\n"
    "                        (alternativas.isNotEmpty() || fonteId >= 0)\n"
    "                    ) {\n",
)

# 6) Configuracoes -> Player: proporcoes
#    novas, adaptativo, matiz, nitidez,
#    teto do gesto e botoes do topo.
editar(
    CONFIG,
    '                            "esticar" to stringResource(MR.strings.ink_esticar_deforma_a_imagem),\n',
    '                            "esticar" to stringResource(MR.strings.ink_esticar_deforma_a_imagem),\n'
    '                            "16_9" to "16:9",\n'
    '                            "4_3" to "4:3",\n'
    '                            "21_9" to "21:9",\n',
)
editar(
    CONFIG,
    """                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefInterpolacaoMovimento(context),
""",
    """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefAnime4kAdaptativo(context),
                        title = stringResource(
                            MR.strings.ink_anime4k_adaptativo,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_anime4k_adaptativo_sub,
                        ),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefInterpolacaoMovimento(context),
""",
)
# Ancora: fim da lista de gama, antes do
# grupo de gestos.
editar(
    CONFIG,
    """                        title = stringResource(MR.strings.ink_gama_da_imagem),
                        subtitle = stringResource(MR.strings.ink_clareia_ou_escurece_as_sombras),
                    ),
""",
    """                        title = stringResource(MR.strings.ink_gama_da_imagem),
                        subtitle = stringResource(MR.strings.ink_clareia_ou_escurece_as_sombras),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefMatizImagem(context),
                        entries = mapOf(
                            -50 to "-50",
                            -25 to "-25",
                            0 to stringResource(MR.strings.ink_normal_padrao),
                            25 to "+25",
                            50 to "+50",
                        ),
                        title = stringResource(MR.strings.ink_matiz_da_imagem),
                        subtitle = stringResource(MR.strings.ink_matiz_sub),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefNitidezImagem(context),
                        entries = mapOf(
                            -5 to "-5",
                            -2 to "-2",
                            0 to stringResource(MR.strings.ink_normal_padrao),
                            2 to "+2",
                            5 to "+5",
                        ),
                        title = stringResource(MR.strings.ink_nitidez_da_imagem),
                        subtitle = stringResource(MR.strings.ink_nitidez_sub),
                    ),
""",
)
editar(
    CONFIG,
    """                        title = stringResource(MR.strings.ink_boost_de_volume),
                        subtitle = stringResource(MR.strings.ink_volume_inicial_acima_do_normal_pra_episodio),
                    ),
""",
    """                        title = stringResource(MR.strings.ink_boost_de_volume),
                        subtitle = stringResource(MR.strings.ink_volume_inicial_acima_do_normal_pra_episodio),
                    ),
                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias
                            .prefVolumeMaximoGesto(context),
                        entries = mapOf(
                            100 to "100%",
                            150 to "150%",
                            200 to "200%",
                        ),
                        title = stringResource(
                            MR.strings.ink_volume_maximo_gesto,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_volume_maximo_gesto_sub,
                        ),
                    ),
""",
)
editar(
    CONFIG,
    """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefBotaoVelocidade(context),
                        title = stringResource(MR.strings.ink_botao_de_velocidade_em_mais_opcoes),
                        subtitle = stringResource(MR.strings.ink_alterna_1x_1_5x_2x),
                    ),
""",
    """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefBotaoVelocidade(context),
                        title = stringResource(MR.strings.ink_botao_de_velocidade_em_mais_opcoes),
                        subtitle = stringResource(MR.strings.ink_alterna_1x_1_5x_2x),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefMostrarBotaoHq(context),
                        title = stringResource(
                            MR.strings.ink_botao_hq_no_player,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_botao_hq_sub,
                        ),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefMostrarBotaoTransmitir(context),
                        title = stringResource(
                            MR.strings.ink_botao_transmitir_no_player,
                        ),
                        subtitle = stringResource(
                            MR.strings.ink_botao_transmitir_sub,
                        ),
                    ),
""",
)

# 7) Textos novos nos tres idiomas.
TEXTOS = {
    "base": [
        ("ink_matiz_da_imagem", "Image hue"),
        ("ink_matiz_sub", "Shifts the video colors"),
        ("ink_nitidez_da_imagem", "Image sharpness"),
        ("ink_nitidez_sub", "Sharper or softer edges"),
        ("ink_anime4k_adaptativo", "Adaptive Anime4K"),
        (
            "ink_anime4k_adaptativo_sub",
            "Tall videos use a lighter mode so playback does not stutter",
        ),
        ("ink_volume_maximo_gesto", "Gesture volume limit"),
        (
            "ink_volume_maximo_gesto_sub",
            "Dragging past the device maximum keeps raising the volume up to this limit",
        ),
        ("ink_botao_hq_no_player", "HQ button in the player"),
        (
            "ink_botao_hq_sub",
            "Shows the server and quality button at the top",
        ),
        ("ink_botao_transmitir_no_player", "Cast button in the player"),
        (
            "ink_botao_transmitir_sub",
            "Shows the cast to TV button at the top",
        ),
    ],
    "pt-rBR": [
        ("ink_matiz_da_imagem", "Matiz da imagem"),
        ("ink_matiz_sub", "Desloca as cores do vídeo"),
        ("ink_nitidez_da_imagem", "Nitidez da imagem"),
        ("ink_nitidez_sub", "Bordas mais marcadas ou mais suaves"),
        ("ink_anime4k_adaptativo", "Anime4K adaptativo"),
        (
            "ink_anime4k_adaptativo_sub",
            "Vídeo alto usa um modo mais leve pra não travar",
        ),
        ("ink_volume_maximo_gesto", "Limite do volume no gesto"),
        (
            "ink_volume_maximo_gesto_sub",
            "Arrastar além do máximo do aparelho continua subindo o volume até este limite",
        ),
        ("ink_botao_hq_no_player", "Botão HQ no player"),
        (
            "ink_botao_hq_sub",
            "Mostra o botão de servidor e qualidade no topo",
        ),
        ("ink_botao_transmitir_no_player", "Botão Transmitir no player"),
        (
            "ink_botao_transmitir_sub",
            "Mostra o botão de transmitir pra TV no topo",
        ),
    ],
    "pt": [
        ("ink_matiz_da_imagem", "Matiz da imagem"),
        ("ink_matiz_sub", "Desloca as cores do vídeo"),
        ("ink_nitidez_da_imagem", "Nitidez da imagem"),
        ("ink_nitidez_sub", "Bordas mais marcadas ou mais suaves"),
        ("ink_anime4k_adaptativo", "Anime4K adaptativo"),
        (
            "ink_anime4k_adaptativo_sub",
            "Vídeo alto usa um modo mais leve para não travar",
        ),
        ("ink_volume_maximo_gesto", "Limite do volume no gesto"),
        (
            "ink_volume_maximo_gesto_sub",
            "Arrastar além do máximo do aparelho continua a subir o volume até este limite",
        ),
        ("ink_botao_hq_no_player", "Botão HQ no player"),
        (
            "ink_botao_hq_sub",
            "Mostra o botão de servidor e qualidade no topo",
        ),
        ("ink_botao_transmitir_no_player", "Botão Transmitir no player"),
        (
            "ink_botao_transmitir_sub",
            "Mostra o botão de transmitir para a TV no topo",
        ),
    ],
}
ANCORAS_TEXTO = {
    "base": '    <string name="ink_gama_da_imagem">Image gamma</string>\n',
    "pt-rBR": '    <string name="ink_gama_da_imagem">Gama da imagem</string>\n',
    "pt": '    <string name="ink_gama_da_imagem">Gama da imagem</string>\n',
}
for idioma, textos in TEXTOS.items():
    caminho = (
        "i18n/src/commonMain/moko-resources/"
        + idioma
        + "/strings.xml"
    )
    ancora = ANCORAS_TEXTO[idioma]
    for nome, valor in textos:
        linha = (
            '    <string name="' + nome + '">' + valor + "</string>\n"
        )
        editar(caminho, ancora, ancora + linha)
        ancora = linha

# 8) Documento da fatia.
doc = raiz / "docs/architecture/INKVERSE-PLAYER-ANIZEN-347.md"
if not doc.exists():
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(
        "# INKVERSE pacote 347 - Player igual ao AniZen\n"
        "\n"
        "Proximo dele de 2027-01-02, continuando a fila\n"
        "registrada do AniZen (339): filtros de imagem,\n"
        "Anime4K adaptativo, volume ate 200%, proporcao\n"
        "personalizada e botoes configuraveis. AniZen\n"
        "conferido no repositorio (Apache 2.0, credito):\n"
        "VideoFilters com matiz e nitidez, interruptor\n"
        "de escala adaptativa, boost de volume acima do\n"
        "maximo do aparelho, proporcoes salvas com\n"
        "video-aspect-override e botoes por regiao.\n"
        "\n"
        "Ja existia aqui e nao foi refeito: brilho,\n"
        "contraste, saturacao, gama, deband, Anime4K\n"
        "rapido/equilibrado/qualidade desligado por\n"
        "padrao, boost inicial, proporcao ajustar/\n"
        "preencher/esticar e botoes extras ligaveis.\n"
        "\n"
        "Entrou: matiz e nitidez nas Configuracoes e na\n"
        "abertura do player; Anime4K adaptativo\n"
        "desligado por padrao, com o modo escolhido\n"
        "como teto e video alto descendo pra modo mais\n"
        "leve quando a altura chega; gesto de volume\n"
        "passando do maximo do aparelho ate 150/200%\n"
        "se ele escolher (padrao 100%, como hoje);\n"
        "proporcao fixa 16:9, 4:3 e 21:9 nas\n"
        "Configuracoes e na troca dentro do player;\n"
        "botoes HQ e Transmitir do topo ligaveis.\n"
        "Textos novos nos tres idiomas. MPV continua o\n"
        "motor e nada automatico nasce ligado.\n"
        "\n"
        "Fila do AniZen que ainda falta: reordenar\n"
        "botoes por regiao igual ao editor dele;\n"
        "downloads com gerenciador externo, espaco\n"
        "antes, legenda junto e pre-carregar o\n"
        "proximo; container por aba e vidro fosco;\n"
        "estatisticas de habito, exportar diagnostico\n"
        "e distribuicao de notas. Fora: cor pela capa,\n"
        "IA, sync retirado e Discord sem conta no app.\n",
        encoding="utf-8",
    )

texto = changelog.read_text(encoding="utf-8")
if "## INKVERSE pacote 347" not in texto:
    changelog.write_text(
        texto.rstrip() + "\n\n## INKVERSE pacote 347\n"
        "- Player: filtros de imagem, Anime4K\n"
        "  adaptativo, volume ate 200%, proporcao\n"
        "  personalizada e botoes configuraveis,\n"
        "  proximo dele de 2027-01-02 continuando a\n"
        "  fila registrada do AniZen (339). AniZen\n"
        "  conferido (Apache 2.0, credito): matiz e\n"
        "  nitidez nos filtros, escala adaptativa,\n"
        "  boost acima do maximo do aparelho,\n"
        "  proporcoes salvas e botoes por regiao.\n"
        "  Aqui ja tinha brilho, contraste,\n"
        "  saturacao, gama, deband, Anime4K e\n"
        "  botoes extras. Entrou: matiz e nitidez;\n"
        "  adaptativo desligado por padrao com o\n"
        "  modo escolhido como teto; gesto de\n"
        "  volume ate 150/200% se ele escolher\n"
        "  (padrao 100%); proporcao 16:9, 4:3 e\n"
        "  21:9; botoes HQ e Transmitir ligaveis.\n"
        "  Textos novos nos tres idiomas. MPV fica\n"
        "  e nada automatico nasce ligado.\n",
        encoding="utf-8",
    )

novidades = raiz / "NOVIDADES.md"
texto = novidades.read_text(encoding="utf-8")
guarda = "O player ganhou matiz e nitidez"
if guarda not in texto:
    item = (
        "- " + guarda + " nas Configurações, Anime4K "
        "adaptativo pra vídeo alto não travar, gesto de "
        "volume que pode passar do máximo do aparelho "
        "até 200% se você escolher, proporção fixa "
        "16:9, 4:3 e 21:9 e os botões HQ e Transmitir "
        "do topo ligáveis e desligáveis.\n"
    )
    if "## Português\n" in texto:
        texto = texto.replace("## Português\n", "## Português\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## Português\n\n" + item
if "The player gained hue and sharpness" not in texto:
    item = (
        "- The player gained hue and sharpness in "
        "Settings, adaptive Anime4K so tall videos do "
        "not stutter, a volume gesture that can go past "
        "the device maximum up to 200% if you choose, "
        "fixed 16:9, 4:3 and 21:9 aspect ratios, and "
        "the HQ and Cast buttons at the top can be "
        "turned on and off.\n"
    )
    if "## English\n" in texto:
        texto = texto.replace("## English\n", "## English\n\n" + item, 1)
    else:
        texto = texto.rstrip() + "\n\n## English\n\n" + item
while "\n\n\n" in texto:
    texto = texto.replace("\n\n\n", "\n\n")
novidades.write_text(texto, encoding="utf-8")

print("Pacote 347 aplicado.")
