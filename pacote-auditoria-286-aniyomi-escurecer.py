#!/usr/bin/env python3
# INKVERSE pacote 286: primeira fatia do link
# do Aniyomi que o Jefferson mandou em
# 2027-01-01 (github.com/aniyomiorg/aniyomi),
# conferido contra o app atual. Aniyomi ja e
# referencia dele desde 2026-12-28, a mais
# proxima do que ele esta construindo. Licenca
# Apache 2.0: adaptar com credito. Estado
# atual v0.18.2.1 (2026-09-14): suporte a
# extensions-lib v17, entradas relacionadas,
# servidor HTTP pra extensoes, previa ao
# arrastar, torrent, hosters/temporadas.
# Quase tudo ja existe aqui: torrent (251),
# previa (65), hosters/temporadas, servidor
# HTTP da fonte no player, pular com tempos da
# fonte e offline (279), busca por voz (278),
# trackers dos dois lados. extensions-lib v17
# e entradas relacionadas ficam na fila:
# mexem no formato das extensoes e nos
# detalhes, fatias proprias conferidas contra
# as lojas reais dele antes de anunciar.
# O que faltava e entra, do Aniyomi (brilho
# negativo): arrastar o brilho pra baixo passa
# do minimo do aparelho e escurece o video
# com uma camada preta, pra assistir no
# escuro sem incomodar. Controles continuam
# legiveis por cima. Sobre o 285, sem desfazer
# pacote anterior. Idempotente.
import pathlib
import sys

DOC = """# INKVERSE — Aniyomi conferido, escurecer
# alem do minimo (pacote 286)

Link que o Jefferson mandou em 2027-01-01:
github.com/aniyomiorg/aniyomi. Aniyomi ja e
referencia dele desde 2026-12-28, a mais
proxima do que ele esta construindo. Licenca
Apache 2.0: adaptar com credito. Nada subiu
inteiro.

## O que o repositorio traz de novo

- v0.18.2.1 (2026-09-14): suporte a
  extensions-lib v17.
- v0.18.2.0: entradas relacionadas,
  servidor HTTP pra uso das extensoes,
  previa em miniatura ao arrastar a barra e
  torrent no player.
- Antes: hosters e temporadas da fonte,
  tempos de pular vindos da extensao, filtros
  de video, brilho negativo (escurecer alem
  do minimo), botoes personalizados em Lua,
  editor de script do MPV, selecao de legenda
  automatica melhor e tamanho da lista em
  controle deslizante.

## O que ja existia (nao refeito)

- Torrent com envio limitado e cache pela
  memoria (251, 272), previa ao arrastar
  (65), hosters/temporadas, servidor HTTP da
  fonte subindo no player, pular abertura com
  tempos da fonte/comunidade e offline
  (41, 279), Anime4K e filtros, mpv.conf,
  busca por voz (278), trackers dos dois
  lados sem andar pra tras (277) e
  atualizacao propria.

## Fila do Aniyomi

1. extensions-lib v17: conferir o formato
   novo contra as lojas reais dele (yuzono,
   salmanbappi, ProjectNox) antes de mexer;
   fonte instalada nao pode sumir.
2. Entradas relacionadas da fonte nos
   detalhes, mangá e anime.
3. Botoes personalizados do player e editor
   de script, alem do mpv.conf atual.
4. Tamanho da lista em controle deslizante
   nas bibliotecas dos dois lados.

Fora: marca/nome dele, fonte embutida e
scraping especifico.

## O que faltava e entrou

- Escurecer alem do minimo, comportamento do
  brilho negativo do Aniyomi com codigo
  proprio: o gesto de brilho desce abaixo de
  1% ate -70%; abaixo do minimo, o brilho da
  tela fica no minimo e uma camada preta
  sobre o video escurece o resto. Os
  controles ficam por cima, legiveis. O valor
  lembrado pro proximo episodio guarda tambem
  o escurecimento. Nada nasce ligado: so
  acontece arrastando o brilho pra baixo.
"""

CHANGELOG = """
## INKVERSE pacote 286
- Primeira fatia do Aniyomi (Apache 2.0,
  referencia desde 2026-12-28) conferido no
  estado atual v0.18.2.1: torrent, previa,
  hosters/temporadas e servidor HTTP da fonte
  ja existiam; extensions-lib v17 e entradas
  relacionadas ficam na fila, conferidas
  contra as lojas reais antes de mexer. Entra
  o escurecer alem do minimo (brilho negativo
  do Aniyomi, codigo proprio): o gesto de
  brilho desce ate -70% com camada preta sobre
  o video, controles legiveis por cima e o
  valor lembrado guarda o escurecimento.
"""

RAIZ = pathlib.Path.cwd()
CHANGELOG_ATUAL = RAIZ / "CHANGELOG.md"
if "## INKVERSE pacote 285" not in CHANGELOG_ATUAL.read_text(
    encoding="utf-8",
):
    print("Pacote 285 ainda nao aplicado; abortando sem escrever.")
    sys.exit(1)


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def gravar(caminho, texto):
    destino = RAIZ / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists() or destino.read_text(encoding="utf-8") != texto:
        destino.write_text(texto, encoding="utf-8")


def trocar(caminho, antigo, novo, marca):
    texto = ler(caminho)
    if marca in texto:
        return
    if texto.count(antigo) != 1:
        print("Ancora nao unica ou ausente em " + caminho)
        sys.exit(1)
    gravar(caminho, texto.replace(antigo, novo, 1))


