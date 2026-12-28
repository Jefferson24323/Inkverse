#!/usr/bin/env python3
# INKVERSE - auditoria 20c: correcao de compilacao do pacote 20.
# A consulta getAnimeLibrary usa EXISTS(...) pra saber se o anime
# esta em progresso, e o SQLDelight entrega esse valor ja como
# Boolean (verdadeiro/falso). O pacote 20 comparava com numero
# (emProgresso == 1L) e o compilador parou com "Operator '=='
# cannot be applied to 'Boolean' and 'Long'" no AnimeBanco.kt.
# Este pacote roda sozinho sobre o main atual (20+20b ja
# aplicados) e troca a comparacao pelo valor direto.
# Idempotente e de estado parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
BANCO = (
    RAIZ
    / "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBanco.kt"
)

QUEBRADO = "                emProgresso = emProgresso == 1L,"
CORRETO = "                emProgresso = emProgresso,"


def main() -> int:
    if not BANCO.exists():
        print("erro: AnimeBanco.kt nao encontrado", file=sys.stderr)
        return 1
    texto = BANCO.read_text(encoding="utf-8")
    if QUEBRADO in texto:
        texto = texto.replace(QUEBRADO, CORRETO)
        BANCO.write_text(texto, encoding="utf-8")
        print("corrigido: emProgresso Boolean direto")
    elif CORRETO in texto:
        print("ja aplicado: emProgresso Boolean direto")
    else:
        print(
            "aviso: trecho nao encontrado (pacote 20 nao rodou?)",
            file=sys.stderr,
        )
    print("pacote 20c ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
