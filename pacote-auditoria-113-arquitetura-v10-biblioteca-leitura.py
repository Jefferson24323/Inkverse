#!/usr/bin/env python3
# INKVERSE pacote 113 - arquitetura v10: dominio da biblioteca
# de leitura. ReadLibraryEntry (snapshot imutavel), filtros e
# ordenacoes puros no feature:read, com testes; ainda nao ligado
# ao LibraryViewModel, SQLDelight ou Compose, sem schema novo.
# Construido sobre o main com pacotes 11-112; nao desfaz nada.
# Ajuste vs zip v10: linhas acima de 120 colunas quebradas
# (max_line_length do .editorconfig); teste ja vinha em JUnit
# Jupiter, sem adaptacao. Exige a etapa 9 aplicada antes.
# Rodar de novo nao duplica. Arquivo existente e diferente
# aborta sem sobrescrever (confere tudo antes de escrever).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

DOC = '# INKVERSE — Etapa 10: domínio da biblioteca de leitura\n\n## Entregue\n- Snapshot imutável `ReadLibraryEntry` para representar um título salvo.\n- Progresso agregado por capítulos, contadores normalizados e indicador de retomada.\n- Filtros puros: todos, em andamento, não lidos e concluídos.\n- Ordenação determinística: leitura recente, título, mais não lidos e maior progresso.\n- Testes unitários cobrindo filtros, ordenações, limites e retomada.\n\n## Limites desta etapa\nOs contratos foram adicionados ao módulo `feature:read`, mas ainda não foram ligados ao `LibraryViewModel`, às consultas SQLDelight nem à interface Compose. O campo `lastPageNumber` representa a página salva pelo leitor legado (base 1). Não há mudança de schema nem migração de banco.\n\n## Próxima integração\nCriar um adaptador de `LibraryViewModel` para mapear os dados reais de `libraryView` e `chapter` em `ReadLibraryEntry`, preservando categorias, filtros existentes e o suporte a anime em separado.\n\n## Validação\nOs testes foram escritos, mas não executados neste ambiente. É necessário executar a suíte Gradle do módulo `feature:read` e a compilação do projeto no ambiente Android/Gradle configurado.\n'

BIBLIOTECA = 'package app.inkverse.feature.read.domain\n\nimport app.inkverse.feature.read.ReadContentType\n\n/** A presentation-independent snapshot of one item saved in the reading library. */\npublic data class ReadLibraryEntry(\n    val contentId: Long,\n    val title: String,\n    val contentType: ReadContentType,\n    val totalChapters: Int,\n    val readChapters: Int,\n    val unreadChapters: Int,\n    val lastReadAtMillis: Long?,\n    val lastChapterId: Long?,\n    val lastPageNumber: Int,\n) {\n    init {\n        require(contentId >= 0L) { "contentId must be non-negative" }\n        require(title.isNotBlank()) { "title must not be blank" }\n        require(totalChapters >= 0 && readChapters >= 0 && unreadChapters >= 0)\n        require(lastChapterId == null || lastChapterId >= 0L)\n    }\n\n    public val safeReadChapters: Int get() = readChapters.coerceIn(0, totalChapters)\n    public val safeUnreadChapters: Int get() = unreadChapters.coerceIn(0, totalChapters)\n    public val chapterProgress: Float\n        get() = if (totalChapters == 0) 0f else (safeReadChapters.toFloat() / totalChapters).coerceIn(0f, 1f)\n    public val canContinue: Boolean get() = lastChapterId != null && lastPageNumber > 0\n}\n\npublic enum class ReadLibraryFilter { ALL, IN_PROGRESS, UNREAD, COMPLETED }\npublic enum class ReadLibrarySort { RECENTLY_READ, TITLE, MOST_UNREAD, MOST_PROGRESS }\n\n/** Deterministic library filtering and ordering; data access remains in the repository layer. */\npublic object ReadLibraryPolicy {\n    public fun filter(entries: List<ReadLibraryEntry>, filter: ReadLibraryFilter): List<ReadLibraryEntry> =\n        entries.filter { entry ->\n            when (filter) {\n                ReadLibraryFilter.ALL -> true\n                ReadLibraryFilter.IN_PROGRESS ->\n                    entry.safeReadChapters > 0 && entry.safeReadChapters < entry.totalChapters\n                ReadLibraryFilter.UNREAD -> entry.safeUnreadChapters > 0 || entry.safeReadChapters == 0\n                ReadLibraryFilter.COMPLETED -> entry.totalChapters > 0 && entry.safeReadChapters >= entry.totalChapters\n            }\n        }\n\n    public fun sort(entries: List<ReadLibraryEntry>, sort: ReadLibrarySort): List<ReadLibraryEntry> =\n        when (sort) {\n            ReadLibrarySort.RECENTLY_READ -> entries.sortedWith(\n                compareByDescending<ReadLibraryEntry> { it.lastReadAtMillis ?: Long.MIN_VALUE }\n                    .thenBy { it.title.lowercase() },\n            )\n            ReadLibrarySort.TITLE -> entries.sortedBy { it.title.lowercase() }\n            ReadLibrarySort.MOST_UNREAD -> entries.sortedWith(\n                compareByDescending<ReadLibraryEntry> { it.safeUnreadChapters }.thenBy { it.title.lowercase() },\n            )\n            ReadLibrarySort.MOST_PROGRESS -> entries.sortedWith(\n                compareByDescending<ReadLibraryEntry> { it.chapterProgress }.thenBy { it.title.lowercase() },\n            )\n        }\n}\n'

