#!/usr/bin/env python3
# INKVERSE pacote 133 - arquitetura v30: pesquisa unificada
# (HomeDiscoveryPolicy.search ordena o catalogo unificado por
# relevancia textual; nenhuma tela muda, sem rede nem paginacao).
# Construido sobre o main com pacotes 11-132; nao desfaz nada.
# Conferido: ancoras pos-130/131 (fim do filter + fechamento da
# policy antes de HomeCatalogSourceEntry; teste do limite de
# consulta); linhas Kotlin <=120 sem quebrar sintaxe. Ajustes vs
# zip: sem linha em branco antes do fechamento da policy (o zip
# trazia; formatador) e titulo do item "contains" do teste virou
# "O Solo Leveling: Ragnarok" - no zip era "Solo Leveling:
# Ragnarok", que comeca com a consulta e empatava como prefixo
# com "Solo Leveling Origins", entao a ordem esperada pelo teste
# (exact, prefix, contains, subtitle) nao sairia. A linha em
# branco antes do fechamento da classe de teste ja tinha sido
# removida no pacote 131 e nao volta. Secao do CHANGELOG no fim,
# padrao das etapas. Exige etapa 29 aplicada antes. Rodar de
# novo nao duplica; arquivo diferente aborta sem escrever
# (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()


NEW_FILES = {"docs/architecture/HOME-UNIFIED-SEARCH-STEP-30.md": '# INKVERSE — Etapa 30: pesquisa unificada\n\n## Objetivo\nAdicionar ordenação determinística aos resultados do catálogo unificado sem criar outra fonte de dados nem alegar integração remota inexistente.\n\n## Implementação\n`HomeDiscoveryPolicy.search` aplica os filtros existentes (formato e gêneros) e ordena os resultados por relevância textual: título exato, prefixo do título, ocorrência no título e ocorrência no subtítulo. Empates preservam a ordem original. Consulta vazia mantém a ordem filtrada.\n\n## Limites\nA função opera sobre `HomeCatalogItem` fornecidos pelos adaptadores. Não consulta provedores de rede, não implementa paginação e não inclui anime sem adaptador que forneça esses itens. A integração remota continua dependendo dos repositórios/fontes existentes e do tratamento de falhas por provedor.\n\n## Testes adicionados\n- Ordenação por relevância textual.\n- Preservação da ordem para consulta vazia com filtro de formato.\n'}
EDITS = [
    (
        "feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt",
        '            matchesFormat && matchesGenres && matchesQuery\n        }\n    }\n}\n\n/** Explicit source record',
        '            matchesFormat && matchesGenres && matchesQuery\n        }\n    }\n\n    /**\n     * Filters and ranks catalogue entries for a user-facing search.\n     * Exact title matches come first, followed by title prefixes, title contains,\n     * and subtitle contains. Equal scores retain the original catalogue order.\n     */\n    public fun search(\n        items: Iterable<HomeCatalogItem>,\n        filter: HomeDiscoveryFilter,\n    ): List<HomeCatalogItem> {\n        val normalized = normalize(filter)\n        val query = normalized.query.lowercase(Locale.ROOT)\n        val filtered = filter(items, normalized)\n        if (query.isEmpty()) return filtered\n\n        fun score(item: HomeCatalogItem): Int {\n            val title = item.title.lowercase(Locale.ROOT)\n            val subtitle = item.subtitle.orEmpty().lowercase(Locale.ROOT)\n            return when {\n                title == query -> 0\n                title.startsWith(query) -> 1\n                query in title -> 2\n                query in subtitle -> 3\n                else -> 4\n            }\n        }\n\n        return filtered.withIndex()\n            .sortedWith(compareBy<IndexedValue<HomeCatalogItem>> { score(it.value) }.thenBy { it.index })\n            .map { it.value }\n    }\n}\n\n/** Explicit source record',
    ),
    (
        "feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeDiscoveryTest.kt",
        '    @Test\n    fun `query is capped at maximum length`() {',
        '    @Test\n    fun `search ranks exact and title matches before subtitle matches`() {\n        val items = listOf(\n            HomeCatalogItem("subtitle", "Aventura", "Solo Leveling", HomeCatalogFormat.MANHWA),\n            HomeCatalogItem("contains", "O Solo Leveling: Ragnarok", format = HomeCatalogFormat.MANHWA),\n            HomeCatalogItem("exact", "Solo Leveling", format = HomeCatalogFormat.MANHWA),\n            HomeCatalogItem("prefix", "Solo Leveling Origins", format = HomeCatalogFormat.MANHWA),\n        )\n        val result = HomeDiscoveryPolicy.search(items, HomeDiscoveryFilter(query = "solo leveling"))\n        assertEquals(listOf("exact", "prefix", "contains", "subtitle"), result.map { it.id })\n    }\n\n    @Test\n    fun `search with blank query preserves filtered catalogue order`() {\n        val result = HomeDiscoveryPolicy.search(catalogue, HomeDiscoveryFilter(format = HomeCatalogFormat.MANGA))\n        assertEquals(listOf("2"), result.map { it.id })\n    }\n\n    @Test\n    fun `query is capped at maximum length`() {',
    ),
]
CHANGELOG = '\n## INKVERSE etapa 30 — pesquisa unificada\n\n- `HomeDiscoveryPolicy.search` aplica os filtros existentes (formato e gêneros) e ordena por relevância textual: título exato, prefixo do título, ocorrência no título e ocorrência no subtítulo; empates preservam a ordem original e consulta vazia mantém a ordem filtrada.\n- Nenhuma tela muda: opera sobre `HomeCatalogItem` dos adaptadores, sem rede, sem paginação e sem anime sem adaptador que forneça esses itens.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 29" not in changelog:
        print("ABORTA: etapa 29 nao aplicada (pacote 132); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-LIBRARY-CATALOG-INTEGRATION-STEP-29.md") is None:
        print("ABORTA: doc da etapa 29 nao existe (pacote 132); nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    pendentes = []
    for rel, antigo, novo in EDITS:
        atual = ler(rel)
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        if novo in atual:
            print(f"ja aplicado: {rel}")
        elif atual.count(antigo) == 1:
            pendentes.append((rel, atual.replace(antigo, novo)))
        else:
            print(f"ABORTA: ancora nao unica em {rel}; nada foi escrito.")
            return 1
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel, conteudo in pendentes:
        (ROOT / rel).write_text(conteudo, encoding="utf-8")
        print(f"atualizado: {rel}")
    if "etapa 30" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 133")
    return 0


if __name__ == "__main__":
    sys.exit(main())
