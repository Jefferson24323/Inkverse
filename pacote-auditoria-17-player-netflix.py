#!/usr/bin/env python3
# INKVERSE - auditoria 17: visual do player igual a Netflix.
# O pacote 11 deixou o player com pilulas grandes e circulos
# enormes nos botoes de 10s; no aparelho ficou feio. Este pacote
# refaz so a camada visual, no padrao Netflix de celular:
# - centro: tres botoes brancos sem circulo/fundo; voltar e
#   avancar 10s como seta circular desenhada com o "10" dentro;
# - topo: voltar simples, titulo + episodio, icones simples a
#   direita (legenda, PiP, girar), sem pilula;
# - barra de progresso fina com bolinha, tempo atual a esquerda
#   e restante a direita na mesma linha da barra;
# - fileira de baixo: so icone + texto pequeno embaixo, sem
#   pilula/fundo (Velocidade, Bloquear, Episodios, Audio e
#   legendas, Proximo ep., Video desligado);
# - "Pular abertura" discreto no canto inferior direito;
# - degrade escuro suave em cima e embaixo.
# Roxo/ciano so nos acentos (bolinha da barra, selecao); resto
# branco sobre o video. Motor MPV, gestos e comportamento nao
# mudam. Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ALVO = (
    RAIZ
    / "app/src/main/java/eu/kanade/tachiyomi/ui/player"
    / "PlayerActivity.kt"
)

MARCA = "auditoria 17"

# ----------------------------------------------------------------
# Imports novos (icones conferidos na colecao real do projeto)
# ----------------------------------------------------------------
IMPORTS_NOVOS = [
    "import androidx.compose.foundation.Canvas\n",
    "import androidx.compose.ui.geometry.Offset\n",
    "import androidx.compose.ui.geometry.Size\n",
    "import androidx.compose.ui.graphics.StrokeCap\n",
    "import androidx.compose.ui.graphics.drawscope.Stroke\n",
    "import androidx.compose.ui.graphics.vector.ImageVector\n",
    "import mihon.icons.materialsymbols.rounded.Block\n",
    "import mihon.icons.materialsymbols.rounded.Schedule\n",
    "import mihon.icons.materialsymbols.rounded.SkipNext\n",
    "import mihon.icons.materialsymbols.rounded.TabClose\n",
    "import mihon.icons.materialsymbols.roundedfilled.VisibilityOff\n",
]

# Imports que so o visual antigo usava (circulo com setinha).
IMPORTS_VELHOS = [
    "import mihon.icons.materialsymbols.rounded.KeyboardArrowLeft\n",
    "import mihon.icons.materialsymbols.rounded.KeyboardArrowRight\n",
]

ANCORA_IMPORT = "import androidx.compose.foundation.background\n"


def passo_imports(texto):
    for imp in IMPORTS_VELHOS:
        if imp in texto:
            texto = texto.replace(imp, "", 1)
            print("removido import sem uso:", imp.strip())
    for imp in IMPORTS_NOVOS:
        if imp in texto:
            print("ja aplicado import:", imp.strip())
        elif ANCORA_IMPORT in texto:
            texto = texto.replace(ANCORA_IMPORT, ANCORA_IMPORT + imp, 1)
            print("adicionado import:", imp.strip())
        else:
            print("AVISO: ancora de import nao encontrada:", imp.strip())
    return texto


# ----------------------------------------------------------------
# Topo: voltar e girar sem circulo, Legendas/PiP como icone+texto
# ----------------------------------------------------------------
TOPO_VELHO = """                    Box(
                        modifier = Modifier
                            .size(44.dp)
                            .background(Color(0x66000000), CircleShape)
                            .clickable { onVoltar() },
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                            contentDescription = "Voltar",
                            tint = Color.White,
                            modifier = Modifier.size(24.dp),
                        )
                    }
"""

TOPO_NOVO = """                    Box(
                        modifier = Modifier
                            .size(48.dp)
                            .clickable { onVoltar() },
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = MaterialSymbols.AutoMirroredRounded.ArrowBack,
                            contentDescription = "Voltar",
                            tint = Color.White,
                            modifier = Modifier.size(28.dp),
                        )
                    }
"""

