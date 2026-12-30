#!/usr/bin/env python3
# INKVERSE pacote 181 - correcao do teste
# ReadLibraryTest "clamps counters and identifies
# continuation", que falhava no Build & Test com
# IllegalArgumentException (log de 2026-12-30).
# Causa: o teste monta uma obra com contadores fora
# da faixa (5 capitulos, 9 lidos, -1 nao lidos) pra
# conferir que safeReadChapters/safeUnreadChapters
# limitam os valores, mas o init de ReadLibraryEntry
# exigia readChapters/unreadChapters >= 0 e derrubava
# a construcao antes da limitacao. O comportamento
# certo e o do teste (contador limitado, sem quebrar
# com dado persistido fora da faixa), entao a
# correcao e no codigo: o init so exige
# totalChapters >= 0, e a limitacao continua nos
# safe*. O teste ganha a conferencia do lido
# limitado (5), alem do nao lido (0) que ja tinha.
# Construido sobre o main com 11-180 (o 180 ainda
# estava na raiz quando este pacote foi montado,
# porque o push da rodada dele foi recusado com
# "fetch first" - o workflow colado no meio andou o
# main; rodando os dois na mesma rodada, em ordem
# alfabetica, o 180 entra antes deste). Sem desfazer
# nada. Pacote nao altera .github/workflows/.
# Idempotente e de estado parcial: confere tudo
# antes de escrever; ancora repetida ou arquivo
# diferente aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()

BIBLIOTECA = "feature/read/src/main/kotlin/app/inkverse/feature/read/domain/ReadLibrary.kt"
TESTE = "feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadLibraryTest.kt"

SECAO = (
    "\n## INKVERSE pacote 181 — correção do teste da biblioteca\n"
    "\n"
    "- O Build & Test falhava num teste antigo da\n"
    "  arquitetura: `ReadLibraryTest` \"clamps counters\n"
    "  and identifies continuation\" caía com\n"
    "  `IllegalArgumentException`. O teste monta uma\n"
    "  obra com contadores fora da faixa (5 capítulos,\n"
    "  9 lidos, -1 não lidos) pra conferir a limitação\n"
    "  dos contadores, mas o `init` de\n"
    "  `ReadLibraryEntry` exigia lidos/não lidos\n"
    "  não negativos e derrubava a construção antes\n"
    "  da limitação.\n"
    "- Correção no código, mantendo o comportamento:\n"
    "  o `init` só exige `totalChapters >= 0`; lidos e\n"
    "  não lidos fora da faixa continuam limitados por\n"
    "  `safeReadChapters`/`safeUnreadChapters`, sem\n"
    "  quebrar com dado persistido fora da faixa. O\n"
    "  teste também passa a conferir o lido limitado.\n"
)

EDITS = {
    BIBLIOTECA: [
        (
            "        require(totalChapters >= 0 && readChapters >= 0 && unreadChapters >= 0)\n",
            "        // Read/unread counters may arrive out of range from persisted data;\n"
            "        // safeReadChapters/safeUnreadChapters clamp them instead of failing.\n"
            "        require(totalChapters >= 0)\n",
        ),
    ],
    TESTE: [
        (
            "        assertEquals(1f, entry.chapterProgress)\n"
            "        assertEquals(0, entry.safeUnreadChapters)\n",
            "        assertEquals(1f, entry.chapterProgress)\n"
            "        assertEquals(5, entry.safeReadChapters)\n"
            "        assertEquals(0, entry.safeUnreadChapters)\n",
        ),
    ],
}


def main() -> int:
    changelog = ROOT / "CHANGELOG.md"
    if not changelog.exists():
        print("CHANGELOG.md nao encontrado; abortando sem escrever.")
        return 1
    texto_changelog = changelog.read_text(encoding="utf-8")
    if "pacote 180" not in texto_changelog:
        print("Pacote 180 ainda nao aplicado; abortando sem escrever.")
        return 1

    # Conferir tudo antes de escrever qualquer coisa.
    planos = {}
    for rel, edicoes in EDITS.items():
        caminho = ROOT / rel
        if not caminho.exists():
            print(f"{rel} nao encontrado; abortando sem escrever.")
            return 1
        texto = caminho.read_text(encoding="utf-8")
        novo = texto
        for antigo, substituicao in edicoes:
            if substituicao in novo:
                continue
            if novo.count(antigo) != 1:
                print(f"Ancora nao unica em {rel}; abortando sem escrever.")
                return 1
            novo = novo.replace(antigo, substituicao)
        planos[rel] = novo

    for rel, novo in planos.items():
        (ROOT / rel).write_text(novo, encoding="utf-8")
        print(f"{rel}: ok")

    if "pacote 181" not in texto_changelog:
        with changelog.open("a", encoding="utf-8") as arquivo:
            arquivo.write(SECAO)
        print("CHANGELOG.md: secao do pacote 181 adicionada")
    else:
        print("CHANGELOG.md: secao do pacote 181 ja aplicada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
