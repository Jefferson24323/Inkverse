#!/usr/bin/env python3
# INKVERSE pacote 150 - arquitetura v47,
# recomendacoes explicaveis (2026-12-30): politica
# pura em :feature:home, sem tela.
# Construido sobre o main com pacotes 11-149; nao
# desfaz nada. Nao altera persistencia, migracoes,
# telas nem navegacao.
# O QUE ENTRA: doc HOME-RECOMMENDATIONS-STEP-47.md,
# HomeRecommendations.kt (HomeRecommendationProfile
# com pesos de generos, formatos preferidos e IDs
# excluidos; HomeRecommendation com item real do
# catalogo, pontuacao, generos correspondentes e
# correspondencia de formato; HomeRecommendation-
# Policy.rank ranqueia somente itens recebidos dos
# provedores, soma o peso de cada genero
# correspondente e o bonus de formato preferido,
# mantem a ordem original em empate, remove
# excluidos sem diferenciar caixa, descarta
# pontuacao zero e sem sinais compativeis retorna
# vazio - nao inventa recomendacoes) e o teste
# unitario. Secao "etapa 47" no fim do CHANGELOG.
# Exige a etapa 46 aplicada antes.
# CONFERENCIAS: HomeCatalogItem/HomeCatalogFormat
# existem no mesmo pacote
# app.inkverse.feature.home.discovery, com
# id/title/format/genreIds e o construtor usado no
# teste conferidos no main; teste ja em JUnit
# Jupiter; KDocs sem comentario aninhado; testes
# simulados mentalmente (a: action 2 + fantasy 1 =
# 3; b: action 2 + bonus de formato 1 = 3; empate
# mantem a ordem a, b; exclusao de "A" sem
# diferenciar caixa com limite 1 deixa so b; sem
# sinais o resultado e vazio; ALL como formato
# preferido e peso negativo sao rejeitados).
# AJUSTE vs zip: duas linhas do teste passavam de
# 120 colunas (121 e 124) e foram quebradas sem
# quebrar a sintaxe (licao do pacote 113); doc e
# politica verbatim do zip.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente aborta sem escrever
# (confere tudo antes de escrever). Nao compilado
# localmente; Montar verde e a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/HOME-RECOMMENDATIONS-STEP-47.md': '# INKVERSE v47 — recomendações explicáveis\n\n## Objetivo\n\nPreparar a personalização da Home sem criar catálogo fictício nem acoplar regras de recomendação à interface.\n\n## Contratos\n\n- `HomeRecommendationProfile`: pesos de gêneros, formatos preferidos e IDs que devem ser excluídos.\n- `HomeRecommendation`: item real do catálogo, pontuação, gêneros correspondentes e indicação de correspondência de formato.\n- `HomeRecommendationPolicy.rank`: recebe o catálogo e o perfil, remove itens excluídos, calcula pontuação e mantém a ordem original em caso de empate.\n\n## Regras\n\n1. Somente itens recebidos de provedores são elegíveis.\n2. Cada gênero correspondente soma o peso definido no perfil.\n3. O formato preferido adiciona `FORMAT_MATCH_BONUS`.\n4. Itens com pontuação zero não são recomendados.\n5. IDs excluídos são comparados sem diferenciar maiúsculas/minúsculas.\n6. Sem sinais compatíveis, o resultado é vazio; não há recomendações inventadas.\n\n## Limites desta etapa\n\nA v47 entrega a política de domínio e seus testes. Ainda não coleta automaticamente preferências do histórico, não persiste preferências do usuário e não adiciona uma nova seção visual à Home. Essas integrações exigem adapters e decisões de UX posteriores.\n\n## Validação\n\nOs testes unitários foram adicionados ao módulo `feature:home`. A compilação Android deve ser confirmada no workflow Gradle do projeto.\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeRecommendations.kt': 'package app.inkverse.feature.home.discovery\n\nimport java.util.Locale\n\n/** Explicit preference signals collected from the user\'s own activity or settings. */\npublic data class HomeRecommendationProfile(\n    val genreWeights: Map<String, Float> = emptyMap(),\n    val preferredFormats: Set<HomeCatalogFormat> = emptySet(),\n    val excludedItemIds: Set<String> = emptySet(),\n) {\n    init {\n        require(genreWeights.values.all { it.isFinite() && it >= 0f }) {\n            "Genre weights must be finite and non-negative"\n        }\n        require(HomeCatalogFormat.ALL !in preferredFormats) {\n            "ALL is a filter, not a preferred content format"\n        }\n    }\n}\n\n/** A real catalogue item ranked using transparent preference signals. */\npublic data class HomeRecommendation(\n    val item: HomeCatalogItem,\n    val score: Float,\n    val matchedGenres: Set<String>,\n    val formatMatched: Boolean,\n)\n\n/**\n * Ranks only items supplied by connected catalogue providers. It never invents titles,\n * infers genres, or recommends an item the profile explicitly excluded.\n */\npublic object HomeRecommendationPolicy {\n    public fun rank(\n        catalogue: Iterable<HomeCatalogItem>,\n        profile: HomeRecommendationProfile,\n        limit: Int = DEFAULT_LIMIT,\n    ): List<HomeRecommendation> {\n        require(limit >= 0) { "limit must be non-negative" }\n        if (limit == 0) return emptyList()\n\n        val weights = profile.genreWeights.entries.associate { (genre, weight) ->\n            genre.trim().lowercase(Locale.ROOT) to weight\n        }.filterKeys(String::isNotEmpty)\n        val excluded = profile.excludedItemIds.mapTo(mutableSetOf()) { it.trim().lowercase(Locale.ROOT) }\n\n        return catalogue.withIndex()\n            .asSequence()\n            .filter { it.value.id.trim().lowercase(Locale.ROOT) !in excluded }\n            .mapNotNull { indexed ->\n                val item = indexed.value\n                val matchedGenres = item.genreIds\n                    .map(String::trim)\n                    .filter(String::isNotEmpty)\n                    .map { it.lowercase(Locale.ROOT) }\n                    .filter { (weights[it] ?: 0f) > 0f }\n                    .toSet()\n                val genreScore = matchedGenres.sumOf { (weights[it] ?: 0f).toDouble() }.toFloat()\n                val formatMatched = item.format in profile.preferredFormats\n                val score = genreScore + if (formatMatched) FORMAT_MATCH_BONUS else 0f\n                if (score <= 0f) null else indexed.index to HomeRecommendation(\n                    item = item,\n                    score = score,\n                    matchedGenres = matchedGenres,\n                    formatMatched = formatMatched,\n                )\n            }\n            .sortedWith(compareByDescending<Pair<Int, HomeRecommendation>> { it.second.score }.thenBy { it.first })\n            .take(limit)\n            .map { it.second }\n            .toList()\n    }\n\n    public const val DEFAULT_LIMIT: Int = 12\n    public const val FORMAT_MATCH_BONUS: Float = 1f\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeRecommendationsTest.kt': 'package app.inkverse.feature.home.discovery\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertThrows\nimport org.junit.jupiter.api.Test\n\nclass HomeRecommendationsTest {\n    private val catalogue = listOf(\n        HomeCatalogItem(\n            "a",\n            "Action fantasy",\n            format = HomeCatalogFormat.MANHWA,\n            genreIds = setOf("action", "fantasy"),\n        ),\n        HomeCatalogItem("b", "Action comic", format = HomeCatalogFormat.COMIC, genreIds = setOf("action")),\n        HomeCatalogItem("c", "Romance manga", format = HomeCatalogFormat.MANGA, genreIds = setOf("romance")),\n        HomeCatalogItem("d", "Unrelated", format = HomeCatalogFormat.ANIME),\n    )\n\n    @Test\n    fun `ranks using genre weights and format preference`() {\n        val result = HomeRecommendationPolicy.rank(\n            catalogue,\n            HomeRecommendationProfile(\n                genreWeights = mapOf("action" to 2f, "fantasy" to 1f),\n                preferredFormats = setOf(HomeCatalogFormat.COMIC),\n            ),\n        )\n\n        assertEquals(listOf("a", "b"), result.map { it.item.id })\n        assertEquals(3f, result.first().score)\n        assertEquals(setOf("action", "fantasy"), result.first().matchedGenres)\n        assertEquals(true, result.last().formatMatched)\n    }\n\n    @Test\n    fun `excludes consumed items and respects limit`() {\n        val result = HomeRecommendationPolicy.rank(\n            catalogue,\n            HomeRecommendationProfile(\n                genreWeights = mapOf("action" to 1f, "fantasy" to 1f),\n                excludedItemIds = setOf("A"),\n            ),\n            limit = 1,\n        )\n\n        assertEquals(listOf("b"), result.map { it.item.id })\n    }\n\n    @Test\n    fun `does not invent recommendations without matching signals`() {\n        assertEquals(\n            emptyList<HomeRecommendation>(),\n            HomeRecommendationPolicy.rank(catalogue, HomeRecommendationProfile()),\n        )\n    }\n\n    @Test\n    fun `rejects all as preferred format`() {\n        assertThrows(IllegalArgumentException::class.java) {\n            HomeRecommendationProfile(preferredFormats = setOf(HomeCatalogFormat.ALL))\n        }\n    }\n\n    @Test\n    fun `rejects negative genre weights`() {\n        assertThrows(IllegalArgumentException::class.java) {\n            HomeRecommendationProfile(genreWeights = mapOf("action" to -1f))\n        }\n    }\n}\n'}
CHANGELOG = '\n## INKVERSE etapa 47 — recomendacoes explicaveis\n\n- Politica pura de recomendacoes explicaveis em `:feature:home` (`app.inkverse.feature.home.discovery`), sem tela: `HomeRecommendationProfile` recebe pesos de generos, formatos preferidos e IDs excluidos a partir de sinais explicitos do usuario, e `HomeRecommendationPolicy.rank` ranqueia somente itens reais fornecidos pelo catalogo conectado, somando o peso de cada genero correspondente e o bonus de formato preferido (`FORMAT_MATCH_BONUS`), com empates preservando a ordem original do catalogo. Itens excluidos pelo perfil nao aparecem (comparacao sem diferenciar maiusculas/minusculas), itens com pontuacao zero nao sao recomendados e ausencia de sinais compativeis retorna lista vazia em vez de inventar recomendacoes; cada `HomeRecommendation` expoe pontuacao, generos correspondentes e correspondencia de formato, com testes unitarios. A coleta automatica de preferencias do historico, a persistencia de preferencias e a secao visual na Home permanecem integracoes posteriores. Sem mudanca de tela, persistencia, migracao ou navegacao.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 46" not in changelog:
        print("ABORTA: etapa 46 nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-PRESENTATION-STEP-46.md") is None:
        print("ABORTA: doc da etapa 46 ausente; nada foi escrito.")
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
    if "etapa 47" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 150")
    return 0


if __name__ == "__main__":
    sys.exit(main())