DIREITA_VELHA = """                    PilulaPlayer(texto = "Legendas") { abrirMenuFaixas() }
                    Spacer(Modifier.size(8.dp))
                    PilulaPlayer(texto = "PiP") { entrarPip() }
                    Spacer(Modifier.size(8.dp))
                    Box(
                        modifier = Modifier
                            .size(44.dp)
                            .background(Color(0x66000000), CircleShape)
                            .clickable {
"""

DIREITA_NOVA = """                    AcaoPlayer(
                        texto = "Legendas",
                        icone = MaterialSymbols.Rounded.Schedule,
                    ) { abrirMenuFaixas() }
                    AcaoPlayer(
                        texto = "PiP",
                        icone = MaterialSymbols.Rounded.TabClose,
                    ) { entrarPip() }
                    Box(
                        modifier = Modifier
                            .size(48.dp)
                            .clickable {
"""

GIRAR_VELHO = """                            tint = if (rotacaoLivre) Color(0xFF06B6D4) else Color.White,
                            modifier = Modifier.size(24.dp),
"""

GIRAR_NOVO = """                            tint = if (rotacaoLivre) Color(0xFF06B6D4) else Color.White,
                            modifier = Modifier.size(26.dp),
"""

# Degrade do topo mais suave e respiro maior nas bordas.
TOPO_FUNDO_VELHO = """                        .background(
                            Brush.verticalGradient(
                                listOf(Color(0xCC000000), Color.Transparent),
                            ),
                        )
                        .statusBarsPadding()
                        .padding(horizontal = 12.dp, vertical = 8.dp),
"""

TOPO_FUNDO_NOVO = """                        .background(
                            Brush.verticalGradient(
                                listOf(Color(0x99000000), Color.Transparent),
                            ),
                        )
                        .statusBarsPadding()
                        .padding(horizontal = 16.dp, vertical = 10.dp),
"""

# ----------------------------------------------------------------
# Centro: espacamento generoso, play/pause equilibrado
# ----------------------------------------------------------------
CENTRO_VELHO = """                    BotaoPularDez(segundos = -10) { pular(-10) }
                    Spacer(Modifier.size(36.dp))
                    Box(
                        modifier = Modifier
                            .size(96.dp)
                            .clickable { alternarPausa() },
                        contentAlignment = Alignment.Center,
                    ) {
                        Icon(
                            imageVector = if (pausado) {
                                MaterialSymbols.RoundedFilled.PlayArrow
                            } else {
                                MaterialSymbols.RoundedFilled.Pause
                            },
                            contentDescription = if (pausado) "Tocar" else "Pausar",
                            tint = Color.White,
                            modifier = Modifier.size(84.dp),
                        )
                    }
                    Spacer(Modifier.size(36.dp))
                    BotaoPularDez(segundos = 10) { pular(10) }
"""

CENTRO_NOVO = """                    BotaoPularDez(segundos = -10) { pular(-10) }
                    Spacer(Modifier.size(56.dp))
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
                            contentDescription = if (pausado) "Tocar" else "Pausar",
                            tint = Color.White,
                            modifier = Modifier.size(72.dp),
                        )
                    }
                    Spacer(Modifier.size(56.dp))
                    BotaoPularDez(segundos = 10) { pular(10) }
"""

# ----------------------------------------------------------------
# Parte de baixo: degrade suave, Pular abertura discreto, barra
# com tempos na mesma linha, fileira icone + texto pequeno
# ----------------------------------------------------------------
BAIXO_FUNDO_VELHO = """                        .background(
                            Brush.verticalGradient(
                                listOf(Color.Transparent, Color(0xD9000000)),
                            ),
                        )
                        .padding(horizontal = 20.dp, vertical = 10.dp),
"""

BAIXO_FUNDO_NOVO = """                        .background(
                            Brush.verticalGradient(
                                listOf(Color.Transparent, Color(0xB3000000)),
                            ),
                        )
                        .padding(horizontal = 20.dp, vertical = 6.dp),
"""

PULAR_VELHO = """                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.End,
                    ) {
                        PilulaPlayer(texto = "Pular abertura") { pular(85) }
                    }
"""

