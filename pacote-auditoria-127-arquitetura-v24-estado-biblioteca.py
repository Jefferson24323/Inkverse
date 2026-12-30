#!/usr/bin/env python3
# INKVERSE pacote 127 - arquitetura v24: estado confiavel da
# biblioteca (ReadLibraryStatus NOT_STARTED/IN_PROGRESS/COMPLETED/
# UNKNOWN derivado dos contadores persistidos e de pagina salva,
# progressPercent, hasSavedPage, filtros reutilizando o status).
# Construido sobre o main com pacotes 11-126; nao desfaz nada.
# Conferido no main: ancora do filtro e a formatacao real do main
# (IN_PROGRESS quebrado em duas linhas, diferente do snapshot do
# zip); teste ja importa assertTrue do JUnit Jupiter (sem
# kotlin.test). Linhas Kotlin novas <=120 sem quebrar sintaxe
# (licao 113; linhas longas do teste do zip quebradas). Secao do
# CHANGELOG no fim, padrao das etapas. Exige etapa 23 aplicada
# antes. Rodar de novo nao duplica; arquivo diferente aborta sem
# escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = 'docs/architecture/READ-LIBRARY-STATUS-STEP-24.md'

DOC = '# INKVERSE — Etapa 24: estado confiável da biblioteca\n\n## Objetivo\n\nConsolidar a regra de estado da obra na camada de domínio, sem criar outra fonte de progresso.\n\n## Alterações\n\n- Adicionado `ReadLibraryStatus`: `NOT_STARTED`, `IN_PROGRESS`, `COMPLETED` e `UNKNOWN`.\n- Um capítulo com página salva pode classificar a obra como `IN_PROGRESS`, mesmo que nenhum capítulo esteja marcado como concluído.\n- Obras sem total de capítulos e sem página salva ficam em `UNKNOWN`, evitando declarar que estão não iniciadas ou concluídas sem dados suficientes.\n- Filtros `IN_PROGRESS` e `COMPLETED` agora reutilizam o estado derivado.\n- Adicionado `progressPercent` para apresentação compacta, baseado somente nos contadores já existentes.\n- Adicionados testes para leitura parcial antes da conclusão do primeiro capítulo e para totais indisponíveis.\n\n## Limites\n\nO agregador `LibraryManga` não fornece capítulo atual nem página salva por capítulo. Portanto, esta etapa não inventa esses dados nem habilita retomada por obra quando o identificador do capítulo não está disponível. A integração visual detalhada permanece para uma etapa posterior.\n\n## Validação\n\nO ZIP foi verificado estruturalmente. A execução dos testes Gradle depende de ambiente com a distribuição Gradle configurada e acessível.\n'
EDITS = {'feature/read/src/main/kotlin/app/inkverse/feature/read/domain/ReadLibrary.kt': [('    public val canContinue: Boolean get() = lastChapterId != null && lastPageNumber > 0\n}\n\npublic enum class ReadLibraryFilter', '    /** Percentage rounded for compact UI labels; zero when chapter totals are unavailable. */\n    public val progressPercent: Int get() = (chapterProgress * 100f).toInt()\n\n    /** A saved page is evidence of an active reading session even before a chapter is marked read. */\n    public val hasSavedPage: Boolean get() = lastPageNumber > 0\n\n    public val canContinue: Boolean get() = lastChapterId != null && hasSavedPage\n\n    public val status: ReadLibraryStatus\n        get() = when {\n            totalChapters <= 0 ->\n                if (hasSavedPage) ReadLibraryStatus.IN_PROGRESS else ReadLibraryStatus.UNKNOWN\n            safeReadChapters >= totalChapters -> ReadLibraryStatus.COMPLETED\n            safeReadChapters > 0 || hasSavedPage -> ReadLibraryStatus.IN_PROGRESS\n            else -> ReadLibraryStatus.NOT_STARTED\n        }\n}\n\n/** Reading state derived only from persisted counters and a known saved page. */\npublic enum class ReadLibraryStatus { NOT_STARTED, IN_PROGRESS, COMPLETED, UNKNOWN }\n\npublic enum class ReadLibraryFilter', 1), ('                ReadLibraryFilter.IN_PROGRESS ->\n                    entry.safeReadChapters > 0 && entry.safeReadChapters < entry.totalChapters\n                ReadLibraryFilter.UNREAD -> entry.safeUnreadChapters > 0 || entry.safeReadChapters == 0\n                ReadLibraryFilter.COMPLETED -> entry.totalChapters > 0 && entry.safeReadChapters >= entry.totalChapters', '                ReadLibraryFilter.IN_PROGRESS -> entry.status == ReadLibraryStatus.IN_PROGRESS\n                ReadLibraryFilter.UNREAD ->\n                    entry.status == ReadLibraryStatus.NOT_STARTED || entry.safeUnreadChapters > 0\n                ReadLibraryFilter.COMPLETED -> entry.status == ReadLibraryStatus.COMPLETED', 1)], 'feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadLibraryTest.kt': [('        assertEquals(listOf(2L), ReadLibraryPolicy.filter(entries, ReadLibraryFilter.COMPLETED).map { it.contentId })\n    }\n\n    @Test fun `sorts by recent title unread and progress`() {', '        assertEquals(listOf(2L), ReadLibraryPolicy.filter(entries, ReadLibraryFilter.COMPLETED).map { it.contentId })\n    }\n\n    @Test fun `saved page marks an entry in progress before first chapter is completed`() {\n        val active = ReadLibraryEntry(9, "Delta", ReadContentType.MANGA, 12, 0, 12, 300, null, 4)\n        val noTotals = ReadLibraryEntry(10, "Epsilon", ReadContentType.COMIC, 0, 0, 0, null, null, 2)\n\n        assertEquals(ReadLibraryStatus.IN_PROGRESS, active.status)\n        assertEquals(0, active.progressPercent)\n        assertTrue(active.hasSavedPage)\n        assertEquals(ReadLibraryStatus.IN_PROGRESS, noTotals.status)\n        assertEquals(\n            ReadLibraryStatus.UNKNOWN,\n            ReadLibraryEntry(11, "Zeta", ReadContentType.MANHWA, 0, 0, 0, null, null, 0).status,\n        )\n        assertEquals(\n            listOf(1L, 9L),\n            ReadLibraryPolicy.filter(entries + active, ReadLibraryFilter.IN_PROGRESS).map { it.contentId },\n        )\n    }\n\n    @Test fun `sorts by recent title unread and progress`() {', 1)]}
CHANGELOG = '\n## INKVERSE etapa 24 — estado confiável da biblioteca\n\n- Estado de leitura da biblioteca consolidado em `ReadLibraryStatus` (não iniciada, em andamento, concluída e desconhecida), derivado só dos contadores persistidos e de página salva conhecida.\n- Página salva indica leitura em andamento mesmo antes de um capítulo ser marcado como lido; sem total de capítulos e sem página salva, o estado é desconhecido em vez de inventado.\n- Filtros da biblioteca reutilizam o estado derivado; adicionados percentual inteiro de progresso e testes de leitura parcial e de totais indisponíveis.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 23" not in changelog:
        print("ABORTA: etapa 23 nao aplicada (pacote 126); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-HISTORY-INTEGRATION-STEP-23.md") is None:
        print("ABORTA: doc da etapa 23 nao existe (pacote 126); nada foi escrito.")
        return 1

    doc_atual = ler(DOC_REL)
    if doc_atual is not None and doc_atual != DOC:
        print(f"ABORTA: {DOC_REL} ja existe e esta diferente; nada foi escrito.")
        return 1

    novos = {}
    for rel, trocas in EDITS.items():
        atual = ler(rel)
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        texto = atual
        for velho, novo, qtd in trocas:
            if novo in texto:
                if texto.count(novo) != qtd or velho in texto:
                    print(f"ABORTA: {rel} em estado inesperado; nada foi escrito.")
                    return 1
            elif texto.count(velho) == qtd:
                texto = texto.replace(velho, novo)
            else:
                print(f"ABORTA: ancora em {rel} nao confere ({texto.count(velho)}x); nada foi escrito.")
                return 1
        if texto != atual:
            novos[rel] = texto

    if doc_atual == DOC:
        print(f"ja aplicado: {DOC_REL}")
    else:
        p = ROOT / DOC_REL
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(DOC, encoding="utf-8")
        print(f"criado: {DOC_REL}")
    for rel in EDITS:
        if rel in novos:
            (ROOT / rel).write_text(novos[rel], encoding="utf-8")
            print(f"atualizado: {rel}")
        else:
            print(f"ja aplicado: {rel}")
    if "etapa 24" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 24)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 24)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
