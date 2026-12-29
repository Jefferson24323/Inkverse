#!/usr/bin/env python3
# INKVERSE - auditoria 64b: correcao do erro de
# compilacao depois do pacote 64 (log do Jefferson
# 2026-12-29 09:34, Build & Test
# :app:compileDebugKotlin FAILED):
# AnimeBuscaGlobal.kt:445:36 e AnimeFeed.kt:677:32
# Unresolved reference 'naBiblioteca'.
# Causa: no pacote 63 (selo na biblioteca), o efeito
# de capa apagada (alpha 0.34) foi ancorado em
# "modifier = Modifier.fillMaxSize()," e a troca
# pegou a PRIMEIRA ocorrencia de cada arquivo, que
# era a LazyColumn da tela inteira, nao a capa. Na
# lista, naBiblioteca nao existe - dai o erro. Na
# fonte e nos relacionados a ancora era unica e
# acertou a capa.
# Correcao: tira o alpha da lista e coloca na capa
# (AsyncImage da CapaBuscaGlobal e da CapaFeed),
# onde naBiblioteca e parametro. O import do alpha
# ja existe nos dois arquivos.
# Varredura estatica dos arquivos tocados pelos
# pacotes 57 a 64 (15 arquivos .kt, ~4.300 linhas
# adicionadas): simbolos com import, chaves e
# parenteses balanceados, nenhum !!, nenhum cast,
# nenhum + no inicio de linha; os unicos nomes sem
# import sao de import padrao do Kotlin/Java
# (Charsets, RegexOption, LinkageError) ou entradas
# de enum. Isso cobre simbolo faltando e estrutura;
# tipo inferido e nullable so o compilador do
# Actions confirma.
# Nome ordena depois do 64: pode subir junto com
# ele, sem apagar o que estiver na raiz.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ANIME = "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/"

CAPA_ANTES = (
    "                contentScale = ContentScale.Crop,\n"
    "                modifier = Modifier.fillMaxSize(),\n"
)
CAPA_DEPOIS = (
    "                contentScale = ContentScale.Crop,\n"
    "                modifier = Modifier\n"
    "                    .fillMaxSize()\n"
    "                    .alpha(if (naBiblioteca) 0.34f else 1f),\n"
)

EDICOES = [
    (
        ANIME + "AnimeBuscaGlobal.kt",
        "alpha fora da lista na busca global",
        "                LazyColumn(\n"
        "                    modifier = Modifier\n"
        "                        .fillMaxSize()\n"
        "                        .alpha(if (naBiblioteca) 0.34f else 1f),\n",
        "                LazyColumn(\n"
        "                    modifier = Modifier.fillMaxSize(),\n",
    ),
    (
        ANIME + "AnimeBuscaGlobal.kt",
        "capa apagada na busca global",
        CAPA_ANTES,
        CAPA_DEPOIS,
    ),
    (
        ANIME + "AnimeFeed.kt",
        "alpha fora da lista no feed",
        "            LazyColumn(\n"
        "                modifier = Modifier\n"
        "                    .fillMaxSize()\n"
        "                    .alpha(if (naBiblioteca) 0.34f else 1f),\n",
        "            LazyColumn(\n"
        "                modifier = Modifier.fillMaxSize(),\n",
    ),
    (
        ANIME + "AnimeFeed.kt",
        "capa apagada no feed",
        CAPA_ANTES,
        CAPA_DEPOIS,
    ),
]


def main() -> int:
    for caminho, rotulo, antes, depois in EDICOES:
        arquivo = RAIZ / caminho
        if not arquivo.exists():
            print("erro: " + caminho + " nao encontrado", file=sys.stderr)
            return 1
        texto = arquivo.read_text(encoding="utf-8")
        if depois in texto and antes not in texto:
            print("ja aplicado: " + rotulo)
        elif antes in texto:
            texto = texto.replace(antes, depois, 1)
            arquivo.write_text(texto, encoding="utf-8")
            print("aplicado: " + rotulo)
        else:
            print("erro: ancora nao encontrada: " + rotulo, file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
