#!/usr/bin/env python3
# INKVERSE - auditoria 60b: correcao do erro de
# compilacao depois do pacote 57 (log do Jefferson
# 2026-12-29 02:03, Build & Test
# :app:compileDebugKotlin FAILED, um erro so):
# AnimeBanco.kt:389:32 Unsafe call on receiver of
# nullable type 'Double?'.
# Causa: o pacote 57 (trackers) le o progresso com
# COALESCE(MAX(episode_number), 0), mas pro SQLDelight
# o MAX de uma coluna REAL continua podendo ser nulo
# (Double?), entao maior.toInt() nao compila. Correcao:
# valor padrao 0.0 quando vier nulo - sem episodio
# visto, o progresso mandado pro tracker e 0. Sem !!
# cego, que derrubaria o app nesse caso.
# Varredura dos arquivos tocados pelos pacotes 57-60
# (AnimeBanco, AnimeMonitoramento, AnimeTrackers,
# anime.sq, AnimeSourceScreen e PlayerActivity): era
# o unico agregado SQL e o unico nullable sem protecao
# desse tipo; o log tambem so tinha esse um erro.
# Nome ordena depois de 58b/59/60: pode subir junto
# com eles, sem apagar o que estiver na raiz.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVO = RAIZ / (
    "app/src/main/java/eu/kanade/tachiyomi/"
    "ui/browse/anime/AnimeBanco.kt"
)

ANTES = (
    "            val progresso = queries\n"
    "                .getAnimeSeenProgress(animeId) { maior, total ->\n"
    "                    maxOf(maior.toInt(), total.toInt())\n"
    "                }\n"
    "                .awaitAsOne()\n"
)
DEPOIS = (
    "            // MAX(...) pode vir nulo pro SQLDelight mesmo\n"
    "            // com COALESCE; sem episodio visto, progresso 0.\n"
    "            val progresso = queries\n"
    "                .getAnimeSeenProgress(animeId) { maior, total ->\n"
    "                    maxOf((maior ?: 0.0).toInt(), total.toInt())\n"
    "                }\n"
    "                .awaitAsOne()\n"
)
MARCA = "(maior ?: 0.0).toInt()"


def main() -> int:
    if not ARQUIVO.exists():
        print("erro: AnimeBanco.kt nao encontrado", file=sys.stderr)
        return 1
    texto = ARQUIVO.read_text(encoding="utf-8")

    if MARCA in texto:
        print("ja aplicado: progresso do tracker com padrao 0")
    elif ANTES in texto:
        texto = texto.replace(ANTES, DEPOIS, 1)
        ARQUIVO.write_text(texto, encoding="utf-8")
        print("aplicado: progresso do tracker com padrao 0")
    else:
        print(
            "erro: trecho do progresso do tracker nao encontrado",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
