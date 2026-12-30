#!/usr/bin/env python3
# INKVERSE pacote 117 - arquitetura v14: filtros de formato na
# biblioteca. Segunda faixa de abas Todos/Mangas/Manhwas/Manhuas/HQs
# com contadores sobre a lista exibida, sem mexer nas categorias
# personalizadas; mapper internal->public. Limitacao conhecida do
# proprio doc: mapper marca tudo MANGA, entao Manhwas/Manhuas/HQs
# ficam com contagem zero ate a classificacao por obra existir.
# Construido sobre o main com pacotes 11-116; nao desfaz nada.
# Conferido no main: TabText tem badgeCount, LibraryItem tem id,
# getItemsForCategory/categories/pagerState batem. Ajustes vs zip:
# imports reordenados pro spotless, linhas <=120, remember chaveado
# por tamanho+hash (getItemsForCategory devolve lista nova a cada
# chamada e remapearia a biblioteca a cada recomposicao) e secao do
# CHANGELOG no fim, padrao das etapas. Textos das abas fixos em
# portugues (limite do pacote 75). Exige etapa 13 aplicada antes.
# Rodar de novo nao duplica; arquivo diferente aborta sem escrever.
import pathlib
import sys

ROOT = pathlib.Path.cwd()
DOC_REL = "docs/architecture/READ-LIBRARY-UI-INTEGRATION-STEP-14.md"
CONTENT_REL = "app/src/main/java/eu/kanade/presentation/library/components/LibraryContent.kt"
MAPPER_REL = "app/src/main/java/eu/kanade/tachiyomi/ui/library/inkverse/ReadLibraryEntryMapper.kt"