TESTE = 'package app.inkverse.feature.read.domain\n\nimport app.inkverse.feature.read.ReadContentType\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertFalse\nimport org.junit.jupiter.api.Assertions.assertTrue\nimport org.junit.jupiter.api.Test\n\nclass ReadLibraryTest {\n    private val entries = listOf(\n        ReadLibraryEntry(1, "Alpha", ReadContentType.MANGA, 10, 5, 5, 100, 11, 3),\n        ReadLibraryEntry(2, "Beta", ReadContentType.MANHWA, 8, 8, 0, 200, 22, 12),\n        ReadLibraryEntry(3, "Gamma", ReadContentType.COMIC, 6, 0, 6, null, null, 0),\n    )\n\n    @Test fun `filters in progress unread and completed`() {\n        assertEquals(listOf(1L), ReadLibraryPolicy.filter(entries, ReadLibraryFilter.IN_PROGRESS).map { it.contentId })\n        assertEquals(listOf(1L, 3L), ReadLibraryPolicy.filter(entries, ReadLibraryFilter.UNREAD).map { it.contentId })\n        assertEquals(listOf(2L), ReadLibraryPolicy.filter(entries, ReadLibraryFilter.COMPLETED).map { it.contentId })\n    }\n\n    @Test fun `sorts by recent title unread and progress`() {\n        assertEquals(\n            listOf(2L, 1L, 3L),\n            ReadLibraryPolicy.sort(entries, ReadLibrarySort.RECENTLY_READ).map { it.contentId })\n        )\n        assertEquals(listOf(1L, 2L, 3L), ReadLibraryPolicy.sort(entries, ReadLibrarySort.TITLE).map { it.contentId })\n        assertEquals(\n            listOf(3L, 1L, 2L),\n            ReadLibraryPolicy.sort(entries, ReadLibrarySort.MOST_UNREAD).map { it.contentId })\n        )\n        assertEquals(\n            listOf(2L, 1L, 3L),\n            ReadLibraryPolicy.sort(entries, ReadLibrarySort.MOST_PROGRESS).map { it.contentId })\n        )\n    }\n\n    @Test fun `clamps counters and identifies continuation`() {\n        val entry = ReadLibraryEntry(4, "Delta", ReadContentType.MANHUA, 5, 9, -1, null, 40, 2)\n        assertEquals(1f, entry.chapterProgress)\n        assertEquals(0, entry.safeUnreadChapters)\n        assertTrue(entry.canContinue)\n        assertFalse(entries.last().canContinue)\n    }\n}\n'

CHANGELOG = '\n## INKVERSE etapa 10 — domínio da biblioteca de leitura\n\n- Adicionado `ReadLibraryEntry`, snapshot imutável de um título salvo, com progresso agregado por capítulos e indicador de retomada.\n- Filtros puros (todos, em andamento, não lidos, concluídos) e ordenação determinística no módulo `feature:read`, com testes unitários.\n- Ainda não ligado ao `LibraryViewModel`, às consultas SQLDelight nem à interface; sem mudança de schema nem migração.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    # 1. Conferir tudo antes de escrever qualquer coisa.
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 9" not in changelog:
        print("ABORTA: etapa 9 nao aplicada (pacote 112); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-PROGRESS-STEP-9.md") is None:
        print("ABORTA: doc da etapa 9 nao existe (pacote 112); nada foi escrito.")
        return 1

    novos = [
        ("docs/architecture/READ-LIBRARY-STEP-10.md", DOC),
        ("feature/read/src/main/kotlin/app/inkverse/feature/read/domain/ReadLibrary.kt", BIBLIOTECA),
        ("feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadLibraryTest.kt", TESTE),
    ]
    for rel, conteudo in novos:
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1

    # 2. Escrever.
    for rel, conteudo in novos:
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")

    if "etapa 10" in changelog:
        print("ja aplicado: secao etapa 10 no CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(
            changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8"
        )
        print("editado: CHANGELOG.md (secao etapa 10)")

    print("Pacote 113 aplicado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
