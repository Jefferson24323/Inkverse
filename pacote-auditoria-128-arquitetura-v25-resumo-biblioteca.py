#!/usr/bin/env python3
# INKVERSE pacote 128 - arquitetura v25: resumo da biblioteca
# (ReadLibraryOverview + Policy no dominio; cartoes de resumo com
# rolagem horizontal na categoria selecionada). Construido sobre o
# main com pacotes 11-127; nao desfaz nada. Conferido no main
# pos-117/120: o resumo reutiliza os entries ja memorizados com
# chave tamanho+hash do pacote 117 (overview memorizado sobre
# entries, sem remapear ~11 mil itens a cada recomposicao);
# imports em ordem spotless (horizontalScroll/Arrangement/
# rememberScrollState/Surface/ReadLibraryOverviewPolicy; zip trazia
# fora de ordem e Arrangement qualificado inline). Textos fixos em
# portugues (limite pacote 75). Linhas Kotlin novas <=120 sem
# quebrar sintaxe (licao 113). Secao do CHANGELOG no fim, padrao
# das etapas. Exige etapa 24 aplicada antes. Rodar de novo nao
# duplica; arquivo diferente aborta sem escrever (confere tudo
# antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = 'docs/architecture/READ-LIBRARY-OVERVIEW-STEP-25.md'

