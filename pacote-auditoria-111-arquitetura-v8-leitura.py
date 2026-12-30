#!/usr/bin/env python3
# INKVERSE pacote 111 - arquitetura v8: base da experiencia de leitura.
# Contratos de layout/direcao, ReadProgressSnapshot e
# ReadProgressPolicy (progresso/conclusao 90%), puros, com testes
# unitarios. Nao altera ReaderActivity, viewers nem persistencia.
# Construido sobre o main com pacotes 11-110; nao desfaz nada.
# O teste do zip v8 ja vem em JUnit Jupiter (sem kotlin.test),
# entao entra verbatim; feature/read ganha a dependencia de teste
# que ja vinha no zip. A secao do CHANGELOG entra limpa depois da
# secao v7 aplicada pelo pacote 110.
# Rodar de novo nao duplica. Arquivo existente e diferente aborta
# sem sobrescrever (confere tudo antes de escrever).
import pathlib
import sys

ROOT = pathlib.Path.cwd()


DOC = '# INKVERSE — etapa 8: base da experiência de leitura\n\n## O que foi adicionado\n\n- Contratos de layout (`PAGED` e `CONTINUOUS`) e direção de leitura (`LEFT_TO_RIGHT`, `RIGHT_TO_LEFT`, `VERTICAL`).\n- `ReadProgressSnapshot`, um registro imutável de conteúdo, capítulo, página e duração da sessão.\n- `ReadProgressPolicy`, com normalização de índice, cálculo de progresso e regra de conclusão de 90%.\n- Testes unitários para limites de páginas, progresso, conclusão e sanitização dos dados.\n\n## Limites desta etapa\n\nEsta etapa adiciona regras puras no módulo `feature:read`. Ela não altera o `ReaderActivity`, os viewers existentes, os repositórios SQLDelight ou a persistência real do histórico. Os enums ainda não estão ligados aos controles de interface nem às preferências existentes. A integração deverá ser feita por um adaptador no módulo `app`, preservando os leitores paginado e vertical já existentes.\n\n## Validação\n\nOs arquivos foram revisados e o ZIP foi verificado estruturalmente. Os testes e a compilação Gradle não foram executados neste ambiente.\n'

PROGRESSO = 'package app.inkverse.feature.read.domain\n\n/** Stable reading preferences exposed by the INKVERSE reading feature. */\npublic enum class ReadLayout {\n    PAGED,\n    CONTINUOUS,\n}\n\n/** Reading direction is independent from the content source and viewer implementation. */\npublic enum class ReadDirection {\n    LEFT_TO_RIGHT,\n    RIGHT_TO_LEFT,\n    VERTICAL,\n}\n\n/** Immutable progress captured by a reader session. Page indexes are zero-based. */\npublic data class ReadProgressSnapshot(\n    val contentId: Long,\n    val chapterId: Long,\n    val currentPageIndex: Int,\n    val totalPages: Int,\n    val elapsedReadMillis: Long,\n) {\n    init {\n        require(contentId >= 0L) { "contentId must be non-negative" }\n        require(chapterId >= 0L) { "chapterId must be non-negative" }\n        require(totalPages >= 0) { "totalPages must be non-negative" }\n    }\n\n    public val safePageIndex: Int\n        get() = ReadProgressPolicy.normalizePageIndex(currentPageIndex, totalPages)\n\n    public val progress: Float\n        get() = ReadProgressPolicy.progress(safePageIndex, totalPages)\n\n    public val safeElapsedReadMillis: Long\n        get() = elapsedReadMillis.coerceAtLeast(0L)\n}\n\n/** Pure rules shared by reader UI, persistence adapters, and tests. */\npublic object ReadProgressPolicy {\n    /** Returns a valid zero-based page index, or zero when the chapter has no pages. */\n    public fun normalizePageIndex(pageIndex: Int, totalPages: Int): Int {\n        if (totalPages <= 0) return 0\n        return pageIndex.coerceIn(0, totalPages - 1)\n    }\n\n    /** Progress is based on the number of pages reached, in the inclusive range 0f..1f. */\n    public fun progress(pageIndex: Int, totalPages: Int): Float {\n        if (totalPages <= 0) return 0f\n        val reachedPages = normalizePageIndex(pageIndex, totalPages) + 1\n        return (reachedPages.toFloat() / totalPages).coerceIn(0f, 1f)\n    }\n\n    /** Avoids treating an empty chapter as completed. */\n    public fun isChapterComplete(pageIndex: Int, totalPages: Int): Boolean =\n        totalPages > 0 && progress(pageIndex, totalPages) >= COMPLETION_THRESHOLD\n\n    public const val COMPLETION_THRESHOLD: Float = 0.9f\n}\n'

