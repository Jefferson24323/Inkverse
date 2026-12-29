# INKVERSE - pacote 68: layout do player 100% estilo Netflix.
# Revisao do pacote-player-estilo-netflix_68_hxu6.py que o
# Jefferson trouxe de outra ferramenta (2026-12-28), conferido
# contra o codigo atual (gestos, +85s, setas limpas, miniatura,
# Anime4K e Chromecast ja dentro). Do pacote dele entraram:
# fundo escurecido por igual, titulo no centro, sem Legendas
# repetido no topo, so o tempo restante ao lado da barra e
# Proporcao/Video desligado em Mais opcoes. Nao entraram: barra
# vermelha (a identidade roxo/ciano fica na bolinha e no
# degradê) e texto ao lado do icone (na Netflix o texto fica
# embaixo do icone, como ja estava). De quebra, o topo ficou
# enxuto igual a Netflix (voltar, titulo no centro, TV) com
# PiP e girar tela em Mais opcoes, Capitulos saiu da fileira
# (continua em Mais opcoes) e a pilula +85s ganhou o mesmo
# contorno branco do Pular abertura. So visual: nenhuma funcao
# sai, motor e gestos intocados. Idempotente e de estado
# parcialmente aplicado: cada edicao reconhece o resultado.
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
CAMINHO = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerActivity.kt"
)
texto = CAMINHO.read_text(encoding="utf-8")
original = texto


def trocar(antigo, novo, rotulo):
    global texto
    if novo in texto:
        print("ja aplicado:", rotulo)
        return
    if texto.count(antigo) != 1:
        sys.exit("ERRO: ancora nao unica (" + rotulo + ")")
    texto = texto.replace(antigo, novo, 1)
    print("aplicado:", rotulo)


def remover(trecho, rotulo):
    global texto
    if trecho not in texto:
        print("ja aplicado:", rotulo)
        return
    if texto.count(trecho) != 1:
        sys.exit("ERRO: ancora nao unica (" + rotulo + ")")
    texto = texto.replace(trecho, "", 1)
    print("aplicado:", rotulo)


def cortar(inicio, fim, substituto, rotulo):
    # Remove do marcador de inicio ate antes do marcador de fim.
    global texto
    if substituto in texto:
        print("ja aplicado:", rotulo)
        return
    if texto.count(inicio) != 1 or texto.count(fim) < 1:
        sys.exit("ERRO: ancora nao unica (" + rotulo + ")")
    a = texto.index(inicio)
    b = texto.index(fim, a)
    texto = texto[:a] + substituto + texto[b:]
    print("aplicado:", rotulo)


# Import do alinhamento do titulo no centro.
trocar(
    "import androidx.compose.ui.text.font.FontWeight\n"
    "import androidx.compose.ui.text.style.TextOverflow\n",
    "import androidx.compose.ui.text.font.FontWeight\n"
    "import androidx.compose.ui.text.style.TextAlign\n"
    "import androidx.compose.ui.text.style.TextOverflow\n",
    "import TextAlign",
)

# Icones que saem da tela (funcoes vao pra Mais opcoes).
for icone in ("Bookmark", "Crop", "MobileRotate", "TabClose"):
    remover(
        "import mihon.icons.materialsymbols.rounded." + icone + "\n",
        "import " + icone,
    )
remover(
    "import mihon.icons.materialsymbols.roundedfilled.VisibilityOff\n",
    "import VisibilityOff",
)

# Fundo escurecido por igual com os controles visiveis, sem
# degrade separado no topo e embaixo, igual a Netflix.
trocar(
    "            Column(modifier = Modifier.fillMaxSize()) {\n",
    "            // INKVERSE (auditoria 68): fundo escurecido\n"
    "            // por igual com os controles visiveis,\n"
    "            // igual a Netflix.\n"
    "            Column(\n"
    "                modifier = Modifier\n"
    "                    .fillMaxSize()\n"
    "                    .background(Color(0x66000000)),\n"
    "            ) {\n",
    "fundo escurecido",
)
remover(
    "                        .background(\n"
    "                            Brush.verticalGradient(\n"
    "                                listOf(Color(0x99000000), Color.Transparent),\n"
    "                            ),\n"
    "                        )\n",
    "degrade do topo",
)
remover(
    "                        .background(\n"
    "                            Brush.verticalGradient(\n"
    "                                listOf(Color.Transparent, Color(0xB3000000)),\n"
    "                            ),\n"
    "                        )\n",
    "degrade de baixo",
)

