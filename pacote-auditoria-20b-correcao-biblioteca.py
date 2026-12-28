#!/usr/bin/env python3
# INKVERSE - auditoria 20b: correcao do pacote 20.
# O pacote 20 gerava o texto de biblioteca vazia com quebra de
# linha literal e aspas sem escape dentro da string Kotlin, e o
# ktlint do spotlessApply parava com Expecting '"' na linha 325
# do AnimeBiblioteca.kt. Este pacote roda DEPOIS do 20 (ordem
# alfabetica) e conserta so esse trecho. NAO apague o pacote 20
# da raiz: suba este com ele ainda la. Idempotente e de estado
# parcialmente aplicado.
import pathlib
import sys

RAIZ = pathlib.Path.cwd()
BIBLIOTECA = (
    RAIZ
    / "app/src/main/java/eu/kanade/tachiyomi/ui/browse/anime/AnimeBiblioteca.kt"
)

QUEBRADO_1 = r'''"Nenhum anime salvo ainda.

Abra um anime numa fonte e " +
                            "toque em "Salvar na biblioteca" pra ele aparecer aqui."'''

CORRETO_1 = r'''"Nenhum anime salvo ainda.\n\nAbra um anime numa fonte e " +
                            "toque em \"Salvar na biblioteca\" pra ele aparecer aqui."'''

QUEBRADO_2 = r'''"Nenhum anime com esses filtros.

" +'''

CORRETO_2 = r'''"Nenhum anime com esses filtros.\n\n" +'''


def main() -> int:
    if not BIBLIOTECA.exists():
        print("erro: AnimeBiblioteca.kt nao encontrado", file=sys.stderr)
        return 1
    texto = BIBLIOTECA.read_text(encoding="utf-8")
    original = texto
    for quebrado, correto in ((QUEBRADO_1, CORRETO_1), (QUEBRADO_2, CORRETO_2)):
        if quebrado in texto:
            texto = texto.replace(quebrado, correto)
            print("corrigido: texto da biblioteca vazia")
        elif correto in texto:
            print("ja aplicado: texto da biblioteca vazia")
        else:
            print(
                "aviso: trecho nao encontrado (pacote 20 nao rodou?)",
                file=sys.stderr,
            )
    if texto != original:
        BIBLIOTECA.write_text(texto, encoding="utf-8")
    print("pacote 20b ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