DOC = '# INKVERSE — Etapa 14: filtros de formato na biblioteca\n\n## Implementado\n- Adicionada uma segunda faixa de abas para Todos, Mangás, Manhwas, Manhuas e HQs na biblioteca Compose existente.\n- Os contadores são calculados a partir dos itens da categoria atualmente selecionada.\n- O filtro de formato atua sobre a lista exibida sem substituir nem modificar as categorias personalizadas existentes.\n- A classificação usa `ReadLibraryEntryMapper`, mantendo a camada visual desacoplada do modelo legado.\n\n## Limitação conhecida\nO modelo `LibraryManga` disponível nesta integração não contém um campo confiável de formato editorial. O mapper atual classifica os registros como `MANGA`; por isso, nesta etapa, Mangás recebe os itens atuais e Manhwas, Manhuas e HQs aparecem com contagem zero até existir classificação explícita por metadados/origem ou escolha manual persistida. Não inferimos o formato pelo título.\n\n## Validação\nA estrutura do ZIP foi verificada. Build e testes Gradle não foram executados nesta etapa.\n'
CHANGELOG = '\n## INKVERSE etapa 14 — filtros de formato na biblioteca\n\n- Segunda faixa de abas Todos/Mangás/Manhwas/Manhuas/HQs com contadores na biblioteca, sem substituir as categorias personalizadas.\n- Filtro de formato atua sobre a lista exibida, usando o adaptador `ReadLibraryEntryMapper`.\n- Classificação editorial continua pendente: o mapper atual marca os itens como `MANGA`, então Manhwas/Manhuas/HQs ficam com contagem zero até existir classificação por metadados ou escolha manual persistida.\n'
EDITS = [('import androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.PaddingValues\nimport androidx.compose.foundation.layout.calculateEndPadding\nimport androidx.compose.foundation.layout.calculateStartPadding\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.pager.rememberPagerState\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.platform.LocalLayoutDirection\nimport eu.kanade.core.preference.PreferenceMutableState\nimport eu.kanade.tachiyomi.ui.library.LibraryItem\nimport kotlinx.coroutines.delay\nimport kotlinx.coroutines.launch\nimport tachiyomi.domain.category.model.Category\nimport tachiyomi.domain.library.model.LibraryDisplayMode\nimport tachiyomi.domain.library.model.LibraryManga\nimport tachiyomi.presentation.core.components.material.PullRefresh\nimport kotlin.time.Duration.Companion.seconds\n\n', 'import androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.PaddingValues\nimport androidx.compose.foundation.layout.calculateEndPadding\nimport androidx.compose.foundation.layout.calculateStartPadding\nimport androidx.compose.foundation.layout.padding\nimport androidx.compose.foundation.pager.rememberPagerState\nimport androidx.compose.material3.MaterialTheme\nimport androidx.compose.material3.PrimaryScrollableTabRow\nimport androidx.compose.material3.Tab\nimport androidx.compose.runtime.Composable\nimport androidx.compose.runtime.LaunchedEffect\nimport androidx.compose.runtime.getValue\nimport androidx.compose.runtime.mutableStateOf\nimport androidx.compose.runtime.remember\nimport androidx.compose.runtime.rememberCoroutineScope\nimport androidx.compose.runtime.setValue\nimport androidx.compose.ui.Modifier\nimport androidx.compose.ui.platform.LocalLayoutDirection\nimport androidx.compose.ui.unit.dp\nimport app.inkverse.feature.read.domain.ReadLibrarySection\nimport app.inkverse.feature.read.domain.ReadLibrarySections\nimport eu.kanade.core.preference.PreferenceMutableState\nimport eu.kanade.tachiyomi.ui.library.LibraryItem\nimport eu.kanade.tachiyomi.ui.library.inkverse.toInkverseReadLibraryEntry\nimport kotlinx.coroutines.delay\nimport kotlinx.coroutines.launch\nimport tachiyomi.domain.category.model.Category\nimport tachiyomi.domain.library.model.LibraryDisplayMode\nimport tachiyomi.domain.library.model.LibraryManga\nimport tachiyomi.presentation.core.components.material.PullRefresh\nimport tachiyomi.presentation.core.components.material.TabText\nimport kotlin.time.Duration.Companion.seconds\n\n'), ('        var isRefreshing by remember(pagerState.currentPage) { mutableStateOf(false) }\n', '        var isRefreshing by remember(pagerState.currentPage) { mutableStateOf(false) }\n        var selectedReadSection by remember { mutableStateOf(ReadLibrarySection.ALL) }\n'), ('            )\n        }\n\n        PullRefresh(\n', "            )\n        }\n\n        // INKVERSE format filters are separate from the user's existing Mihon categories.\n        if (categories.isNotEmpty()) {\n            val currentCategory =\n                categories[pagerState.currentPage.coerceIn(0, categories.lastIndex)]\n            val currentCategoryItems = getItemsForCategory(currentCategory)\n            // getItemsForCategory devolve lista nova a cada chamada; chavear pelo\n            // conteudo evita remapear a biblioteca inteira a cada recomposicao.\n            val entries = remember(currentCategoryItems.size, currentCategoryItems.hashCode()) {\n                currentCategoryItems.map { it.libraryManga.toInkverseReadLibraryEntry() }\n            }\n            PrimaryScrollableTabRow(\n                selectedTabIndex = ReadLibrarySection.values()\n                    .indexOf(selectedReadSection).coerceAtLeast(0),\n                edgePadding = 0.dp,\n            ) {\n                ReadLibrarySection.values().forEach { section ->\n                    val count = ReadLibrarySections.filter(entries, section).size\n                    Tab(\n                        selected = selectedReadSection == section,\n                        onClick = { selectedReadSection = section },\n                        text = { TabText(text = section.displayName, badgeCount = count) },\n                        unselectedContentColor = MaterialTheme.colorScheme.onSurface,\n                    )\n                }\n            }\n        }\n\n        PullRefresh(\n"), ('                getItemsForCategory = getItemsForCategory,\n', '                getItemsForCategory = { category ->\n                    val items = getItemsForCategory(category)\n                    if (selectedReadSection == ReadLibrarySection.ALL) {\n                        items\n                    } else {\n                        val matchingIds = ReadLibrarySections.filter(\n                            items.map { it.libraryManga.toInkverseReadLibraryEntry() },\n                            selectedReadSection,\n                        ).mapTo(hashSetOf()) { it.contentId }\n                        items.filter { it.id in matchingIds }\n                    }\n                },\n'), ('        LaunchedEffect(pagerState.currentPage) {\n            onChangeCurrentPage(pagerState.currentPage)\n        }\n    }\n}\n', '        LaunchedEffect(pagerState.currentPage) {\n            onChangeCurrentPage(pagerState.currentPage)\n        }\n    }\n}\n\n// Textos fixos em portugues por enquanto (limite do pacote 75).\nprivate val ReadLibrarySection.displayName: String\n    get() = when (this) {\n        ReadLibrarySection.ALL -> "Todos"\n        ReadLibrarySection.MANGA -> "Mangás"\n        ReadLibrarySection.MANHWA -> "Manhwas"\n        ReadLibrarySection.MANHUA -> "Manhuas"\n        ReadLibrarySection.COMICS -> "HQs"\n    }\n')]
MAPPER_OLD = '\ninternal fun LibraryManga.toInkverseReadLibraryEntry()'
MAPPER_NEW = '\nfun LibraryManga.toInkverseReadLibraryEntry()'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def aplicar(texto, edits, rel):
    for velho, novo in edits:
        if novo in texto:
            continue
        if texto.count(velho) != 1:
            print(f"ABORTA: ancora nao unica/ausente em {rel}; nada foi escrito.")
            return None
        texto = texto.replace(velho, novo, 1)
    return texto


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 13" not in changelog:
        print("ABORTA: etapa 13 nao aplicada (pacote 116); nada foi escrito.")
        return 1
    if ler("docs/architecture/READ-LIBRARY-SECTIONS-STEP-13.md") is None:
        print("ABORTA: doc da etapa 13 nao existe (pacote 116); nada foi escrito.")
        return 1

    doc_atual = ler(DOC_REL)
    if doc_atual is not None and doc_atual != DOC:
        print(f"ABORTA: {DOC_REL} ja existe e esta diferente; nada foi escrito.")
        return 1

    content = ler(CONTENT_REL)
    mapper = ler(MAPPER_REL)
    if content is None or mapper is None:
        print("ABORTA: LibraryContent/ReadLibraryEntryMapper ausente; nada foi escrito.")
        return 1
    content_novo = aplicar(content, EDITS, CONTENT_REL)
    if content_novo is None:
        return 1
    mapper_novo = aplicar(mapper, [(MAPPER_OLD, MAPPER_NEW)], MAPPER_REL)
    if mapper_novo is None:
        return 1

    if doc_atual == DOC:
        print(f"ja aplicado: {DOC_REL}")
    else:
        p = ROOT / DOC_REL
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(DOC, encoding="utf-8")
        print(f"criado: {DOC_REL}")
    for rel, novo in ((CONTENT_REL, content_novo), (MAPPER_REL, mapper_novo)):
        if ler(rel) == novo:
            print(f"ja aplicado: {rel}")
        else:
            (ROOT / rel).write_text(novo, encoding="utf-8")
            print(f"atualizado: {rel}")
    if "etapa 14" in changelog:
        print("ja aplicado: CHANGELOG.md (etapa 14)")
    else:
        base = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(base + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md (etapa 14)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
