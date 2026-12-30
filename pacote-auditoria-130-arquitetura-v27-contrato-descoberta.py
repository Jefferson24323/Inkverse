#!/usr/bin/env python3
# INKVERSE pacote 130 - arquitetura v27: contrato de descoberta
# (HomeCatalogFormat/HomeCatalogItem/HomeDiscoveryFilter/Policy em
# feature/home/discovery; nenhuma tela muda, catalogo remoto nao
# conectado - adaptador futuro fornece metadados reais).
# Construido sobre o main com pacotes 11-129; nao desfaz nada.
# Conferido: arquivos verbatim do zip v27; linhas Kotlin <=120
# (maior 119 no teste, sem quebra necessaria - licao 113);
# HomeDiscovery.kt tem varias classes (regra de nome de arquivo
# vale pra classe unica) e o teste casa com HomeDiscoveryTest;
# feature/home ja tem dependencia de teste (v4) e o teste ja vem
# em JUnit Jupiter. Secao do CHANGELOG no fim, padrao das etapas
# (zip punha "INKVERSE v27" apos a etapa 26).
# Exige etapa 26 aplicada antes. Rodar de novo nao duplica;
# arquivo diferente aborta sem escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
NEW_FILES = {'docs/architecture/HOME-DISCOVERY-STEP-27.md': '# INKVERSE — Etapa 27: contrato de descoberta\n\n## Objetivo\n\nEstabelecer um contrato neutro para pesquisa e filtragem do catálogo unificado, preparando a descoberta de mangás, manhwas, manhuas, HQs e animes.\n\n## Implementado\n\n- `HomeCatalogFormat` representa os cinco formatos de conteúdo e a opção `ALL`.\n- `HomeCatalogItem` representa metadados mínimos recebidos de um adaptador de catálogo.\n- `HomeDiscoveryFilter` reúne texto de pesquisa, formato e identificadores de gênero.\n- `HomeDiscoveryPolicy` normaliza a pesquisa, limita o texto a 120 caracteres, normaliza IDs de gênero e filtra por formato, gênero e texto.\n- Testes cobrem formato, pesquisa sem distinção de maiúsculas/minúsculas, combinação de gêneros, lista vazia de filtros e limite de texto.\n\n## Limites deliberados\n\nEsta etapa cria a política de domínio e o contrato de dados; não afirma que o catálogo remoto já esteja conectado. As fontes atuais não compartilham uma taxonomia universal de gêneros nem um modelo único de conteúdo. Um adaptador deve fornecer `HomeCatalogItem` usando metadados reais e identificadores de gênero estáveis. O formato não deve ser inferido apenas pelo título quando não houver metadados confiáveis.\n\nA pesquisa global existente do Mihon continua sendo o fluxo operacional atual. A substituição ou unificação visual será feita depois que os adaptadores de catálogo estiverem definidos.\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt': 'package app.inkverse.feature.home.discovery\n\nimport java.util.Locale\n\n/** Content families supported by the unified INKVERSE discovery experience. */\npublic enum class HomeCatalogFormat {\n    ALL,\n    MANGA,\n    MANHWA,\n    MANHUA,\n    COMIC,\n    ANIME,\n}\n\n/** Searchable catalogue metadata supplied by a feature-specific repository adapter. */\npublic data class HomeCatalogItem(\n    val id: String,\n    val title: String,\n    val subtitle: String? = null,\n    val format: HomeCatalogFormat,\n    val genreIds: Set<String> = emptySet(),\n) {\n    init {\n        require(id.isNotBlank()) { "id must not be blank" }\n        require(title.isNotBlank()) { "title must not be blank" }\n    }\n}\n\n/** User-selected discovery constraints. Genre IDs are provider-neutral identifiers. */\npublic data class HomeDiscoveryFilter(\n    val query: String = "",\n    val format: HomeCatalogFormat = HomeCatalogFormat.ALL,\n    val genreIds: Set<String> = emptySet(),\n)\n\n/** Pure filtering policy; it never guesses a content format or creates catalogue entries. */\npublic object HomeDiscoveryPolicy {\n    public const val MAX_QUERY_LENGTH: Int = 120\n\n    public fun normalize(filter: HomeDiscoveryFilter): HomeDiscoveryFilter = HomeDiscoveryFilter(\n        query = filter.query.trim().take(MAX_QUERY_LENGTH),\n        format = filter.format,\n        genreIds = filter.genreIds\n            .asSequence()\n            .map(String::trim)\n            .filter(String::isNotEmpty)\n            .map { it.lowercase(Locale.ROOT) }\n            .toSet(),\n    )\n\n    public fun filter(\n        items: Iterable<HomeCatalogItem>,\n        filter: HomeDiscoveryFilter,\n    ): List<HomeCatalogItem> {\n        val normalized = normalize(filter)\n        val query = normalized.query.lowercase(Locale.ROOT)\n\n        return items.filter { item ->\n            val matchesFormat = normalized.format == HomeCatalogFormat.ALL ||\n                item.format == normalized.format\n            val itemGenres = item.genreIds.mapTo(mutableSetOf()) { it.lowercase(Locale.ROOT) }\n            val matchesGenres = normalized.genreIds.isEmpty() || normalized.genreIds.all(itemGenres::contains)\n            val searchableText = listOfNotNull(item.title, item.subtitle)\n                .joinToString(" ")\n                .lowercase(Locale.ROOT)\n            val matchesQuery = query.isEmpty() || query in searchableText\n\n            matchesFormat && matchesGenres && matchesQuery\n        }\n    }\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeDiscoveryTest.kt': 'package app.inkverse.feature.home.discovery\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Test\n\nclass HomeDiscoveryTest {\n    private val catalogue = listOf(\n        HomeCatalogItem("1", "Solo Leveling", "Ação e fantasia", HomeCatalogFormat.MANHWA, setOf("action", "fantasy")),\n        HomeCatalogItem("2", "One Piece", "Aventura", HomeCatalogFormat.MANGA, setOf("adventure")),\n        HomeCatalogItem("3", "Batman", "Graphic novel", HomeCatalogFormat.COMIC, setOf("action")),\n        HomeCatalogItem("4", "Frieren", "Anime de fantasia", HomeCatalogFormat.ANIME, setOf("fantasy")),\n    )\n\n    @Test\n    fun `format filter returns only matching content`() {\n        val result = HomeDiscoveryPolicy.filter(\n            catalogue,\n            HomeDiscoveryFilter(format = HomeCatalogFormat.MANHWA),\n        )\n\n        assertEquals(listOf("1"), result.map { it.id })\n    }\n\n    @Test\n    fun `query is trimmed and case insensitive`() {\n        val result = HomeDiscoveryPolicy.filter(\n            catalogue,\n            HomeDiscoveryFilter(query = "  SOLO level  "),\n        )\n\n        assertEquals(listOf("1"), result.map { it.id })\n    }\n\n    @Test\n    fun `all selected genres must match`() {\n        val result = HomeDiscoveryPolicy.filter(\n            catalogue,\n            HomeDiscoveryFilter(genreIds = setOf(" ACTION ", "fantasy")),\n        )\n\n        assertEquals(listOf("1"), result.map { it.id })\n    }\n\n    @Test\n    fun `empty query and all format preserve catalogue order`() {\n        val result = HomeDiscoveryPolicy.filter(catalogue, HomeDiscoveryFilter())\n\n        assertEquals(catalogue.map { it.id }, result.map { it.id })\n    }\n\n    @Test\n    fun `query is capped at maximum length`() {\n        val normalized = HomeDiscoveryPolicy.normalize(\n            HomeDiscoveryFilter(query = "x".repeat(HomeDiscoveryPolicy.MAX_QUERY_LENGTH + 20)),\n        )\n\n        assertEquals(HomeDiscoveryPolicy.MAX_QUERY_LENGTH, normalized.query.length)\n    }\n}\n'}
CHANGELOG = '\n## INKVERSE etapa 27 — contrato de descoberta\n\n- Contrato neutro de descoberta em `feature/home` (`HomeCatalogFormat`/`HomeCatalogItem`/`HomeDiscoveryFilter`/`HomeDiscoveryPolicy`): formatos mangá, manhwa, manhua, HQ e anime, filtro puro por formato, texto (sem maiúsculas, limite de 120 caracteres) e gêneros normalizados, com testes.\n- Nenhuma tela muda e nenhum catálogo remoto é conectado nesta etapa: adaptadores futuros fornecem metadados reais, sem inferir formato pelo título; a busca global existente segue como fluxo operacional.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 26" not in changelog:
        print("ABORTA: etapa 26 nao aplicada (pacote 129); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-DASHBOARD-STEP-26.md") is None:
        print("ABORTA: doc da etapa 26 nao existe (pacote 129); nada foi escrito.")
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
    if "etapa 27" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 130")
    return 0


if __name__ == "__main__":
    sys.exit(main())
