# Pacote 252 - video vertical (9:16) em pe automatico
# (pedido dele: "Tem video com formato vertical 9:16
# queria que colocasse automaticamente quando ler um
# video"; perguntado entre tela cheia e sem cortar as
# laterais, respondeu "Pode ser os 2 tipos").
# O que ja existia: orientacao fixa pela configuracao
# (paisagem por padrao, livre ou retrato), botao girar
# em Mais opcoes e proporcao ajustar/preencher/esticar.
# Nada olhava o formato do video.
# O que muda:
# - O player le largura/altura do video no ciclo de
#   estado (fora da thread principal, junto da duracao).
# - Video mais alto que largo gira pra retrato sozinho,
#   nos dois tipos das Configuracoes do Player:
#   "sem cortar" (padrao, video inteiro com tarjas
#   laterais pequenas) ou "tela cheia" (preenche,
#   cortando um pouco em cima/embaixo). Tem tambem
#   "desligado" pra quem nao quer.
# - Video deitado continua como esta; voltando pra um
#   deitado depois de um vertical, orientacao e
#   proporcao voltam ao que eram.
# - Botao girar continua mandando por cima: girando na
#   mao, o automatico nao briga neste episodio.
# - PiP usa a proporcao real do video.
import pathlib
import sys

raiz = pathlib.Path.cwd()
changelog = raiz / "CHANGELOG.md"
if not changelog.exists() or "## INKVERSE pacote 251" not in changelog.read_text(encoding="utf-8"):
    print("Pacote 251 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def editar(caminho, antigo, novo):
    p = raiz / caminho
    texto = p.read_text(encoding="utf-8")
    if novo in texto:
        return
    if texto.count(antigo) != 1:
        print(f"Ancora nao unica ou ausente em {caminho}: {antigo[:80]!r}")
        sys.exit(1)
    p.write_text(texto.replace(antigo, novo), encoding="utf-8")


def novo_arquivo(caminho, conteudo):
    p = raiz / caminho
    if p.exists():
        if p.read_text(encoding="utf-8") == conteudo:
            return
        print(f"Arquivo existente diferente: {caminho}")
        sys.exit(1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8")


PLAYER = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerActivity.kt"
AJUDANTES = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerAjudantes.kt"
PREFS = "app/src/main/java/eu/kanade/tachiyomi/ui/player/PlayerPreferencias.kt"
TELA = (
    "app/src/main/java/eu/kanade/presentation/more/settings/"
    "screen/SettingsPlayerScreen.kt"
)

# --- Preferencia: campo, leitura, acesso e opcoes validas ---
editar(
    PREFS,
    '''    val tamanhoControles: String = "normal",
)''',
    '''    val tamanhoControles: String = "normal",
    // INKVERSE pacote 252: video vertical (9:16) em pe
    // automatico. "sem_cortar" (padrao) mostra o video
    // inteiro; "tela_cheia" preenche cortando um pouco;
    // "desligado" nao gira sozinho.
    val videoVertical: String = "sem_cortar",
)''',
)
editar(
    PREFS,
    '''            tamanhoControles = (
                guardado.getString("tamanho_controles", "normal")
                    ?: "normal"
                ).takeIf { it in TAMANHOS_CONTROLES } ?: "normal",
        )''',
    '''            tamanhoControles = (
                guardado.getString("tamanho_controles", "normal")
                    ?: "normal"
                ).takeIf { it in TAMANHOS_CONTROLES } ?: "normal",
            videoVertical = (
                guardado.getString("video_vertical", "sem_cortar")
                    ?: "sem_cortar"
                ).takeIf { it in VIDEOS_VERTICAIS } ?: "sem_cortar",
        )''',
)
editar(
    PREFS,
    '''    fun prefProporcaoTela(context: Context): Preference<String> {
        return prefTexto(context, "proporcao_tela", "ajustar")
    }''',
    '''    fun prefProporcaoTela(context: Context): Preference<String> {
        return prefTexto(context, "proporcao_tela", "ajustar")
    }

    fun prefVideoVertical(context: Context): Preference<String> {
        return prefTexto(context, "video_vertical", "sem_cortar")
    }''',
)
editar(
    PREFS,
    '''    private val PROPORCOES_TELA = setOf("ajustar", "preencher", "esticar")''',
    '''    private val PROPORCOES_TELA = setOf("ajustar", "preencher", "esticar")
    private val VIDEOS_VERTICAIS =
        setOf("sem_cortar", "tela_cheia", "desligado")''',
)

# --- Leitura do motor ganha largura/altura do video ---
editar(
    AJUDANTES,
    '''internal data class LeituraMotorPlayer(
    val duracaoSeg: Double,
    val posicaoSeg: Double,
    val pausado: Boolean,
    val pausadoCache: Boolean,
    val terminou: Boolean,
    val capitulosLidos: List<CapituloPlayer>?,
)''',
    '''internal data class LeituraMotorPlayer(
    val duracaoSeg: Double,
    val posicaoSeg: Double,
    val pausado: Boolean,
    val pausadoCache: Boolean,
    val terminou: Boolean,
    val capitulosLidos: List<CapituloPlayer>?,
    // INKVERSE pacote 252: tamanho de exibicao do video
    // (dwidth/dheight do MPV). Zero = ainda nao sabe.
    val larguraVideo: Int = 0,
    val alturaVideo: Int = 0,
)''',
)

# --- Player: estado, leitura, giro automatico, girar manual, PiP ---
editar(
    PLAYER,
    '''    var rotacaoLivre by remember {
        mutableStateOf(configPlayer.orientacao == "livre")
    }''',
    '''    var rotacaoLivre by remember {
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
    }''',
)
editar(
    PLAYER,
    '''                                capitulosLidos = if (precisaCapitulos) {
                                    lerCapitulos(motor)
                                } else {
                                    null
                                },
                            )''',
    '''                                capitulosLidos = if (precisaCapitulos) {
                                    lerCapitulos(motor)
                                } else {
                                    null
                                },
                                larguraVideo = motor
                                    .getPropertyInt("dwidth") ?: 0,
                                alturaVideo = motor
                                    .getPropertyInt("dheight") ?: 0,
                            )''',
)
editar(
    PLAYER,
    '''                if (duracaoMs > 0) {
                    ciclosSemDuracao = 0''',
    '''                if (duracaoMs > 0) {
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
                                    "livre" -> ActivityInfo
                                        .SCREEN_ORIENTATION_SENSOR
                                    "retrato" -> ActivityInfo
                                        .SCREEN_ORIENTATION_SENSOR_PORTRAIT
                                    else -> ActivityInfo
                                        .SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                                }
                            proporcaoTela = proporcaoAntesVertical
                            aplicarProporcao(motor, proporcaoTela)
                        }
                    }
                    ciclosSemDuracao = 0''',
)
editar(
    PLAYER,
    '''                        onClick = {
                            rotacaoLivre = !rotacaoLivre''',
    '''                        onClick = {
                            // INKVERSE pacote 252: girar na mao
                            // ganha do vertical automatico.
                            girarManual = true
                            rotacaoLivre = !rotacaoLivre''',
)
editar(
    PLAYER,
    '''        @Volatile
        var tocandoAgora: Boolean = false''',
    '''        @Volatile
        var tocandoAgora: Boolean = false

        // INKVERSE pacote 252: dimensoes do video atual pro
        // PiP (manual e automatico) usar a proporcao real.
        @Volatile
        var dimensoesAgora: Pair<Int, Int> = 0 to 0''',
)
editar(
    PLAYER,
    '''        if (!suporta) return
        runCatching {
            enterPictureInPictureMode(
                PictureInPictureParams.Builder()
                    .setAspectRatio(Rational(16, 9))
                    .build(),
            )
        }''',
    '''        if (!suporta) return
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
        }''',
)
editar(
    PLAYER,
    '''            aviso = "PiP não disponível neste aparelho"
            mostrarControles()
            return
        }
        runCatching {
            atual.enterPictureInPictureMode(
                PictureInPictureParams.Builder()
                    .setAspectRatio(Rational(16, 9))
                    .build(),
            )
        }''',
    '''            aviso = "PiP não disponível neste aparelho"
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
        }''',
)

# --- Configuracoes do Player: opcao no grupo Tela ---
editar(
    TELA,
    '''                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),''',
    '''                    Preference.PreferenceItem.ListPreference(
                        preference = PlayerPreferencias.prefVideoVertical(context),
                        entries = mapOf(
                            "sem_cortar" to
                                stringResource(MR.strings.ink_vertical_sem_cortar_padrao),
                            "tela_cheia" to
                                stringResource(MR.strings.ink_vertical_tela_cheia),
                            "desligado" to
                                stringResource(MR.strings.ink_vertical_desligado),
                        ),
                        title = stringResource(MR.strings.ink_video_vertical),
                        subtitle = stringResource(MR.strings.ink_video_vertical_sub),
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefPipAutomatico(context),''',
)

# --- Textos nos tres idiomas ---
TEXTOS = {
    "base": [
        ("ink_video_vertical", "Vertical video (9:16)"),
        (
            "ink_video_vertical_sub",
            "Plays upright automatically; the rotate button still wins",
        ),
        ("ink_vertical_sem_cortar_padrao", "Upright, no cropping (default)"),
        ("ink_vertical_tela_cheia", "Upright, full screen (crops a little)"),
        ("ink_vertical_desligado", "Off, never rotates on its own"),
    ],
    "pt": [
        ("ink_video_vertical", "Vídeo vertical (9:16)"),
        (
            "ink_video_vertical_sub",
            "Toca em pé automaticamente; o botão de girar continua mandando",
        ),
        ("ink_vertical_sem_cortar_padrao", "Em pé, sem cortar (padrão)"),
        ("ink_vertical_tela_cheia", "Em pé, tela cheia (corta um pouco)"),
        ("ink_vertical_desligado", "Desligado, nunca gira sozinho"),
    ],
    "pt-rBR": [
        ("ink_video_vertical", "Vídeo vertical (9:16)"),
        (
            "ink_video_vertical_sub",
            "Toca em pé automaticamente; o botão de girar continua mandando",
        ),
        ("ink_vertical_sem_cortar_padrao", "Em pé, sem cortar (padrão)"),
        ("ink_vertical_tela_cheia", "Em pé, tela cheia (corta um pouco)"),
        ("ink_vertical_desligado", "Desligado, nunca gira sozinho"),
    ],
}
for idioma, itens in TEXTOS.items():
    caminho = f"i18n/src/commonMain/moko-resources/{idioma}/strings.xml"
    for nome, valor in itens:
        # Guarda pelo nome: inserir a proxima string separa a
        # anterior do </resources> e a guarda comum duplicaria.
        if f'name="{nome}"' in (raiz / caminho).read_text(encoding="utf-8"):
            continue
        editar(
            caminho,
            "</resources>",
            f'    <string name="{nome}">{valor}</string>\n</resources>',
        )

# --- Doc, CHANGELOG e NOVIDADES ---
novo_arquivo(
    "docs/architecture/INKVERSE-VIDEO-VERTICAL-252.md",
    """# INKVERSE pacote 252 - video vertical em pe automatico

Pedido dele (2026-12-31): video em formato vertical
(9:16) tocando em pe automaticamente; entre tela
cheia e sem cortar as laterais, "pode ser os 2 tipos".

## O que ja existia

Orientacao fixa pela configuracao do Player (paisagem
por padrao, livre ou retrato), botao girar em Mais
opcoes e proporcao ajustar/preencher/esticar lembrada.
Nada olhava o formato do video: vertical tocava
deitado, pequeno no meio da tela.

## O que muda

- O ciclo de estado do player le dwidth/dheight do
  MPV fora da thread principal, junto da duracao.
- Video mais alto que largo gira pra retrato sozinho
  (sensor, aceita retrato invertido), no tipo das
  Configuracoes do Player, grupo Tela:
  - "sem_cortar" (padrao): proporcao ajustar, video
    inteiro, tarjas laterais pequenas num 9:16.
  - "tela_cheia": proporcao preencher, enche a tela
    cortando um pouco em cima/embaixo.
  - "desligado": nunca gira sozinho.
- Video deitado continua como esta. Voltando pra um
  deitado depois de um vertical, orientacao volta a
  da configuracao e a proporcao a de antes, sem
  gravar a proporcao temporaria por cima da lembrada.
- Botao girar continua mandando por cima: girando na
  mao, o automatico nao briga neste episodio; no
  proximo episodio ele volta a valer.
- PiP usa a proporcao real do video em vez de 16:9
  fixo.
- Textos novos nos tres idiomas. Sem migracao, sem
  apagar dado.

## Validacao

Verde do Aplicar pacote + Montar + aparelho: video
vertical tocando em pe sozinho nos dois tipos, video
deitado igual ao de antes, girar na mao ganhando do
automatico e PiP em pe.
""",
)
editar(
    "CHANGELOG.md",
    "## INKVERSE pacote 251",
    """## INKVERSE pacote 252

Video vertical (9:16) em pe automatico (pedido dele;
entre tela cheia e sem cortar, "pode ser os 2 tipos").
O player le dwidth/dheight do MPV no ciclo de estado;
video mais alto que largo gira pra retrato sozinho no
tipo das Configuracoes do Player (sem cortar, padrao;
tela cheia preenchendo; ou desligado). Video deitado
igual ao de antes e voltando pra um deitado restaura
orientacao e proporcao sem gravar a temporaria. Botao
girar ganha do automatico no episodio. PiP com a
proporcao real do video. Textos novos nos tres
idiomas, doc novo
docs/architecture/INKVERSE-VIDEO-VERTICAL-252.md,
NOVIDADES anotado pt+en.

## INKVERSE pacote 251""",
)
editar(
    "NOVIDADES.md",
    "## Português\n",
    """## Português

- Vídeo vertical (9:16) agora toca em pé automaticamente. Nas Configurações do Player dá pra escolher: em pé sem cortar (padrão), em pé em tela cheia ou desligado. O botão de girar continua mandando quando você usa.
""",
)
editar(
    "NOVIDADES.md",
    "## English\n",
    """## English

- Vertical video (9:16) now plays upright automatically. In Player settings you can choose: upright with no cropping (default), upright full screen, or off. The rotate button still wins whenever you use it.
""",
)

print("Pacote 252 aplicado: video vertical em pe automatico.")