# Titulo no centro do topo.
trocar(
    "                    Column(\n"
    "                        modifier = Modifier\n"
    "                            .weight(1f)\n"
    "                            .padding(horizontal = 12.dp),\n"
    "                    ) {\n",
    "                    Column(\n"
    "                        modifier = Modifier\n"
    "                            .weight(1f)\n"
    "                            .padding(horizontal = 12.dp),\n"
    "                        horizontalAlignment =\n"
    "                        Alignment.CenterHorizontally,\n"
    "                    ) {\n",
    "titulo no centro",
)
trocar(
    "                        Text(\n"
    "                            text = tituloTopo,\n"
    "                            color = Color.White,\n"
    "                            fontWeight = FontWeight.Bold,\n"
    "                            style = MaterialTheme.typography.titleMedium,\n"
    "                            maxLines = 1,\n",
    "                        Text(\n"
    "                            text = tituloTopo,\n"
    "                            color = Color.White,\n"
    "                            fontWeight = FontWeight.Bold,\n"
    "                            style = MaterialTheme.typography.titleMedium,\n"
    "                            textAlign = TextAlign.Center,\n"
    "                            maxLines = 1,\n",
    "titulo centralizado",
)
trocar(
    "                            Text(\n"
    "                                text = subtituloTopo,\n"
    "                                color = Color(0xFFB9BED6),\n"
    "                                style = MaterialTheme.typography.bodySmall,\n"
    "                                maxLines = 1,\n",
    "                            Text(\n"
    "                                text = subtituloTopo,\n"
    "                                color = Color(0xFFB9BED6),\n"
    "                                style = MaterialTheme.typography.bodySmall,\n"
    "                                textAlign = TextAlign.Center,\n"
    "                                maxLines = 1,\n",
    "subtitulo centralizado",
)

# Topo enxuto: Legendas repetido, PiP e girar tela saem do
# topo (PiP e girar vao pra Mais opcoes; Legendas ja esta em
# Audio e legendas). Fica voltar, titulo e o botao TV.
cortar(
    "                    AcaoPlayer(\n"
    "                        texto = \"Legendas\",\n",
    "                Spacer(Modifier.weight(1f))\n",
    "                    // INKVERSE (auditoria 68): topo\n"
    "                    // enxuto igual a Netflix; PiP e\n"
    "                    // girar tela em Mais opcoes.\n"
    "                }\n",
    "topo enxuto",
)

# Centro mais junto, igual a Netflix: espacos menores e play
# um pouco menor, sem circulo nem fundo.
if "Spacer(Modifier.size(40.dp))" in texto:
    print("ja aplicado: espacos do centro")
else:
    if texto.count("Spacer(Modifier.size(56.dp))") != 2:
        sys.exit("ERRO: ancora nao unica (espacos do centro)")
    texto = texto.replace(
        "Spacer(Modifier.size(56.dp))",
        "Spacer(Modifier.size(40.dp))",
    )
    print("aplicado: espacos do centro")
trocar(
    "                            contentDescription = if (pausado) \"Tocar\" else \"Pausar\",\n"
    "                            tint = Color.White,\n"
    "                            modifier = Modifier.size(72.dp),\n",
    "                            contentDescription = if (pausado) \"Tocar\" else \"Pausar\",\n"
    "                            tint = Color.White,\n"
    "                            modifier = Modifier.size(64.dp),\n",
    "play do centro",
)

# Pilula +85s com o mesmo contorno branco do Pular abertura.
trocar(
    "                                    .border(\n"
    "                                        1.dp,\n"
    "                                        Color(0xFF06B6D4),\n"
    "                                        RoundedCornerShape(50),\n"
    "                                    )\n"
    "                                    .background(\n"
    "                                        Color(0x66000000),\n"
    "                                        RoundedCornerShape(50),\n"
    "                                    )\n",
    "                                    .border(\n"
    "                                        1.dp,\n"
    "                                        Color(0x80FFFFFF),\n"
    "                                        RoundedCornerShape(4.dp),\n"
    "                                    )\n"
    "                                    .background(\n"
    "                                        Color(0x66000000),\n"
    "                                        RoundedCornerShape(4.dp),\n"
    "                                    )\n",
    "pilula +85s",
)

# So o tempo restante ao lado da barra, igual a Netflix.
remover(
    "                        Text(\n"
    "                            text = formatarTempo(posicaoExibida),\n"
    "                            color = Color.White,\n"
    "                            style = MaterialTheme.typography.bodySmall,\n"
    "                            fontWeight = FontWeight.Bold,\n"
    "                        )\n",
    "tempo decorrido",
)
trocar(
    "                        Text(\n"
    "                            text = \"-\" + formatarTempo(\n"
    "                                (duracaoMs - posicaoExibida).coerceAtLeast(0L),\n"
    "                            ),\n"
    "                            color = Color(0xFFB9BED6),\n"
    "                            style = MaterialTheme.typography.bodySmall,\n"
    "                        )\n",
    "                        Text(\n"
    "                            text = \"-\" + formatarTempo(\n"
    "                                (duracaoMs - posicaoExibida).coerceAtLeast(0L),\n"
    "                            ),\n"
    "                            color = Color.White,\n"
    "                            style = MaterialTheme.typography.bodySmall,\n"
    "                            modifier = Modifier.padding(start = 8.dp),\n"
    "                        )\n",
    "tempo restante",
)

