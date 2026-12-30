#!/usr/bin/env python3
# INKVERSE pacote 151 - arquitetura v48, perfil de
# recomendacao (2026-12-30): fabrica pura em
# :feature:home, sem tela.
# Construido sobre o main com pacotes 11-150; nao
# desfaz nada. Nao altera persistencia, migracoes,
# telas nem navegacao.
# O QUE ENTRA: doc
# HOME-RECOMMENDATION-PROFILE-STEP-48.md,
# HomeRecommendationProfileFactory.kt
# (fromInteractions constroi o
# HomeRecommendationProfile da etapa 47 a partir de
# interacoes ja resolvidas para IDs qualificados do
# catalogo: normaliza IDs e generos, ignora IDs de
# interacao desconhecidos, peso basico pros generos
# dos itens abertos com pesos explicitos tendo
# prioridade, formatos preferidos inferidos pela
# frequencia com desempate deterministico e limite
# configuravel, exclusoes explicitas normalizadas e
# preservadas; nao equipara IDs internos de
# historico a IDs do catalogo - a integracao
# fornece o mapeamento confiavel, sem inferencia
# automatica de identidade) e o teste unitario.
# Secao "etapa 48" no fim do CHANGELOG. Exige a
# etapa 47 aplicada antes.
# CONFERENCIAS: HomeCatalogItem/HomeCatalogFormat/
# HomeRecommendationProfile do pacote 150 conferidos
# (id/format/genreIds; perfil rejeita ALL em
# preferredFormats e pesos negativos/nao finitos);
# teste ja em JUnit Jupiter; KDocs sem comentario
# aninhado; testes simulados mentalmente
# (interacoes src:1+src:2 geram action/fantasy 1 e
# MANHWA; peso explicito ACTION 4 vence o basico,
# genero vazio e NaN fora, exclusao normalizada;
# tres formatos empatados com limite 2 e limite
# negativo rejeitado).
# AJUSTES vs zip: (1) formato ALL filtrado antes de
# inferir preferredFormats - item do catalogo com
# format ALL geraria perfil invalido e derrubaria a
# fabrica no require do pacote 150; (2) linha do
# teste com 121 colunas quebrada sem quebrar a
# sintaxe (licao do pacote 113). Doc verbatim.
# Rodar de novo nao duplica nem trava; arquivo
# existente diferente aborta sem escrever
# (confere tudo antes de escrever). Nao compilado
# localmente; Montar verde e a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/HOME-RECOMMENDATION-PROFILE-STEP-48.md': '# Home recommendation profile — Step 48\n\n## Purpose\n\nBuild a transparent recommendation profile from interactions that have already been resolved to source-qualified `HomeCatalogItem` IDs.\n\n## Design\n\n- `HomeRecommendationProfileFactory.fromInteractions` accepts the current catalogue and the IDs of items the user actually opened.\n- Interaction IDs are normalized and matched against source-qualified catalogue IDs. Unknown IDs are ignored.\n- Genres found on interacted catalogue items receive a baseline weight. Explicit user genre weights override that baseline.\n- Preferred formats are inferred from interaction frequency, with deterministic tie-breaking and a configurable maximum.\n- Explicit exclusions are normalized and preserved for `HomeRecommendationPolicy`.\n\n## Important integration boundary\n\nThe factory does not equate database IDs from reading/watch history with catalogue IDs. A caller must provide a trustworthy mapping from progress records to source-qualified catalogue IDs. This prevents accidental cross-source collisions and fabricated preference signals.\n\n## Validation\n\nUnit tests cover interaction normalization, genre and format inference, explicit-weight precedence, exclusions, format limits, and invalid limits. Full Gradle/Android build validation remains a CI task.\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeRecommendationProfileFactory.kt': 'package app.inkverse.feature.home.discovery\n\nimport java.util.Locale\n\n/**\n * Builds transparent recommendation signals from catalogue items the user actually opened.\n * The caller must resolve progress/history records to source-qualified catalogue IDs first;\n * this factory deliberately does not guess that unrelated database IDs identify the same work.\n */\npublic object HomeRecommendationProfileFactory {\n    public fun fromInteractions(\n        catalogue: Iterable<HomeCatalogItem>,\n        interactedItemIds: Iterable<String>,\n        explicitlyPreferredGenres: Map<String, Float> = emptyMap(),\n        excludedItemIds: Set<String> = emptySet(),\n        maxPreferredFormats: Int = DEFAULT_MAX_PREFERRED_FORMATS,\n    ): HomeRecommendationProfile {\n        require(maxPreferredFormats >= 0) { "maxPreferredFormats must be non-negative" }\n\n        val itemsById = catalogue.associateBy { normalizeId(it.id) }\n        val interactions = interactedItemIds\n            .asSequence()\n            .map(::normalizeId)\n            .filter(String::isNotEmpty)\n            .distinct()\n            .mapNotNull(itemsById::get)\n            .toList()\n\n        val genreWeights = mutableMapOf<String, Float>()\n        explicitlyPreferredGenres.forEach { (genre, weight) ->\n            val normalizedGenre = normalizeId(genre)\n            if (normalizedGenre.isNotEmpty() && weight.isFinite() && weight > 0f) {\n                genreWeights[normalizedGenre] = weight\n            }\n        }\n        interactions.flatMap(HomeCatalogItem::genreIds)\n            .map(::normalizeId)\n            .filter(String::isNotEmpty)\n            .distinct()\n            .forEach { genre -> if (genre !in genreWeights) genreWeights[genre] = INTERACTION_GENRE_WEIGHT }\n\n        val preferredFormats = interactions\n            .filter { it.format != HomeCatalogFormat.ALL }\n            .groupingBy(HomeCatalogItem::format)\n            .eachCount()\n            .entries\n            .sortedWith(compareByDescending<Map.Entry<HomeCatalogFormat, Int>> { it.value }.thenBy { it.key.name })\n            .take(maxPreferredFormats)\n            .mapTo(linkedSetOf()) { it.key }\n\n        return HomeRecommendationProfile(\n            genreWeights = genreWeights,\n            preferredFormats = preferredFormats,\n            excludedItemIds = excludedItemIds.map(::normalizeId).filter(String::isNotEmpty).toSet(),\n        )\n    }\n\n    private fun normalizeId(value: String): String = value.trim().lowercase(Locale.ROOT)\n\n    public const val DEFAULT_MAX_PREFERRED_FORMATS: Int = 3\n    public const val INTERACTION_GENRE_WEIGHT: Float = 1f\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeRecommendationProfileFactoryTest.kt': 'package app.inkverse.feature.home.discovery\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertThrows\nimport org.junit.jupiter.api.Test\n\nclass HomeRecommendationProfileFactoryTest {\n    private val catalogue = listOf(\n        HomeCatalogItem(\n            "src:1",\n            "Action one",\n            format = HomeCatalogFormat.MANHWA,\n            genreIds = setOf("Action", "Fantasy"),\n        ),\n        HomeCatalogItem("src:2", "Action two", format = HomeCatalogFormat.MANHWA, genreIds = setOf("action")),\n        HomeCatalogItem("src:3", "Romance", format = HomeCatalogFormat.MANGA, genreIds = setOf("romance")),\n        HomeCatalogItem("src:4", "Anime", format = HomeCatalogFormat.ANIME, genreIds = setOf("sci-fi")),\n    )\n\n    @Test\n    fun `builds genre and format signals from resolved interactions`() {\n        val profile = HomeRecommendationProfileFactory.fromInteractions(\n            catalogue = catalogue,\n            interactedItemIds = listOf(" SRC:1 ", "src:2", "src:1", "unknown:9"),\n        )\n\n        assertEquals(mapOf("action" to 1f, "fantasy" to 1f), profile.genreWeights)\n        assertEquals(setOf(HomeCatalogFormat.MANHWA), profile.preferredFormats)\n    }\n\n    @Test\n    fun `explicit genre weights override interaction defaults`() {\n        val profile = HomeRecommendationProfileFactory.fromInteractions(\n            catalogue = catalogue,\n            interactedItemIds = listOf("src:1"),\n            explicitlyPreferredGenres = mapOf(" ACTION " to 4f, "" to 3f, "invalid" to Float.NaN),\n            excludedItemIds = setOf(" SRC:3 "),\n        )\n\n        assertEquals(4f, profile.genreWeights["action"])\n        assertEquals(setOf("src:3"), profile.excludedItemIds)\n    }\n\n    @Test\n    fun `limits inferred formats and rejects negative limit`() {\n        val profile = HomeRecommendationProfileFactory.fromInteractions(\n            catalogue,\n            listOf("src:1", "src:3", "src:4"),\n            maxPreferredFormats = 2,\n        )\n        assertEquals(2, profile.preferredFormats.size)\n        assertThrows(IllegalArgumentException::class.java) {\n            HomeRecommendationProfileFactory.fromInteractions(catalogue, emptyList(), maxPreferredFormats = -1)\n        }\n    }\n}\n'}
CHANGELOG = '\n## INKVERSE etapa 48 — perfil de recomendacao\n\n- Fabrica pura do perfil de recomendacao em `:feature:home` (`app.inkverse.feature.home.discovery`), sem tela: `HomeRecommendationProfileFactory.fromInteractions` constroi o `HomeRecommendationProfile` da etapa 47 a partir de interacoes ja resolvidas para IDs qualificados do catalogo, normalizando IDs e generos, ignorando IDs de interacao desconhecidos, dando peso basico aos generos dos itens efetivamente abertos (pesos explicitos do usuario tem prioridade), inferindo formatos preferidos pela frequencia das interacoes com desempate deterministico e limite configuravel, e preservando as exclusoes explicitas normalizadas. A fabrica nao equipara IDs internos de historico de leitura/assistindo a IDs do catalogo: a camada de integracao precisa fornecer o mapeamento confiavel entre registros de progresso e IDs qualificados das fontes, sem inferencia automatica de identidade nem sinais fabricados, com testes unitarios. Sem mudanca de tela, persistencia, migracao ou navegacao.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 47" not in changelog:
        print("ABORTA: etapa 47 nao aplicada; nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-RECOMMENDATIONS-STEP-47.md") is None:
        print("ABORTA: doc da etapa 47 ausente; nada foi escrito.")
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
    if "etapa 48" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        p = ROOT / "CHANGELOG.md"
        texto = changelog if changelog.endswith("\n") else changelog + "\n"
        p.write_text(texto + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
