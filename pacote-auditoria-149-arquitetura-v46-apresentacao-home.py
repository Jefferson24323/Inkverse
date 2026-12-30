#!/usr/bin/env python3
# INKVERSE pacote 149 - arquitetura v46,
# apresentacao consistente da Home (2026-12-30):
# politica pura em :feature:home, sem tela.
# Construido sobre o main com pacotes 11-148; nao
# desfaz nada. Nao altera persistencia, migracoes,
# telas nem navegacao.
# O QUE ENTRA: doc HOME-PRESENTATION-STEP-46.md,
# HomePresentation.kt (HomeContentState CONTENT/
# EMPTY, HomePresentation com contagem exata de
# cartoes visiveis e HomePresentationPolicy.prepare:
# valida e normaliza IDs e titulos, mantem a
# primeira ocorrencia de cada ID de secao e de
# cartao por secao ignorando caixa, remove cartoes
# com ID ou titulo em branco, normaliza subtitulo e
# URL da arte, limita cartoes por secao - 12 por
# padrao - e remove secoes sem cartoes) e o teste
# unitario. Secao "etapa 46" no fim do CHANGELOG.
# Exige a etapa 45 aplicada antes.
# CONFERENCIAS: HomeContentItem/HomeContentSection/
# HomeDestination existem em app.inkverse.feature.
# home (id/title/subtitle/artworkUrl/destination e
# copy conferidos no main); teste ja em JUnit
# Jupiter; KDocs sem comentario aninhado; linhas
# <=120 nos arquivos Kotlin; testes simulados
# mentalmente (duplicadas de secao e cartao saem
# mantendo a ordem, secao vazia/invalida some com
# estado EMPTY e limite por secao corta nos
# primeiros). Sem ajustes: arquivos verbatim do
# zip.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente aborta sem escrever
# (confere tudo antes de escrever). Nao compilado
# localmente; Montar verde e a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/HOME-PRESENTATION-STEP-46.md': '# INKVERSE v46 — apresentação consistente da Home\n\n## Objetivo\n\nPreparar os dados das seções da Home para renderização consistente, sem acoplar o módulo de domínio à UI e sem criar recomendações que não estejam apoiadas por dados de repositório.\n\n## Implementação\n\n`HomePresentationPolicy.prepare`:\n\n- valida e normaliza IDs e títulos das seções;\n- mantém apenas a primeira ocorrência de cada ID de seção (ignorando diferenças de caixa);\n- remove cartões com ID ou título em branco;\n- mantém apenas a primeira ocorrência de cada ID de cartão por seção;\n- normaliza título, subtítulo e URL da arte;\n- limita a quantidade de cartões por seção;\n- remove seções que ficaram sem cartões;\n- retorna `CONTENT` ou `EMPTY` e a contagem exata de cartões visíveis.\n\n## Limites\n\nA política não escolhe nem gera recomendações personalizadas. A ordenação e a relevância continuam sob responsabilidade das fontes/repositorios que fornecem as seções. A integração com a UI deve consumir `HomePresentation` no ponto em que os dados de Home são preparados.\n\n## Verificação\n\nForam adicionados testes unitários para deduplicação, estado vazio e limite por seção. A execução dos testes e a compilação Android devem ser confirmadas pelo workflow Gradle do repositório.\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/domain/HomePresentation.kt': 'package app.inkverse.feature.home.domain\n\nimport app.inkverse.feature.home.HomeContentItem\nimport app.inkverse.feature.home.HomeContentSection\n\n/** Presentation states derived only from the content actually supplied to Home. */\npublic enum class HomeContentState {\n    CONTENT,\n    EMPTY,\n}\n\n/** Normalized Home payload, ready for a UI to render without inventing catalogue data. */\npublic data class HomePresentation(\n    val sections: List<HomeContentSection>,\n    val state: HomeContentState,\n    val visibleItemCount: Int,\n) {\n    init {\n        require(visibleItemCount >= 0) { "visibleItemCount must be non-negative" }\n        require(visibleItemCount == sections.sumOf { it.items.size }) {\n            "visibleItemCount must match normalized section items"\n        }\n    }\n}\n\n/**\n * Stable presentation policy for the Home dashboard.\n * It removes malformed/duplicate sections and duplicate cards while preserving\n * repository order. It deliberately does not fabricate recommendations.\n */\npublic object HomePresentationPolicy {\n    public const val DEFAULT_ITEMS_PER_SECTION: Int = 12\n\n    public fun prepare(\n        sections: Iterable<HomeContentSection>,\n        itemsPerSection: Int = DEFAULT_ITEMS_PER_SECTION,\n    ): HomePresentation {\n        require(itemsPerSection >= 0) { "itemsPerSection must be non-negative" }\n\n        val seenSectionIds = mutableSetOf<String>()\n        val normalizedSections = sections.mapNotNull { section ->\n            val sectionId = section.id.trim()\n            val title = section.title.trim()\n            if (sectionId.isEmpty() || title.isEmpty()) return@mapNotNull null\n            if (!seenSectionIds.add(sectionId.lowercase())) return@mapNotNull null\n\n            val seenItemIds = mutableSetOf<String>()\n            val normalizedItems = section.items.asSequence()\n                .filter { it.id.isNotBlank() && it.title.isNotBlank() }\n                .filter { seenItemIds.add(it.id.trim().lowercase()) }\n                .take(itemsPerSection)\n                .map { item ->\n                    item.copy(\n                        id = item.id.trim(),\n                        title = item.title.trim(),\n                        subtitle = item.subtitle?.trim()?.takeIf(String::isNotEmpty),\n                        artworkUrl = item.artworkUrl?.trim()?.takeIf(String::isNotEmpty),\n                    )\n                }\n                .toList()\n\n            if (normalizedItems.isEmpty()) null else HomeContentSection(\n                id = sectionId,\n                title = title,\n                items = normalizedItems,\n            )\n        }\n\n        val count = normalizedSections.sumOf { it.items.size }\n        return HomePresentation(\n            sections = normalizedSections,\n            state = if (count == 0) HomeContentState.EMPTY else HomeContentState.CONTENT,\n            visibleItemCount = count,\n        )\n    }\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/domain/HomePresentationTest.kt': 'package app.inkverse.feature.home.domain\n\nimport app.inkverse.feature.home.HomeContentItem\nimport app.inkverse.feature.home.HomeContentSection\nimport app.inkverse.feature.home.HomeDestination\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Test\n\nclass HomePresentationTest {\n    private fun item(id: String, title: String = "Title") = HomeContentItem(\n        id = id,\n        title = title,\n        destination = HomeDestination.DISCOVER,\n    )\n\n    @Test\n    fun `prepare removes duplicate sections and cards preserving order`() {\n        val result = HomePresentationPolicy.prepare(\n            listOf(\n                HomeContentSection("continue", " Continue ", listOf(item("a"), item("a"), item("b"))),\n                HomeContentSection("CONTINUE", "Duplicate", listOf(item("c"))),\n                HomeContentSection("discover", " Discover ", listOf(item("c"))),\n            ),\n        )\n\n        assertEquals(listOf("continue", "discover"), result.sections.map { it.id })\n        assertEquals(listOf("a", "b"), result.sections.first().items.map { it.id })\n        assertEquals(3, result.visibleItemCount)\n        assertEquals(HomeContentState.CONTENT, result.state)\n    }\n\n    @Test\n    fun `prepare omits empty sections and exposes empty state`() {\n        val result = HomePresentationPolicy.prepare(\n            listOf(\n                HomeContentSection("empty", "Empty", emptyList()),\n                HomeContentSection("invalid", "   ", listOf(item("x"))),\n            ),\n        )\n\n        assertEquals(emptyList<HomeContentSection>(), result.sections)\n        assertEquals(0, result.visibleItemCount)\n        assertEquals(HomeContentState.EMPTY, result.state)\n    }\n\n    @Test\n    fun `prepare applies per section limit`() {\n        val result = HomePresentationPolicy.prepare(\n            listOf(HomeContentSection("popular", "Popular", (1..4).map { item("$it") })),\n            itemsPerSection = 2,\n        )\n\n        assertEquals(listOf("1", "2"), result.sections.single().items.map { it.id })\n    }\n}\n'}
CHANGELOG = '\n## INKVERSE etapa 46 — apresentacao consistente da Home\n\n- Politica pura de apresentacao da Home em `:feature:home` (`app.inkverse.feature.home.domain`), sem tela: `HomePresentationPolicy.prepare` valida e normaliza IDs e titulos das secoes, mantem apenas a primeira ocorrencia de cada ID de secao e de cada ID de cartao por secao (ignorando diferencas de caixa), remove cartoes com ID ou titulo em branco, normaliza titulo, subtitulo e URL da arte, limita a quantidade de cartoes por secao (12 por padrao) e remove secoes que ficaram sem cartoes, retornando `HomePresentation` com estado explicito `CONTENT`/`EMPTY` e a contagem exata de cartoes visiveis, com testes unitarios. A politica nao escolhe nem gera recomendacoes personalizadas: ordenacao e relevancia continuam com as fontes/repositorios que fornecem as secoes, e a integracao com a UI consome `HomePresentation` no ponto em que os dados da Home sao preparados. Sem mudanca de tela, persistencia, migracao ou navegacao.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 45" not in changelog:
        print("ABORTA: etapa 45 nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/CONTINUE-FEED-V45.md") is None:
        print("ABORTA: doc da etapa 45 ausente; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if "etapa 46" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 149")
    return 0


if __name__ == "__main__":
    sys.exit(main())