TESTE = 'package app.inkverse.feature.read.domain\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertFalse\nimport org.junit.jupiter.api.Assertions.assertTrue\nimport org.junit.jupiter.api.Test\n\nclass ReadProgressTest {\n    @Test\n    fun `normalizes page index to chapter bounds`() {\n        assertEquals(0, ReadProgressPolicy.normalizePageIndex(-4, 12))\n        assertEquals(11, ReadProgressPolicy.normalizePageIndex(99, 12))\n        assertEquals(0, ReadProgressPolicy.normalizePageIndex(3, 0))\n    }\n\n    @Test\n    fun `calculates progress using reached pages`() {\n        assertEquals(0.1f, ReadProgressPolicy.progress(0, 10))\n        assertEquals(1f, ReadProgressPolicy.progress(9, 10))\n        assertEquals(0f, ReadProgressPolicy.progress(0, 0))\n    }\n\n    @Test\n    fun `completion threshold is ninety percent and empty chapter is not complete`() {\n        assertFalse(ReadProgressPolicy.isChapterComplete(7, 10))\n        assertTrue(ReadProgressPolicy.isChapterComplete(8, 10))\n        assertFalse(ReadProgressPolicy.isChapterComplete(0, 0))\n    }\n\n    @Test\n    fun `snapshot clamps page and elapsed time`() {\n        val snapshot = ReadProgressSnapshot(\n            contentId = 7,\n            chapterId = 42,\n            currentPageIndex = 50,\n            totalPages = 20,\n            elapsedReadMillis = -100,\n        )\n\n        assertEquals(19, snapshot.safePageIndex)\n        assertEquals(1f, snapshot.progress)\n        assertEquals(0L, snapshot.safeElapsedReadMillis)\n    }\n}\n'

CHANGELOG = '\n## Etapa 8 — experiência de leitura\n\n- Adicionados contratos de layout e direção de leitura ao módulo `feature:read`.\n- Adicionada política pura para normalização de página, progresso e conclusão de capítulo.\n- Adicionados testes unitários para as regras de progresso.\n- Leitor legado e persistência existentes permanecem inalterados; integração com UI e banco fica para etapa posterior.\n'

NOVOS = {
    "docs/architecture/READING-EXPERIENCE-STEP-8.md": DOC,
    "feature/read/src/main/kotlin/app/inkverse/feature/read/domain/ReadProgress.kt": PROGRESSO,
    "feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadProgressTest.kt": TESTE,
}

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None

def main():
    # 1. Conferir tudo antes de escrever qualquer coisa.
    for rel, conteudo in NOVOS.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1

    gradle_rel = "feature/read/build.gradle.kts"
    gradle = ler(gradle_rel)
    if gradle is None:
        print(f"ABORTA: {gradle_rel} nao encontrado; nada foi escrito.")
        return 1
    ancora_gradle = "dependencies {\n    implementation(projects.core.common)\n}\n"
    if "testImplementation(libs.bundles.test)" not in gradle:
        if gradle.count(ancora_gradle) != 1:
            print("ABORTA: ancora do feature/read/build.gradle.kts nao e unica; nada foi escrito.")
            return 1

    changelog = ler("CHANGELOG.md")
    if changelog is None:
        print("ABORTA: CHANGELOG.md nao encontrado; nada foi escrito.")
        return 1
    if "## Etapa 8" not in changelog:
        if "## INKVERSE architecture v7" not in changelog:
            print("ABORTA: secao v7 nao esta no CHANGELOG (pacote 110 ainda nao aplicou); nada foi escrito.")
            return 1

    # 2. Escrever.
    for rel, conteudo in NOVOS.items():
        p = ROOT / rel
        if p.exists():
            print(f"ja aplicado: {rel}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")

    if "testImplementation(libs.bundles.test)" in gradle:
        print(f"ja aplicado: {gradle_rel}")
    else:
        novo = gradle.replace(
            ancora_gradle,
            "dependencies {\n"
            + "    implementation(projects.core.common)\n"
            + "\n"
            + "    testImplementation(libs.bundles.test)\n"
            + "    testRuntimeOnly(libs.junit.platform.launcher)\n"
            + "}\n",
            1,
        )
        (ROOT / gradle_rel).write_text(novo, encoding="utf-8")
        print(f"editado: {gradle_rel}")

    if "## Etapa 8" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(
            changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8"
        )
        print("editado: CHANGELOG.md")

    print("Pacote 111 aplicado.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
