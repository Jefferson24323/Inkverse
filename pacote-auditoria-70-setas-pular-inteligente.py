#!/usr/bin/env python3
# INKVERSE - auditoria 70: ponta das setas de 10s e
# Pular abertura inteligente (print do Jefferson
# 2026-12-29 13:20: "ainda tem um seta atras do
# circulo que nao era pra ter e o botao de pular
# abertura pode ser mais inteligente, vai analisar
# o video automaticamente e vai saber que aquela
# cena e uma abertura e vai aparecer o botao").
# Setas: o desenho do pacote 59 punha a ponta solta
# no topo, longe das pontas do arco (o arco comecava
# em -125/-55 graus e terminava do lado, entao a
# ponta ficava atras do circulo). Agora a ponta e
# calculada do fim do arco, colada nele e apontando
# no sentido do giro, igual a Netflix.
# Pular inteligente: o botao so aparece na janela da
# abertura/encerramento. Com tempo conhecido
# (AniSkip, tempos da fonte ou capitulo OP/ED),
# aparece so dentro do trecho, com folga de 3s
# antes, e some depois - inclusive com os controles
# escondidos, igual a Netflix. Sem tempo conhecido,
# estima pela posicao: abertura nos primeiros 3 min
# e encerramento nos ultimos 3 min de episodio
# longo. O app nao analisa a imagem do video; sem
# tempo conhecido e estimativa, nao certeza.
# Interruptor em Configuracoes -> Player, ligado
# por padrao; desligado, o botao volta a aparecer
# sempre, como antes.
# Construido sobre o main com 11-67 + 68b aplicados
# e o 68 (layout Netflix) e o 69 (fonte nao
# instalada) aplicados na copia de teste: subir SO
# DEPOIS do 68 e do 69.
# Idempotente e de estado parcialmente aplicado:
# valida todas as ancoras antes de escrever.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
if not (RAIZ / "app").exists():
    RAIZ = pathlib.Path.cwd()

PLAYER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerActivity.kt"
)
PREFS = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerPreferencias.kt"
)
SETTINGS = (
    "app/src/main/java/eu/kanade/presentation/more/"
    "settings/screen/SettingsPlayerScreen.kt"
)

