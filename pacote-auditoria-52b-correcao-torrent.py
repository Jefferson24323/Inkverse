#!/usr/bin/env python3
# INKVERSE - auditoria 52b: correcao do erro de compilacao
# depois do pacote 52 (log dele 2026-12-28 22:58, Montar
# INKVERSE :core:common:compileReleaseKotlin, um erro so):
# TorrentServerApi.kt:139 Argument type mismatch: actual
# type is 'List<String>', but 'String!' was expected.
# Causa: o pacote 48 (trackers extras do TorrServer) passou
# a lista de trackers direto pra addTrackers, mas a API do
# TorrServer espera uma String so - os trackers padrao ja
# sao juntados com joinToString(",\n") no fim do arquivo.
# Correcao: juntar os extras do mesmo jeito antes de passar.
# Varredura 46-52: era o unico lugar assim (as outras
# .lines() viram contagem, filtro de legenda ja com
# joinToString, ou lista usada como lista).
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
ARQUIVO = RAIZ / (
    "core/common/src/main/kotlin/eu/kanade/tachiyomi/"
    "torrentServer/TorrentServerApi.kt"
)

ANTES = "                        torrServer.TorrServer.addTrackers(extras)\n"
DEPOIS = (
    "                        torrServer.TorrServer.addTrackers(\n"
    "                            extras.joinToString(\",\\n\"),\n"
    "                        )\n"
)


def main() -> int:
    if not ARQUIVO.exists():
        print("erro: TorrentServerApi.kt nao encontrado", file=sys.stderr)
        return 1
    texto = ARQUIVO.read_text(encoding="utf-8")

    if DEPOIS in texto:
        print("ja aplicado: trackers extras como String")
    elif ANTES in texto:
        texto = texto.replace(ANTES, DEPOIS, 1)
        ARQUIVO.write_text(texto, encoding="utf-8")
        print("aplicado: trackers extras como String")
    else:
        print("erro: trecho dos trackers extras nao encontrado",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