# Fileira de baixo igual a Netflix: Velocidade, Bloquear,
# Episodios, Audio e legendas, Proximo ep. e Mais opcoes.
# Capitulos, Tela e Video desligado vao pra Mais opcoes.
remover(
    "                        if (capitulos.isNotEmpty()) {\n"
    "                            AcaoPlayer(\n"
    "                                texto = \"Capítulos\",\n"
    "                                icone = MaterialSymbols.Rounded.Bookmark,\n"
    "                            ) { abrirMenuCapitulos() }\n"
    "                        }\n",
    "capitulos da fileira",
)
remover(
    "                        AcaoPlayer(\n"
    "                            texto = \"Tela: \" +\n"
    "                                rotuloProporcao(proporcaoTela),\n"
    "                            icone = MaterialSymbols.Rounded.Crop,\n"
    "                        ) { alternarProporcao() }\n",
    "tela da fileira",
)
cortar(
    "                        AcaoPlayer(\n"
    "                            texto = if (videoDesligado) {\n",
    "                    }\n"
    "                }\n"
    "            }\n"
    "        }\n"
    "        if (controlesTravados",
    "                        // INKVERSE (auditoria 68): video\n"
    "                        // desligado em Mais opcoes.\n",
    "video desligado da fileira",
)

# Acoes da fileira com respiro igual ao da Netflix.
trocar(
    "            .padding(horizontal = 10.dp, vertical = 6.dp),\n",
    "            .padding(horizontal = 14.dp, vertical = 8.dp),\n",
    "respiro das acoes",
)

# Mais opcoes ganha Proporcao, So audio, PiP e Girar tela,
# na secao Tela e video que ja existe.
trocar(
    "                    Text(\n"
    "                        text = \"Tela e vídeo\",\n"
    "                        fontWeight = FontWeight.Bold,\n"
    "                        color = Color(0xFF06B6D4),\n"
    "                    )\n"
    "                    Spacer(Modifier.height(6.dp))\n",
    "                    Text(\n"
    "                        text = \"Tela e vídeo\",\n"
    "                        fontWeight = FontWeight.Bold,\n"
    "                        color = Color(0xFF06B6D4),\n"
    "                    )\n"
    "                    Spacer(Modifier.height(6.dp))\n"
    "                    // INKVERSE (auditoria 68): o que saiu\n"
    "                    // do topo e da fileira mora aqui, sem\n"
    "                    // perder nenhuma funcao.\n"
    "                    LinhaFaixa(\n"
    "                        rotulo = \"Proporção: \" +\n"
    "                            rotuloProporcao(proporcaoTela),\n"
    "                        selecionada = false,\n"
    "                        onClick = { alternarProporcao() },\n"
    "                    )\n"
    "                    LinhaFaixa(\n"
    "                        rotulo = \"Só áudio (desligar o vídeo)\",\n"
    "                        selecionada = videoDesligado,\n"
    "                        onClick = {\n"
    "                            videoDesligado = !videoDesligado\n"
    "                            if (!destruido) {\n"
    "                                runCatching {\n"
    "                                    motor.setPropertyString(\n"
    "                                        \"vid\",\n"
    "                                        if (videoDesligado) {\n"
    "                                            \"no\"\n"
    "                                        } else {\n"
    "                                            \"auto\"\n"
    "                                        },\n"
    "                                    )\n"
    "                                }\n"
    "                            }\n"
    "                            aviso = if (videoDesligado) {\n"
    "                                \"Só o áudio tocando\"\n"
    "                            } else {\n"
    "                                \"Vídeo ligado\"\n"
    "                            }\n"
    "                            menuMaisAberto = false\n"
    "                            mostrarControles()\n"
    "                        },\n"
    "                    )\n"
    "                    LinhaFaixa(\n"
    "                        rotulo = \"PiP (janela flutuante)\",\n"
    "                        selecionada = false,\n"
    "                        onClick = {\n"
    "                            menuMaisAberto = false\n"
    "                            entrarPip()\n"
    "                        },\n"
    "                    )\n"
    "                    LinhaFaixa(\n"
    "                        rotulo = if (rotacaoLivre) {\n"
    "                            \"Girar tela: livre\"\n"
    "                        } else {\n"
    "                            \"Girar tela: paisagem travada\"\n"
    "                        },\n"
    "                        selecionada = rotacaoLivre,\n"
    "                        onClick = {\n"
    "                            rotacaoLivre = !rotacaoLivre\n"
    "                            activity?.requestedOrientation =\n"
    "                                if (rotacaoLivre) {\n"
    "                                    ActivityInfo\n"
    "                                        .SCREEN_ORIENTATION_SENSOR\n"
    "                                } else {\n"
    "                                    ActivityInfo\n"
    "                                        .SCREEN_ORIENTATION_SENSOR_LANDSCAPE\n"
    "                                }\n"
    "                            aviso = if (rotacaoLivre) {\n"
    "                                \"Rotação livre\"\n"
    "                            } else {\n"
    "                                \"Paisagem travada\"\n"
    "                            }\n"
    "                            menuMaisAberto = false\n"
    "                            mostrarControles()\n"
    "                        },\n"
    "                    )\n",
    "mais opcoes tela e video",
)

if texto != original:
    CAMINHO.write_text(texto, encoding="utf-8")
print("Player com layout estilo Netflix (pacote 68).")