EDICOES = [
    (
        PLAYER,
        "imports de trigonometria das setas",
        """import java.io.File
""",
        """import java.io.File
import kotlin.math.cos
import kotlin.math.sin
""",
    ),
    (
        PLAYER,
        "janela do pular abertura inteligente",
        """    fun rotuloPuloAbertura(): String {
""",
        """    // INKVERSE (auditoria 70): janela do Pular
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
""",
    ),
    (
        PLAYER,
        "rotulo acompanha a janela inteligente",
        """        val destino = destinoPuloCapitulo(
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
""",
        """        val destino = destinoPuloCapitulo(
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
""",
    ),
    (
        PLAYER,
        "pilula do pulo so na janela",
        """                            Spacer(Modifier.width(8.dp))
                        }
                        Box(
                            modifier = Modifier
                                .border(1.dp, Color(0x80FFFFFF), RoundedCornerShape(4.dp))
                                .background(Color(0x66000000), RoundedCornerShape(4.dp))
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
""",
        """                            if (mostrarBotaoPulo()) {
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
""",
    ),
    (
        PLAYER,
        "pilula do pulo com controles escondidos",
        """        // INKVERSE streaming (auditoria 11): controles grandes
""",
        """        // INKVERSE (auditoria 70): na janela da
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
""",
    ),
    (
        PLAYER,
        "setas de 10s com ponta colada no arco",
        """        Canvas(modifier = Modifier.size(52.dp)) {
            val traco = 3.5.dp.toPx()
            val margem = traco
            val arco = Size(size.width - margem * 2, size.height - margem * 2)
            // Arco quase fechado; a abertura fica em cima, onde
            // entra a ponta da seta.
            drawArc(
                color = Color.White,
                startAngle = if (segundos < 0) -55f else -125f,
                sweepAngle = if (segundos < 0) -290f else 290f,
                useCenter = false,
                topLeft = Offset(margem, margem),
                size = arco,
                style = Stroke(width = traco, cap = StrokeCap.Round),
            )
            // Ponta da seta no fim do arco, apontando pra fora.
            val cx = size.width / 2f
            val topo = margem
            val ponta = 9.dp.toPx()
            if (segundos < 0) {
                drawLine(
                    color = Color.White,
                    start = Offset(cx - ponta, topo + ponta * 0.4f),
                    end = Offset(cx + ponta * 0.2f, topo - ponta * 0.2f),
                    strokeWidth = traco,
                    cap = StrokeCap.Round,
                )
                drawLine(
                    color = Color.White,
                    start = Offset(cx - ponta, topo + ponta * 0.4f),
                    end = Offset(cx - ponta * 0.7f, topo + ponta * 1.3f),
                    strokeWidth = traco,
                    cap = StrokeCap.Round,
                )
            } else {
                drawLine(
                    color = Color.White,
                    start = Offset(cx + ponta, topo + ponta * 0.4f),
                    end = Offset(cx - ponta * 0.2f, topo - ponta * 0.2f),
                    strokeWidth = traco,
                    cap = StrokeCap.Round,
                )
                drawLine(
                    color = Color.White,
                    start = Offset(cx + ponta, topo + ponta * 0.4f),
                    end = Offset(cx + ponta * 0.7f, topo + ponta * 1.3f),
                    strokeWidth = traco,
                    cap = StrokeCap.Round,
                )
            }
        }
""",
        """        Canvas(modifier = Modifier.size(52.dp)) {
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
""",
    ),
    (
        PREFS,
        "campo do pular inteligente",
        """    val anime4k: String = "desligado",
)
""",
        """    val anime4k: String = "desligado",
    // INKVERSE (auditoria 70): botao Pular abertura
    // so aparece na janela da abertura/encerramento,
    // ligado por padrao; desligado, aparece sempre.
    val pularInteligente: Boolean = true,
)
""",
    ),
    (
        PREFS,
        "leitura do pular inteligente",
        """            anime4k = (guardado.getString("anime4k", "desligado") ?: "desligado")
                .takeIf { it in Anime4k.MODOS } ?: "desligado",
        )
""",
        """            anime4k = (guardado.getString("anime4k", "desligado") ?: "desligado")
                .takeIf { it in Anime4k.MODOS } ?: "desligado",
            pularInteligente = guardado.getBoolean(
                "pular_inteligente",
                true,
            ),
        )
""",
    ),
    (
        PREFS,
        "preferencia do pular inteligente",
        """    fun prefMiniaturaArrasto(context: Context): Preference<Boolean> {
""",
        """    fun prefPularInteligente(context: Context): Preference<Boolean> {
        return prefInterruptor(context, "pular_inteligente", true)
    }

    fun prefMiniaturaArrasto(context: Context): Preference<Boolean> {
""",
    ),
    (
        SETTINGS,
        "interruptor do pular inteligente",
        """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefMiniaturaArrasto(context),
""",
        """                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias
                            .prefPularInteligente(context),
                        title = "Pular abertura inteligente",
                        subtitle = "O botão só aparece durante a " +
                            "abertura e o encerramento, pelos " +
                            "tempos do AniSkip, da fonte ou dos " +
                            "capítulos. Sem tempo conhecido, " +
                            "estima pelo começo e pelo fim do " +
                            "episódio. Desligado, o botão " +
                            "aparece sempre",
                    ),
                    Preference.PreferenceItem.SwitchPreference(
                        preference = PlayerPreferencias.prefMiniaturaArrasto(context),
""",
    ),
]


def main() -> int:
    textos = {}
    for arquivo, _rotulo, _antes, _depois in EDICOES:
        if arquivo not in textos:
            caminho = RAIZ / arquivo
            if not caminho.exists():
                print("erro: " + arquivo + " nao encontrado",
                      file=sys.stderr)
                return 1
            textos[arquivo] = caminho.read_text(encoding="utf-8")
    for arquivo, rotulo, antes, depois in EDICOES:
        texto = textos[arquivo]
        if depois and depois in texto:
            print("ja aplicado: " + rotulo)
        elif not depois and antes not in texto:
            print("ja aplicado: " + rotulo)
        elif texto.count(antes) == 1:
            textos[arquivo] = texto.replace(antes, depois, 1)
            print("aplicado: " + rotulo)
        else:
            print("erro: ancora nao unica: " + rotulo,
                  file=sys.stderr)
            return 1
    for arquivo, texto in textos.items():
        (RAIZ / arquivo).write_text(texto, encoding="utf-8")
    print("Setas limpas e Pular abertura inteligente (pacote 70).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
