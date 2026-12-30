#!/usr/bin/env python3
# INKVERSE pacote 122 - arquitetura v19: contrato de historico de
# leitura (ReadHistoryEntry/ReadHistoryPolicy no feature:read +
# adaptador Chapter.toInkverseReadHistory no app), sem segunda base
# de dados e sem alterar o fluxo do leitor. Construido sobre o main
# com pacotes 11-121; nao desfaz nada. Conferido no main: Chapter
# (tachiyomi.domain.chapter.model) tem id/mangaId Long, name String,
# lastPageRead Int e read Boolean; ReadLibraryEntry aceita
# lastChapterId/lastPageNumber/canContinue como o teste usa; imports
# em ordem spotless; linhas Kotlin <=120 sem quebrar sintaxe (licao
# 113). Ajuste vs zip: o teste usava kotlin.test, que nao existe no
# catalogo - adaptado pra JUnit Jupiter, mesmos casos e valores.
# Secao do CHANGELOG no fim, padrao das etapas. Exige etapa 18
# aplicada antes. Rodar de novo nao duplica; arquivo diferente
# aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = 'docs/architecture/READ-HISTORY-INTEGRATION-STEP-19.md'
RH_REL = 'feature/read/src/main/kotlin/app/inkverse/feature/read/domain/ReadHistory.kt'
TEST_REL = 'feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadHistoryTest.kt'
MAP_REL = 'app/src/main/java/eu/kanade/tachiyomi/ui/reader/inkverse/ReadHistoryMapper.kt'