PULAR_NOVO = """                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.End,
                    ) {
                        Box(
                            modifier = Modifier
                                .border(1.dp, Color(0x80FFFFFF), RoundedCornerShape(4.dp))
                                .background(Color(0x66000000), RoundedCornerShape(4.dp))
                                .clickable { pular(85) }
                                .padding(horizontal = 14.dp, vertical = 7.dp),
                        ) {
                            Text(
                                text = "Pular abertura",
                                color = Color.White,
                                style = MaterialTheme.typography.bodyMedium,
                                fontWeight = FontWeight.Bold,
                            )
                        }
                    }
"""

# Barra + tempos: tempos na mesma linha da barra (Netflix).
BARRA_VELHA_INICIO = """                    BarraProgressoStreaming(
"""
BARRA_VELHA_FIM = """                    Spacer(Modifier.height(8.dp))
"""

TEMPOS_VELHOS = """                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                    ) {
                        Text(
                            text = formatarTempo(posicaoExibida),
                            color = Color.White,
                            style = MaterialTheme.typography.bodySmall,
                            fontWeight = FontWeight.Bold,
                        )
                        Text(
                            text = "-" + formatarTempo(
                                (duracaoMs - posicaoExibida).coerceAtLeast(0L),
                            ),
                            color = Color(0xFFB9BED6),
                            style = MaterialTheme.typography.bodySmall,
                        )
                    }
"""


def passo_barra(texto):
    # Ja aplicado: tempos na mesma linha da barra.
    if "verticalAlignment = Alignment.CenterVertically,\n                    ) {\n                        Text(\n                            text = formatarTempo(posicaoExibida)," in texto:
        print("ja aplicado: barra com tempos na mesma linha")
        return texto
    ini = texto.find(BARRA_VELHA_INICIO)
    if ini < 0:
        print("AVISO: BarraProgressoStreaming nao encontrada")
        return texto
    fim = texto.find(BARRA_VELHA_FIM, ini)
    if fim < 0:
        print("AVISO: fim do bloco da barra nao encontrado")
        return texto
    bloco = texto[ini:fim]
    if TEMPOS_VELHOS not in bloco:
        print("AVISO: tempos antigos nao encontrados no bloco")
        return texto
    chamada = bloco.replace(TEMPOS_VELHOS, "", 1).rstrip("\n")
    # Reindenta a chamada da barra dois niveis pra dentro do Box
    # da Row (a chamada comeca em 20 espacos e vai pra 28).
    linhas = []
    for linha in chamada.split("\n"):
        linhas.append(("        " + linha) if linha.strip() else linha)
    chamada_indentada = "\n".join(linhas)
    novo_bloco = (
        "                    Row(\n"
        "                        modifier = Modifier.fillMaxWidth(),\n"
        "                        verticalAlignment = Alignment.CenterVertically,\n"
        "                    ) {\n"
        "                        Text(\n"
        "                            text = formatarTempo(posicaoExibida),\n"
        "                            color = Color.White,\n"
        "                            style = MaterialTheme.typography.bodySmall,\n"
        "                            fontWeight = FontWeight.Bold,\n"
        "                        )\n"
        "                        Box(modifier = Modifier.weight(1f)) {\n"
        + chamada_indentada
        + "\n"
        "                        }\n"
        "                        Text(\n"
        "                            text = \"-\" + formatarTempo(\n"
        "                                (duracaoMs - posicaoExibida).coerceAtLeast(0L),\n"
        "                            ),\n"
        "                            color = Color(0xFFB9BED6),\n"
        "                            style = MaterialTheme.typography.bodySmall,\n"
        "                        )\n"
        "                    }\n"
    )
    texto = texto[:ini] + novo_bloco + texto[fim:]
    print("aplicado: barra com tempos na mesma linha")
    return texto


# Fileira de baixo: pilulas viram icone + texto pequeno.
FILEIRA_VELHA = """                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.Center,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        PilulaPlayer(
                            texto = "Velocidade " +
                                (if (velocidade == 1f) "1x" else "${velocidade}x"),
                        ) {
"""

FILEIRA_NOVA = """                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.SpaceEvenly,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        AcaoPlayer(
                            texto = "Velocidade " +
                                (if (velocidade == 1f) "1x" else "${velocidade}x"),
                            icone = MaterialSymbols.Rounded.Schedule,
                        ) {
"""

