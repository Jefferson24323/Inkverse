#!/usr/bin/env python3
"""INKVERSE pacote 237 - correcao da compilacao do Montar.

Log do Montar INKVERSE de 2026-12-31 (execucao das
16:03 UTC, versao automatica 6.1.5, depois do pacote
236 aplicado as 15:58 UTC): :app:compileReleaseKotlin
FAILED com 19 erros, todos no mesmo trecho de
RecomendacoesInicioViewModel.kt (linhas 243-271), do
pacote 233. Nao e rede (sem 429) nem push recusado: e
compilacao, entao a correcao e pacote novo, nao re-run.

Causa: o mapper da consulta getCategoriesByMangaIds foi
passado ao awaitAsList(), que nao aceita argumento; no
SQLDelight o mapper vai na chamada da consulta, como ja
faz a consulta de generos de anime no mesmo arquivo. Os
demais erros (tipos nao inferidos, first/second no tipo
gerado, size) sao cascata dessa chamada. A correcao move
o mapper pra consulta e tipa o mapa explicitamente.

Varredura do mesmo tipo: nos pacotes 226-236 so o 233
tinha awaitAsList com mapper; nenhum outro caso. Conta
por ultimo (decisao do Jefferson, 2026-12-31). Sem
migracao, sem apagar dado, sem mudanca visivel pra quem
instala (sem NOVIDADES; a lista acumulada continua).
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

EDICOES = {
    "app/src/main/java/eu/kanade/tachiyomi/ui/inicio/"
    "discovery/RecomendacoesInicioViewModel.kt": [
        (
            "        val categoriasPorManga = "
            "if (prefCategorias.isEmpty()) {\n"
            "            emptyMap()\n"
            "        } else {\n"
            "            database.categoryQueries\n"
            "                .getCategoriesByMangaIds("
            "candidatos.map { it.id })\n"
            "                .awaitAsList { mangaId, _, nome, _, _ ->\n"
            "                    mangaId to nome\n"
            "                }\n"
            "                .groupBy({ it.first }, { it.second })\n"
            "        }\n",
            "        // INKVERSE pacote 237: o mapper vai na\n"
            "        // consulta, nao no awaitAsList (correcao\n"
            "        // da compilacao do Montar, pacote 233).\n"
            "        val categoriasPorManga: Map<Long, List<String>> =\n"
            "            if (prefCategorias.isEmpty()) {\n"
            "                emptyMap()\n"
            "            } else {\n"
            "                database.categoryQueries\n"
            "                    .getCategoriesByMangaIds(\n"
            "                        candidatos.map { it.id },\n"
            "                    ) { mangaId, _, nome, _, _ ->\n"
            "                        mangaId to nome\n"
            "                    }\n"
            "                    .awaitAsList()\n"
            "                    .groupBy({ it.first }, { it.second })\n"
            "            }\n",
        ),
    ],
}

SECAO_CHANGELOG = """
## INKVERSE pacote 237

Correcao da compilacao do Montar de 2026-12-31
(versao automatica 6.1.5): os 19 erros de
:app:compileReleaseKotlin eram todos do mesmo trecho
do pacote 233 em RecomendacoesInicioViewModel.kt. O
mapper da consulta getCategoriesByMangaIds estava
passado ao awaitAsList(), que nao aceita argumento; no
SQLDelight o mapper vai na chamada da consulta, como
ja faz a consulta de generos de anime no mesmo arquivo.
A correcao move o mapper pra consulta e tipa o mapa
de categorias explicitamente. Varredura nos pacotes
226-236: so o 233 tinha awaitAsList com mapper, nenhum
outro caso. Conta por ultimo; sem migracao, sem apagar
dado e sem mudanca visivel pra quem instala.
"""


def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 236" not in texto_changelog:
        print(
            "Pacote 237 aguardando: o pacote 236 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 236."
        )
        return 1

    arquivos = {}
    for caminho, pares in EDICOES.items():
        texto = ler(caminho)
        for antigo, novo in pares:
            if antigo not in texto and novo in texto:
                continue
            if texto.count(antigo) != 1:
                print(
                    "Pacote 237 abortado: ancora nao unica "
                    "em " + caminho
                )
                return 1
            texto = texto.replace(antigo, novo, 1)
        arquivos[caminho] = texto

    if "## INKVERSE pacote 237" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 237 aplicado: correcao dos 19 erros de "
        "compilacao do Montar; conta por ultimo."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