DOC = '# INKVERSE — Etapa 25: resumo da biblioteca\n\n## Objetivo\n\nApresentar indicadores agregados da biblioteca selecionada sem introduzir uma segunda fonte de dados.\n\n## Alterações\n\n- Adicionado `ReadLibraryOverview` na camada de domínio.\n- Criada `ReadLibraryOverviewPolicy` para contar obras, obras em andamento, obras concluídas, capítulos lidos e capítulos totais.\n- Adicionado percentual geral calculado pela razão entre capítulos lidos e total conhecido.\n- Quando o total de capítulos é zero, o percentual fica indisponível (`null`) em vez de exibir um zero enganoso.\n- A tela da biblioteca apresenta os indicadores em cartões compactos com rolagem horizontal, usando os itens da categoria atualmente selecionada.\n- Adicionado teste de agregação e do caso sem total de capítulos.\n\n## Limites\n\n- Os indicadores refletem a categoria selecionada, não necessariamente toda a biblioteca de todas as categorias.\n- O progresso geral é baseado em capítulos marcados como lidos; páginas parciais não são convertidas em frações de capítulo.\n- Obras sem total conhecido continuam incluídas na contagem de obras, mas não ampliam o denominador do percentual.\n\n## Validação\n\nO ZIP foi verificado estruturalmente. A compilação e os testes Gradle precisam ser executados em ambiente com a distribuição Gradle disponível.\n'
EDITS = {'app/src/main/java/eu/kanade/presentation/library/components/LibraryContent.kt': [('import androidx.compose.foundation.layout.Column\n', 'import androidx.compose.foundation.horizontalScroll\nimport androidx.compose.foundation.layout.Arrangement\nimport androidx.compose.foundation.layout.Column\n', 1), ('import androidx.compose.foundation.pager.rememberPagerState\nimport androidx.compose.material3.AlertDialog\n', 'import androidx.compose.foundation.pager.rememberPagerState\nimport androidx.compose.foundation.rememberScrollState\nimport androidx.compose.material3.AlertDialog\n', 1), ('import androidx.compose.material3.RadioButton\nimport androidx.compose.material3.Tab\n', 'import androidx.compose.material3.RadioButton\nimport androidx.compose.material3.Surface\nimport androidx.compose.material3.Tab\n', 1), ('import app.inkverse.feature.read.domain.ReadLibrarySection\n', 'import app.inkverse.feature.read.domain.ReadLibraryOverviewPolicy\nimport app.inkverse.feature.read.domain.ReadLibrarySection\n', 1), ("        // INKVERSE format filters are separate from the user's existing Mihon categories.\n        if (categories.isNotEmpty()) {\n            val currentCategory =\n                categories[pagerState.currentPage.coerceIn(0, categories.lastIndex)]\n            val currentCategoryItems = getItemsForCategory(currentCategory)\n            // getItemsForCategory devolve lista nova a cada chamada; chavear pelo\n            // conteudo evita remapear a biblioteca inteira a cada recomposicao.\n            val entries = remember(currentCategoryItems.size, currentCategoryItems.hashCode()) {\n                currentCategoryItems.map { it.libraryManga.toInkverseReadLibraryEntry() }\n            }\n            PrimaryScrollableTabRow(", '        // INKVERSE overview and format filters are scoped to the selected existing category.\n        if (categories.isNotEmpty()) {\n            val currentCategory =\n                categories[pagerState.currentPage.coerceIn(0, categories.lastIndex)]\n            val currentCategoryItems = getItemsForCategory(currentCategory)\n            // getItemsForCategory devolve lista nova a cada chamada; chavear pelo\n            // conteudo evita remapear a biblioteca inteira a cada recomposicao.\n            val entries = remember(currentCategoryItems.size, currentCategoryItems.hashCode()) {\n                currentCategoryItems.map { it.libraryManga.toInkverseReadLibraryEntry() }\n            }\n            // Resumo reutiliza os entries ja memorizados acima; textos fixos\n            // em portugues por enquanto (limite do pacote 75).\n            val overview = remember(entries) { ReadLibraryOverviewPolicy.summarize(entries) }\n            if (entries.isNotEmpty()) {\n                Row(\n                    modifier = Modifier\n                        .horizontalScroll(rememberScrollState())\n                        .padding(horizontal = 12.dp, vertical = 8.dp),\n                    horizontalArrangement = Arrangement.spacedBy(8.dp),\n                ) {\n                    listOf(\n                        "Obras" to overview.workCount.toString(),\n                        "Em andamento" to overview.inProgressCount.toString(),\n                        "Concluídas" to overview.completedCount.toString(),\n                        "Capítulos" to "${overview.readChapterCount}/${overview.totalChapterCount}",\n                        "Progresso geral" to (overview.progressPercent?.let { "$it%" } ?: "—"),\n                    ).forEach { (label, value) ->\n                        Surface(\n                            shape = MaterialTheme.shapes.medium,\n                            color = MaterialTheme.colorScheme.surfaceVariant,\n                        ) {\n                            Column(modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp)) {\n                                Text(text = value, style = MaterialTheme.typography.titleMedium)\n                                Text(\n                                    text = label,\n                                    style = MaterialTheme.typography.labelSmall,\n                                    color = MaterialTheme.colorScheme.onSurfaceVariant,\n                                )\n                            }\n                        }\n                    }\n                }\n            }\n            PrimaryScrollableTabRow(', 1)], 'feature/read/src/main/kotlin/app/inkverse/feature/read/domain/ReadLibrary.kt': [('            ReadLibrarySort.MOST_PROGRESS -> entries.sortedWith(\n                compareByDescending<ReadLibraryEntry> { it.chapterProgress }.thenBy { it.title.lowercase() },\n            )\n        }\n}\n', '            ReadLibrarySort.MOST_PROGRESS -> entries.sortedWith(\n                compareByDescending<ReadLibraryEntry> { it.chapterProgress }.thenBy { it.title.lowercase() },\n            )\n        }\n}\n\n/** Aggregate counters for the current library scope; unavailable chapter totals stay explicit. */\npublic data class ReadLibraryOverview(\n    val workCount: Int,\n    val inProgressCount: Int,\n    val completedCount: Int,\n    val readChapterCount: Int,\n    val totalChapterCount: Int,\n) {\n    public val progressPercent: Int?\n        get() = if (totalChapterCount <= 0) {\n            null\n        } else {\n            ((readChapterCount.toFloat() / totalChapterCount.toFloat()) * 100f).toInt().coerceIn(0, 100)\n        }\n}\n\npublic object ReadLibraryOverviewPolicy {\n    public fun summarize(entries: List<ReadLibraryEntry>): ReadLibraryOverview = ReadLibraryOverview(\n        workCount = entries.size,\n        inProgressCount = entries.count { it.status == ReadLibraryStatus.IN_PROGRESS },\n        completedCount = entries.count { it.status == ReadLibraryStatus.COMPLETED },\n        readChapterCount = entries.sumOf { it.safeReadChapters },\n        totalChapterCount = entries.sumOf { it.totalChapters },\n    )\n}\n', 1)], 'feature/read/src/test/kotlin/app/inkverse/feature/read/domain/ReadLibraryTest.kt': [('    @Test fun `clamps counters and identifies continuation`() {', '    @Test fun `overview summarizes works and chapter progress without inventing unknown totals`() {\n        val overview = ReadLibraryOverviewPolicy.summarize(entries)\n        assertEquals(3, overview.workCount)\n        assertEquals(1, overview.inProgressCount)\n        assertEquals(1, overview.completedCount)\n        assertEquals(13, overview.readChapterCount)\n        assertEquals(24, overview.totalChapterCount)\n        assertEquals(54, overview.progressPercent)\n\n        val unknown = ReadLibraryOverviewPolicy.summarize(\n            listOf(ReadLibraryEntry(20, "Sem capítulos", ReadContentType.MANGA, 0, 0, 0, null, null, 0)),\n        )\n        assertEquals(null, unknown.progressPercent)\n    }\n\n    @Test fun `clamps counters and identifies continuation`() {', 1)]}
CHANGELOG = '\n## INKVERSE etapa 25 — resumo da biblioteca\n\n- A biblioteca exibe cartões de resumo da categoria selecionada (obras, em andamento, concluídas, capítulos lidos/total e progresso geral), com rolagem horizontal, reutilizando os itens já carregados sem segunda fonte de dados.\n- Percentual geral indisponível (`—`) quando o total de capítulos é desconhecido, em vez de zero enganoso; obras sem total contam como obras, mas não ampliam o denominador.\n- Agregação no domínio (`ReadLibraryOverview`/`ReadLibraryOverviewPolicy`) com teste de agregação e do caso sem total de capítulos.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 24" not in changelog:
        print("ABORTA: etapa 24 nao aplicada (pacote 127); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-LIBRARY-STATUS-STEP-24.md") is None:
        print("ABORTA: doc da etapa 24 nao existe (pacote 127); nada foi escrito.")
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
                if texto.count(novo) != qtd or (velho in texto and velho not in novo):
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
    if "etapa 25" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 25)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 25)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