ACOES_VELHAS = [
    (
        """                        Spacer(Modifier.size(10.dp))
                        PilulaPlayer(texto = "Bloquear") {
""",
        """                        AcaoPlayer(
                            texto = "Bloquear",
                            icone = MaterialSymbols.Rounded.Block,
                        ) {
""",
    ),
    (
        """                        if (episodiosLista.isNotEmpty()) {
                            Spacer(Modifier.size(10.dp))
                            PilulaPlayer(
                                texto = "Episódios",
                                icone = MaterialSymbols.AutoMirroredRounded.FormatListBulleted,
                            ) {
""",
        """                        if (episodiosLista.isNotEmpty()) {
                            AcaoPlayer(
                                texto = "Episódios",
                                icone = MaterialSymbols.AutoMirroredRounded.FormatListBulleted,
                            ) {
""",
    ),
    (
        """                        Spacer(Modifier.size(10.dp))
                        PilulaPlayer(texto = "Áudio e legendas") { abrirMenuFaixas() }
""",
        """                        AcaoPlayer(
                            texto = "Áudio e legendas",
                            icone = MaterialSymbols.Rounded.Schedule,
                        ) { abrirMenuFaixas() }
""",
    ),
    (
        """                        if (proximoEpisodio != null) {
                            Spacer(Modifier.size(10.dp))
                            PilulaPlayer(texto = "Próximo ep.") {
""",
        """                        if (proximoEpisodio != null) {
                            AcaoPlayer(
                                texto = "Próximo ep.",
                                icone = MaterialSymbols.Rounded.SkipNext,
                            ) {
""",
    ),
    (
        """                        Spacer(Modifier.size(10.dp))
                        PilulaPlayer(
                            texto = if (videoDesligado) {
                                "Ligar vídeo"
                            } else {
                                "Vídeo desligado"
                            },
                        ) {
""",
        """                        AcaoPlayer(
                            texto = if (videoDesligado) {
                                "Ligar vídeo"
                            } else {
                                "Vídeo desligado"
                            },
                            icone = MaterialSymbols.RoundedFilled.VisibilityOff,
                        ) {
""",
    ),
]

# ----------------------------------------------------------------
# Pecas visuais: PilulaPlayer vira AcaoPlayer (icone + texto
# pequeno, sem fundo) e BotaoPularDez desenha a seta circular
# com o "10" dentro, sem circulo de fundo.
# ----------------------------------------------------------------
PECAS_VELHAS_INICIO = """// INKVERSE streaming (auditoria 11): pecas visuais do player
// estilo Netflix, com a identidade roxo/ciano do INKVERSE.
"""
PECAS_VELHAS_FIM = """/**\n * Barra de progresso estilo streaming:"""

PECAS_NOVAS = """// INKVERSE player Netflix (auditoria 17): pecas visuais sem
// pilula nem circulo de fundo, branco sobre o video; roxo/ciano
// so nos acentos (bolinha da barra, selecao).

// Acao da fileira de baixo e do topo: icone branco com texto
// pequeno embaixo, sem fundo, igual a Netflix.
@Composable
private fun AcaoPlayer(
    texto: String,
    icone: ImageVector,
    onClick: () -> Unit,
) {
    Column(
        modifier = Modifier
            .clickable { onClick() }
            .padding(horizontal = 10.dp, vertical = 6.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(
            imageVector = icone,
            contentDescription = texto,
            tint = Color.White,
            modifier = Modifier.size(26.dp),
        )
        Spacer(Modifier.height(3.dp))
        Text(
            text = texto,
            color = Color.White,
            style = MaterialTheme.typography.labelSmall,
            maxLines = 1,
        )
    }
}

// Botao de voltar/avancar 10s: seta circular desenhada com o
// "10" dentro, sem circulo de fundo, igual a Netflix. A colecao
// de icones do projeto nao tem replay/forward 10, entao a seta
// e desenhada aqui.
@Composable
private fun BotaoPularDez(segundos: Int, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(72.dp)
            .clickable { onClick() },
        contentAlignment = Alignment.Center,
    ) {
        Canvas(modifier = Modifier.size(52.dp)) {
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
        Text(
            text = "10",
            color = Color.White,
            fontWeight = FontWeight.Bold,
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(top = 6.dp),
        )
    }
}

"""


