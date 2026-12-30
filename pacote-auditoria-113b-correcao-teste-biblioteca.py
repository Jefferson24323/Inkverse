#!/usr/bin/env python3
# Pacote 113b - correcao do teste da biblioteca de leitura (arquitetura v10).
#
# O Aplicar pacote do 113 deu vermelho no spotless:
#   :feature:read:spotlessKotlinApply FAILED
#   ReadLibraryTest.kt:L26 ktlint Expecting an element
# Causa: ao quebrar as linhas >120 do teste, os tres assertEquals de
# ordenacao ficaram com o segundo argumento terminando em lambda e o
# ")" a mais sozinho na linha seguinte (fechamento duplicado do
# assertEquals). Correcao: remover a linha do ")" excedente.
# Mesmos casos e valores; nada mais muda. Roda depois do 113 (ordem
# alfabetica) e nao apaga nem altera o 113.
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TESTE_REL = "feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadLibraryTest.kt"

QUEBRADOS = [
    (
        "            ReadLibraryPolicy.sort(entries, ReadLibrarySort.RECENTLY_READ).map { it.contentId })\n"
        "        )\n",
        "            ReadLibraryPolicy.sort(entries, ReadLibrarySort.RECENTLY_READ).map { it.contentId })\n",
    ),
    (
        "            ReadLibraryPolicy.sort(entries, ReadLibrarySort.MOST_UNREAD).map { it.contentId })\n"
        "        )\n",
        "            ReadLibraryPolicy.sort(entries, ReadLibrarySort.MOST_UNREAD).map { it.contentId })\n",
    ),
    (
        "            ReadLibraryPolicy.sort(entries, ReadLibrarySort.MOST_PROGRESS).map { it.contentId })\n"
        "        )\n",
        "            ReadLibraryPolicy.sort(entries, ReadLibrarySort.MOST_PROGRESS).map { it.contentId })\n",
    ),
]


def main():
    p = ROOT / TESTE_REL
    if not p.exists():
        print("ABORTA: ReadLibraryTest.kt nao existe (pacote 113 nao rodou); nada foi escrito.")
        return 1
    texto = p.read_text(encoding="utf-8")

    pendentes = [(q, c) for q, c in QUEBRADOS if q in texto]
    ja_corrigidos = [c for q, c in QUEBRADOS if c in texto and q not in texto]
    if not pendentes and len(ja_corrigidos) == len(QUEBRADOS):
        print("ja aplicado: teste da biblioteca ja corrigido.")
        return 0
    if len(pendentes) + len(ja_corrigidos) != len(QUEBRADOS):
        print("ABORTA: ReadLibraryTest.kt diferente do esperado (nem quebrado nem corrigido); nada foi escrito.")
        return 1
    for quebrado, corrigido in pendentes:
        if texto.count(quebrado) != 1:
            print("ABORTA: trecho quebrado nao e unico; nada foi escrito.")
            return 1
        texto = texto.replace(quebrado, corrigido)
    if any(len(linha) > 120 for linha in texto.splitlines()):
        print("ABORTA: linha acima de 120 colunas apos a correcao; nada foi escrito.")
        return 1
    p.write_text(texto, encoding="utf-8")
    print(f"corrigido: {TESTE_REL} ({len(pendentes)} assertEquals)")
    print("Pacote 113b aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
