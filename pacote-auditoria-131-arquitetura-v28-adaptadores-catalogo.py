#!/usr/bin/env python3
# INKVERSE pacote 131 - arquitetura v28: adaptadores de catalogo
# (HomeCatalogSourceEntry + HomeCatalogAdapter adapt/merge em
# feature/home/discovery; nenhuma tela muda, nenhum repositorio
# conectado - chamador fornece registros reais).
# Construido sobre o main com pacotes 11-130; nao desfaz nada.
# Conferido: ancoras pos-130 (arquivos verbatim do zip v27);
# linhas Kotlin novas <=120 sem quebrar sintaxe (licao 113);
# teste ja em JUnit Jupiter. Ajuste vs zip: linha em branco antes
# do primeiro teste novo e sem linha em branco antes do fecha-
# mento da classe (formatador). Secao do CHANGELOG no fim,
# padrao das etapas. Exige etapa 27 aplicada antes. Rodar de
# novo nao duplica; arquivo diferente aborta sem escrever
# (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()
NEW_FILES = {'docs/architecture/HOME-CATALOG-ADAPTERS-STEP-28.md': '# INKVERSE — Etapa 28: adaptadores de catálogo\n\n## Objetivo\nDefinir a fronteira de integração entre catálogos de provedores e a pesquisa unificada, sem criar uma segunda fonte de dados.\n\n## Implementação\n- `HomeCatalogSourceEntry` representa um registro recebido de uma fonte real.\n- `HomeCatalogAdapter.adapt` normaliza texto e gêneros e qualifica o ID com a chave da fonte, evitando colisões entre provedores.\n- `HomeCatalogAdapter.merge` combina listas preservando a ordem e mantendo a primeira ocorrência de cada ID qualificado.\n- `ALL` é tratado apenas como filtro e não pode ser usado como formato de conteúdo.\n- Testes cobrem normalização, qualificação de IDs, deduplicação e rejeição de formato inválido.\n\n## Limites\nEsta etapa entrega o contrato e os adaptadores puros. Não conecta ainda esses adaptadores a repositórios de extensões, fontes ou serviços externos; os chamadores devem fornecer os registros obtidos desses repositórios. Não são fabricados títulos, gêneros, URLs ou recomendações.\n'}
EDITS = {'feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt': [('            matchesFormat && matchesGenres && matchesQuery\n        }\n    }\n}\n', '            matchesFormat && matchesGenres && matchesQuery\n        }\n    }\n}\n\n/** Explicit source record used at repository boundaries before entering unified discovery. */\npublic data class HomeCatalogSourceEntry(\n    val sourceKey: String,\n    val contentId: String,\n    val title: String,\n    val subtitle: String? = null,\n    val format: HomeCatalogFormat,\n    val genreIds: Set<String> = emptySet(),\n) {\n    init {\n        require(sourceKey.isNotBlank()) { "sourceKey must not be blank" }\n        require(contentId.isNotBlank()) { "contentId must not be blank" }\n        require(title.isNotBlank()) { "title must not be blank" }\n        require(format != HomeCatalogFormat.ALL) { "ALL is a filter, not a content format" }\n    }\n}\n\n/** Converts provider records into stable, provider-qualified discovery entries. */\npublic object HomeCatalogAdapter {\n    public fun adapt(entries: Iterable<HomeCatalogSourceEntry>): List<HomeCatalogItem> =\n        entries.map { entry ->\n            HomeCatalogItem(\n                id = "${entry.sourceKey.trim()}:${entry.contentId.trim()}",\n                title = entry.title.trim(),\n                subtitle = entry.subtitle?.trim()?.takeIf(String::isNotEmpty),\n                format = entry.format,\n                genreIds = entry.genreIds\n                    .asSequence()\n                    .map(String::trim)\n                    .filter(String::isNotEmpty)\n                    .map { it.lowercase(Locale.ROOT) }\n                    .toSet(),\n            )\n        }\n\n    /** Keeps the first occurrence of each source-qualified ID and preserves source order. */\n    public fun merge(vararg catalogues: Iterable<HomeCatalogItem>): List<HomeCatalogItem> {\n        val seen = mutableSetOf<String>()\n        return catalogues.asSequence()\n            .flatten()\n            .filter { seen.add(it.id.trim().lowercase(Locale.ROOT)) }\n            .toList()\n    }\n}\n', 1)], 'feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeDiscoveryTest.kt': [('        assertEquals(HomeDiscoveryPolicy.MAX_QUERY_LENGTH, normalized.query.length)\n    }\n}\n', '        assertEquals(HomeDiscoveryPolicy.MAX_QUERY_LENGTH, normalized.query.length)\n    }\n\n    @Test\n    fun `adapter qualifies IDs by source and normalizes metadata`() {\n        val result = HomeCatalogAdapter.adapt(\n            listOf(\n                HomeCatalogSourceEntry(\n                    sourceKey = " provider-a ",\n                    contentId = " 42 ",\n                    title = " Solo Leveling ",\n                    subtitle = "  Action  ",\n                    format = HomeCatalogFormat.MANHWA,\n                    genreIds = setOf(" ACTION ", "fantasy"),\n                ),\n            ),\n        )\n\n        assertEquals("provider-a:42", result.single().id)\n        assertEquals("Solo Leveling", result.single().title)\n        assertEquals("Action", result.single().subtitle)\n        assertEquals(setOf("action", "fantasy"), result.single().genreIds)\n    }\n\n    @Test\n    fun `merge removes duplicate IDs and preserves first occurrence`() {\n        val first = HomeCatalogItem("source:1", "First", format = HomeCatalogFormat.MANGA)\n        val duplicate = HomeCatalogItem("SOURCE:1", "Duplicate", format = HomeCatalogFormat.MANGA)\n        val second = HomeCatalogItem("source:2", "Second", format = HomeCatalogFormat.COMIC)\n\n        val result = HomeCatalogAdapter.merge(listOf(first), listOf(duplicate, second))\n\n        assertEquals(listOf("First", "Second"), result.map { it.title })\n    }\n\n    @Test\n    fun `adapter rejects all as a content format`() {\n        org.junit.jupiter.api.Assertions.assertThrows(IllegalArgumentException::class.java) {\n            HomeCatalogSourceEntry("provider", "1", "Title", format = HomeCatalogFormat.ALL)\n        }\n    }\n}\n', 1)]}
CHANGELOG = '\n## INKVERSE etapa 28 — adaptadores de catálogo\n\n- Fronteira de integração da descoberta unificada em `feature/home`: `HomeCatalogSourceEntry` (registro de fonte real, `ALL` rejeitado como formato de conteúdo) e `HomeCatalogAdapter` (`adapt` normaliza texto/gêneros e qualifica o ID com a chave da fonte; `merge` deduplica por ID qualificado preservando a ordem e a primeira ocorrência), com testes.\n- Nenhuma tela muda e nenhum repositório de extensões ou serviço externo é conectado nesta etapa: os chamadores fornecem registros reais, sem títulos, gêneros, URLs ou recomendações fabricados.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 27" not in changelog:
        print("ABORTA: etapa 27 nao aplicada (pacote 130); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-DISCOVERY-STEP-27.md") is None:
        print("ABORTA: doc da etapa 27 nao existe (pacote 130); nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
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
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    for rel in EDITS:
        if rel in novos:
            (ROOT / rel).write_text(novos[rel], encoding="utf-8")
            print(f"atualizado: {rel}")
        else:
            print(f"ja aplicado: {rel}")
    if "etapa 28" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 131")
    return 0


if __name__ == "__main__":
    sys.exit(main())