PLAYER = (
    "app/src/main/java/eu/kanade/tachiyomi/ui/player/"
    "PlayerActivity.kt"
)

# 1) Estado do escurecimento, antes do aviso.
# Guarda e o nome da variavel nova, que so
# esta edicao escreve (licao do 271/274).
trocar(
    PLAYER,
    "    var aviso by remember {\n",
    "    // INKVERSE pacote 286: escurecimento alem do\n"
    "    // minimo (brilho negativo do Aniyomi, codigo\n"
    "    // proprio). 0 = sem camada; ate 0.7 de preto\n"
    "    // sobre o video, controles por cima.\n"
    "    var escurecimento286 by remember {\n"
    "        mutableFloatStateOf(0f)\n"
    "    }\n"
    "    var aviso by remember {\n",
    "escurecimento286",
)

# 2) Camada preta sobre o video, logo depois
# da visao do MPV e antes do relogio/controles.
trocar(
    PLAYER,
    "        // INKVERSE (auditoria 48): relogio no canto com os\n",
    "        // INKVERSE pacote 286: camada do escurecimento\n"
    "        // sobre o video; nao consome toque e os\n"
    "        // controles desenhados depois ficam legiveis.\n"
    "        if (escurecimento286 > 0f) {\n"
    "            Box(\n"
    "                modifier = Modifier\n"
    "                    .fillMaxSize()\n"
    "                    .background(\n"
    "                        Color.Black.copy(\n"
    "                            alpha = escurecimento286,\n"
    "                        ),\n"
    "                    ),\n"
    "            )\n"
    "        }\n"
    "\n"
    "        // INKVERSE (auditoria 48): relogio no canto com os\n",
    "camada do escurecimento",
)

# 3) Gesto de brilho desce abaixo do minimo.
trocar(
    PLAYER,
    "                        val atual = janela.attributes.screenBrightness\n"
    "                            .takeIf { it >= 0f } ?: 0.5f\n"
    "                        val fator = configPlayer.sensibilidadeArrasto / 100f\n"
    "                        val novo = (\n"
    "                            atual - arrasto * fator /\n"
    "                                size.height\n"
    "                            ).coerceIn(0.01f, 1f)\n"
    "                        janela.attributes = janela.attributes.apply {\n"
    "                            screenBrightness = novo\n"
    "                        }\n",
    "                        val atual = janela.attributes.screenBrightness\n"
    "                            .takeIf { it >= 0f } ?: 0.5f\n"
    "                        val fator = configPlayer.sensibilidadeArrasto / 100f\n"
    "                        // INKVERSE pacote 286: efetivo abaixo\n"
    "                        // de 1% vira escurecimento (ate -70%).\n"
    "                        val efetivoAtual = atual - escurecimento286\n"
    "                        val novo = (\n"
    "                            efetivoAtual - arrasto * fator /\n"
    "                                size.height\n"
    "                            ).coerceIn(-0.7f, 1f)\n"
    "                        escurecimento286 = if (novo < 0.01f) {\n"
    "                            0.01f - novo\n"
    "                        } else {\n"
    "                            0f\n"
    "                        }\n"
    "                        janela.attributes = janela.attributes.apply {\n"
    "                            screenBrightness = novo.coerceAtLeast(0.01f)\n"
    "                        }\n",
    "efetivoAtual",
)

# 4) Brilho lembrado restaura tambem o
# escurecimento guardado.
trocar(
    PLAYER,
    "                if (brilho in 0.01f..1f) {\n"
    "                    activity?.window?.let { janela ->\n"
    "                        janela.attributes =\n"
    "                            janela.attributes.apply {\n"
    "                                screenBrightness = brilho\n"
    "                            }\n"
    "                    }\n"
    "                }\n",
    "                if (brilho in -0.7f..1f) {\n"
    "                    // INKVERSE pacote 286: lembrado abaixo\n"
    "                    // do minimo volta como escurecimento.\n"
    "                    escurecimento286 = if (brilho < 0.01f) {\n"
    "                        0.01f - brilho\n"
    "                    } else {\n"
    "                        0f\n"
    "                    }\n"
    "                    activity?.window?.let { janela ->\n"
    "                        janela.attributes =\n"
    "                            janela.attributes.apply {\n"
    "                                screenBrightness =\n"
    "                                    brilho.coerceAtLeast(0.01f)\n"
    "                            }\n"
    "                    }\n"
    "                }\n",
    "lembrado abaixo",
)

# 5) Doc, CHANGELOG e NOVIDADES pt+en com guarda.
gravar(
    "docs/architecture/INKVERSE-ANIYOMI-ESCURECER-286.md",
    DOC,
)
texto = ler("CHANGELOG.md")
if "## INKVERSE pacote 286" not in texto:
    gravar("CHANGELOG.md", texto.rstrip() + "\n" + CHANGELOG)

texto = ler("NOVIDADES.md")
if "escurece alem do minimo" not in texto:
    texto = texto.replace(
        "## Português\n",
        "## Português\n\n"
        "- No player, arrastar o brilho pra baixo\n"
        "  agora escurece alem do minimo do\n"
        "  celular, pra assistir no escuro sem\n"
        "  incomodar. Os controles continuam\n"
        "  legiveis.\n",
        1,
    )
    texto = texto.replace(
        "## English\n",
        "## English\n\n"
        "- In the player, dragging brightness down\n"
        "  now dims below your phone minimum, for\n"
        "  watching in the dark without the glare.\n"
        "  Controls stay readable.\n",
        1,
    )
    gravar("NOVIDADES.md", texto)

print("Pacote 286 aplicado.")
