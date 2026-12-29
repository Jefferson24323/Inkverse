#!/usr/bin/env python3
# INKVERSE - auditoria 61: extensoes ocultas pelo filtro
# ganham aviso com botao pra mostrar (relato do Jefferson
# 2026-12-29 02:07: "Meu app nao ta lendo toda fonte
# dessa extensao salmanbappi/extensions-repo").
# Diagnostico no indice publico atual da loja SB
# (2026-12-29): 103 extensoes / 104 fontes, todas lib
# 16, nos dois formatos (index.min.json e index.pb,
# 103 nos dois, todas com pacote e apk). O app le o
# catalogo inteiro; o que some da tela e filtro:
# 16 extensoes da SB sao 18+ e "Mostrar extensoes 18+"
# nasce desligado, e o filtro de idioma esconde as de
# bengali/arabe/hindi/espanhol sem dizer nada. Alem
# disso a mesma extensao em mais de uma loja aparece
# uma vez so (a de maior versao), entao nem toda
# extensao da SB mostra o selo SB. Correcao: no topo
# da lista de Extensoes, aviso em portugues com a
# contagem das ocultas pelo filtro e botao pra mostrar
# tudo, igual ao aviso que Fontes ja tem. Nada muda
# no catalogo nem nos filtros em si.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVO = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "ui/browse/anime/AnimeBrowseTab.kt"
)

EDICOES = [
    (
        "contagem das extensoes ocultas pelo filtro",
        (
            "    }.groupBy { it.idioma }\n"
            "        .entries\n"
            "        .sortedBy { prioridadeIdioma(it.key) }\n"
        ),
        (
            "    }.groupBy { it.idioma }\n"
            "        .entries\n"
            "        .sortedBy { prioridadeIdioma(it.key) }\n"
            "    // INKVERSE (auditoria 61): extensao escondida pelo\n"
            "    // filtro (18+ desligado ou idioma escolhido) nao\n"
            "    // some em silencio: a lista avisa quantas sao e\n"
            "    // oferece mostrar tudo, igual ao aviso de Fontes.\n"
            "    val ocultasAdultas = if (estado.mostrarAdultas) {\n"
            "        0\n"
            "    } else {\n"
            "        estado.extensoes.count { extensao ->\n"
            "            extensao.adulta && combinaBusca(extensao)\n"
            "        }\n"
            "    }\n"
            "    val ocultasIdioma = if (estado.filtroIdioma == \"todas\") {\n"
            "        0\n"
            "    } else {\n"
            "        estado.extensoes.count { extensao ->\n"
            "            extensao.pacote !in estado.instaladas &&\n"
            "                extensao.idioma != estado.filtroIdioma &&\n"
            "                (estado.mostrarAdultas || !extensao.adulta) &&\n"
            "                combinaBusca(extensao)\n"
            "        }\n"
            "    }\n"
        ),
        "val ocultasAdultas = if (estado.mostrarAdultas)",
    ),
    (
        "aviso de ocultas no topo da lista de extensoes",
        (
            "                    // Lista simples igual as extensoes de manga:\n"
            "                    // cabecalho de secao e linhas planas, sem\n"
            "                    // cartao agrupado em volta.\n"
        ),
        (
            "                    // Lista simples igual as extensoes de manga:\n"
            "                    // cabecalho de secao e linhas planas, sem\n"
            "                    // cartao agrupado em volta.\n"
            "                    if (ocultasAdultas > 0 || ocultasIdioma > 0) {\n"
            "                        item(key = \"aviso-ocultas\") {\n"
            "                            Column(\n"
            "                                modifier = Modifier.padding(\n"
            "                                    horizontal = 16.dp,\n"
            "                                    vertical = 8.dp,\n"
            "                                ),\n"
            "                            ) {\n"
            "                                if (ocultasAdultas > 0) {\n"
            "                                    Text(\n"
            "                                        text = ocultasAdultas.toString() +\n"
            "                                            \" extensão(ões) 18+ oculta(s) \" +\n"
            "                                            \"pelo filtro.\",\n"
            "                                        style = MaterialTheme.typography\n"
            "                                            .bodyMedium,\n"
            "                                        color = MaterialTheme.colorScheme\n"
            "                                            .onSurfaceVariant,\n"
            "                                    )\n"
            "                                }\n"
            "                                if (ocultasIdioma > 0) {\n"
            "                                    Text(\n"
            "                                        text = ocultasIdioma.toString() +\n"
            "                                            \" extensão(ões) de outro \" +\n"
            "                                            \"idioma oculta(s) pelo filtro.\",\n"
            "                                        style = MaterialTheme.typography\n"
            "                                            .bodyMedium,\n"
            "                                        color = MaterialTheme.colorScheme\n"
            "                                            .onSurfaceVariant,\n"
            "                                    )\n"
            "                                }\n"
            "                                TextButton(\n"
            "                                    onClick = {\n"
            "                                        estado.mostrarAdultas = true\n"
            "                                        estado.filtroIdioma = \"todas\"\n"
            "                                    },\n"
            "                                ) {\n"
            "                                    Text(\"Mostrar todas as extensões\")\n"
            "                                }\n"
            "                            }\n"
            "                        }\n"
            "                    }\n"
        ),
        "item(key = \"aviso-ocultas\")",
    ),
]


def main() -> int:
    if not ARQUIVO.exists():
        print("erro: AnimeBrowseTab.kt nao encontrado", file=sys.stderr)
        return 1
    texto = ARQUIVO.read_text(encoding="utf-8")
    for nome, antes, depois, marca in EDICOES:
        if marca in texto:
            print("ja aplicado: " + nome)
        elif antes in texto:
            texto = texto.replace(antes, depois, 1)
            print("aplicado: " + nome)
        else:
            print("erro: trecho nao encontrado: " + nome, file=sys.stderr)
            return 1
    ARQUIVO.write_text(texto, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