def passo_pecas(texto):
    if MARCA in texto and "private fun AcaoPlayer(" in texto:
        print("ja aplicado: pecas visuais Netflix")
        return texto
    ini = texto.find(PECAS_VELHAS_INICIO)
    if ini < 0:
        # Estado parcial: cabecalho novo ja entrou mas a funcao
        # nao. Troca do cabecalho novo ate a barra de progresso.
        ini = texto.find("// INKVERSE player Netflix (auditoria 17)")
    if ini < 0:
        print("AVISO: inicio das pecas visuais nao encontrado")
        return texto
    fim = texto.find(PECAS_VELHAS_FIM, ini)
    if fim < 0:
        print("AVISO: fim das pecas visuais nao encontrado")
        return texto
    texto = texto[:ini] + PECAS_NOVAS + texto[fim:]
    print("aplicado: pecas visuais Netflix")
    return texto


# Pilula que sobra (Cancelar do proximo episodio e Desbloquear)
# vira texto simples sem fundo, no mesmo padrao.
RESTOS = [
    (
        'PilulaPlayer(texto = "Cancelar") {',
        'AcaoPlayer(texto = "Cancelar", icone = MaterialSymbols.Rounded.Block) {',
    ),
    (
        'PilulaPlayer(texto = "Desbloquear") {',
        'AcaoPlayer(texto = "Desbloquear", icone = MaterialSymbols.Rounded.Block) {',
    ),
]


def trocar(texto, velho, novo, nome):
    if novo in texto:
        print("ja aplicado:", nome)
        return texto
    if velho in texto:
        print("aplicado:", nome)
        return texto.replace(velho, novo, 1)
    print("AVISO: trecho nao encontrado:", nome)
    return texto


def main():
    if not ALVO.exists():
        print("AVISO: PlayerActivity.kt nao encontrado, nada a fazer")
        return 0
    texto = ALVO.read_text(encoding="utf-8")
    texto = passo_imports(texto)
    texto = trocar(texto, TOPO_FUNDO_VELHO, TOPO_FUNDO_NOVO, "degrade do topo")
    texto = trocar(texto, TOPO_VELHO, TOPO_NOVO, "voltar sem circulo")
    texto = trocar(texto, DIREITA_VELHA, DIREITA_NOVA, "topo direito sem pilula")
    texto = trocar(texto, GIRAR_VELHO, GIRAR_NOVO, "icone girar")
    texto = trocar(texto, CENTRO_VELHO, CENTRO_NOVO, "centro equilibrado")
    texto = trocar(texto, BAIXO_FUNDO_VELHO, BAIXO_FUNDO_NOVO, "degrade de baixo")
    texto = trocar(texto, PULAR_VELHO, PULAR_NOVO, "pular abertura discreto")
    texto = passo_barra(texto)
    if FILEIRA_NOVA in texto:
        print("ja aplicado: fileira sem pilula")
    elif "AcaoPlayer(\n                            texto = \"Velocidade" in texto:
        print("ja aplicado: fileira sem pilula (arranjo confere abaixo)")
    else:
        texto = trocar(texto, FILEIRA_VELHA, FILEIRA_NOVA, "fileira sem pilula")
    # Estado parcial: fileira nova mas arranjo antigo.
    if FILEIRA_NOVA in texto or "AcaoPlayer(\n                            texto = \"Velocidade" in texto:
        texto = trocar(
            texto,
            "                        horizontalArrangement = Arrangement.Center,\n"
            "                        verticalAlignment = Alignment.CenterVertically,\n"
            "                    ) {\n"
            "                        AcaoPlayer(",
            "                        horizontalArrangement = Arrangement.SpaceEvenly,\n"
            "                        verticalAlignment = Alignment.CenterVertically,\n"
            "                    ) {\n"
            "                        AcaoPlayer(",
            "arranjo da fileira",
        )
    for velho, novo in ACOES_VELHAS:
        texto = trocar(texto, velho, novo, "acao da fileira")
    texto = passo_pecas(texto)
    for velho, novo in RESTOS:
        texto = trocar(texto, velho, novo, "pilula restante")
    if "PilulaPlayer" in texto:
        print("AVISO: ainda resta PilulaPlayer no arquivo")
    ALVO.write_text(texto, encoding="utf-8")
    print("pronto: visual Netflix aplicado no player")
    return 0


if __name__ == "__main__":
    sys.exit(main())