DOC = '# INKVERSE — Etapa 19: contrato de histórico de leitura\n\n## Entregue\n- `ReadHistoryEntry`: posição normalizada por obra/capítulo, página visível (base 1), instante opcional e estado de conclusão.\n- `ReadHistoryPolicy`: conversão do índice legado (base 0) para número de página visível e associação segura da última posição ao item da biblioteca.\n- `Chapter.toInkverseReadHistory`: adaptador da entidade persistida existente; ignora IDs inválidos e não inventa timestamp.\n- Testes unitários para normalização e associação por `contentId`.\n\n## Fonte de verdade e limites\nO leitor existente já grava `Chapter.lastPageRead` e `Chapter.read` através de `ReaderViewModel`/`UpdateChapter`. Esta etapa não cria uma segunda base de dados nem altera esse fluxo. O timestamp não existe na entidade `Chapter`; por isso o adaptador recebe-o opcionalmente e não o fabrica. Para mostrar a retomada na biblioteca, a camada de consulta ainda precisa obter o capítulo mais recentemente atualizado e fornecer o timestamp real, quando disponível.\n\n## Não incluído\n- Nenhuma nova tela ou botão de retomar foi conectado.\n- Nenhuma consulta de banco para descobrir o último capítulo foi adicionada.\n- Não foi afirmada compilação ou execução de testes nesta etapa.\n'
READ_HISTORY = 'package app.inkverse.feature.read.domain\n\n/** Last known position for a chapter, normalized for INKVERSE presentation. */\npublic data class ReadHistoryEntry(\n    val contentId: Long,\n    val chapterId: Long,\n    val chapterTitle: String,\n    /** One-based page number, matching the legacy reader\'s persisted lastPageRead + 1. */\n    val pageNumber: Int,\n    val lastReadAtMillis: Long?,\n    val completed: Boolean,\n) {\n    init {\n        require(contentId >= 0L) { "contentId must be non-negative" }\n        require(chapterId >= 0L) { "chapterId must be non-negative" }\n        require(pageNumber >= 1) { "pageNumber must be one-based" }\n    }\n}\n\n/** Converts the legacy reader\'s zero-based stored page index to a safe one-based page number. */\npublic object ReadHistoryPolicy {\n    public fun toVisiblePageNumber(storedPageIndex: Int): Int = storedPageIndex.coerceAtLeast(0) + 1\n\n    /** Attach the latest known reader position without changing chapter-count progress. */\n    public fun attachLatestPosition(\n        libraryEntry: ReadLibraryEntry,\n        history: ReadHistoryEntry?,\n    ): ReadLibraryEntry {\n        if (history == null || history.contentId != libraryEntry.contentId) return libraryEntry\n        return libraryEntry.copy(\n            lastReadAtMillis = history.lastReadAtMillis ?: libraryEntry.lastReadAtMillis,\n            lastChapterId = history.chapterId,\n            lastPageNumber = history.pageNumber,\n        )\n    }\n}\n'
TEST = 'package app.inkverse.feature.read.domain\n\nimport app.inkverse.feature.read.ReadContentType\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertFalse\nimport org.junit.jupiter.api.Assertions.assertTrue\nimport org.junit.jupiter.api.Test\n\nclass ReadHistoryTest {\n    @Test\n    fun `stored page index becomes one based`() {\n        assertEquals(1, ReadHistoryPolicy.toVisiblePageNumber(-4))\n        assertEquals(1, ReadHistoryPolicy.toVisiblePageNumber(0))\n        assertEquals(8, ReadHistoryPolicy.toVisiblePageNumber(7))\n    }\n\n    @Test\n    fun `latest history attaches only to matching content`() {\n        val library = ReadLibraryEntry(10, "Obra", ReadContentType.MANGA, 12, 3, 9, 100L, null, 0)\n        val history = ReadHistoryEntry(10, 99, "Capítulo 4", 6, 200L, false)\n        val updated = ReadHistoryPolicy.attachLatestPosition(library, history)\n        assertEquals(99L, updated.lastChapterId)\n        assertEquals(6, updated.lastPageNumber)\n        assertEquals(200L, updated.lastReadAtMillis)\n        assertTrue(updated.canContinue)\n        assertFalse(ReadHistoryPolicy.attachLatestPosition(library, history.copy(contentId = 11)).canContinue)\n    }\n}\n'
MAPPER = 'package eu.kanade.tachiyomi.ui.reader.inkverse\n\nimport app.inkverse.feature.read.domain.ReadHistoryEntry\nimport app.inkverse.feature.read.domain.ReadHistoryPolicy\nimport tachiyomi.domain.chapter.model.Chapter\n\n/** Adapts the existing persisted Chapter state to the INKVERSE history contract. */\nfun Chapter.toInkverseReadHistory(lastReadAtMillis: Long? = null): ReadHistoryEntry? {\n    if (id < 0L || mangaId < 0L) return null\n    return ReadHistoryEntry(\n        contentId = mangaId,\n        chapterId = id,\n        chapterTitle = name.ifBlank { "Capítulo" },\n        pageNumber = ReadHistoryPolicy.toVisiblePageNumber(lastPageRead),\n        lastReadAtMillis = lastReadAtMillis,\n        completed = read,\n    )\n}\n'
CHANGELOG = '\n## INKVERSE etapa 19 — contrato de histórico de leitura\n\n- Adicionados `ReadHistoryEntry` e `ReadHistoryPolicy`: página visível (base 1) a partir do índice legado e associação segura da última posição ao item da biblioteca.\n- Adaptador `Chapter.toInkverseReadHistory` sobre a entidade persistida existente, ignorando IDs inválidos e sem inventar timestamp.\n- Sem segunda base de dados, sem nova tela e sem alterar o fluxo do leitor; testes unitários de normalização e associação por obra.\n'

NOVOS = ((DOC_REL, DOC), (RH_REL, READ_HISTORY), (TEST_REL, TEST), (MAP_REL, MAPPER))


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 18" not in changelog:
        print("ABORTA: etapa 18 nao aplicada (pacote 121); nada foi escrito.")
        return 1
    if ler("docs/architecture/INKVERSE-MANGA-OVERVIEW-STEP-18.md") is None:
        print("ABORTA: doc da etapa 18 nao existe (pacote 121); nada foi escrito.")
        return 1

    pendentes = []
    for rel, conteudo in NOVOS:
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
        pendentes.append((rel, conteudo, atual))

    for rel, conteudo, atual in pendentes:
        if atual == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if "etapa 19" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 19)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 19)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
