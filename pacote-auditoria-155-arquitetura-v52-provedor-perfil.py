#!/usr/bin/env python3
# INKVERSE pacote 155 - arquitetura v52, provedor
# do perfil de recomendacao (2026-12-30).
# Construido sobre o main com pacotes 11-154; nao
# desfaz nada. Nao sobe o zip inteiro.
# HomeRecommendationProfileProvider le as
# interacoes persistidas (pacote 153) e delega o
# calculo ao motor de aprendizagem (pacote 152),
# com relogio, pesos explicitos e exclusoes vindos
# do chamador. Sem tela; nao converte ID interno
# de historico em ID de catalogo.
# A v51 do zip substituia a migracao 23.sqm
# (tabelas de anime) - isso NAO entra: a correcao
# do historico ja entrou como migracao nova
# 29.sqm no pacote 154. Este pacote nao toca em
# migracao nenhuma.
# AJUSTES vs zip: teste usava kotlin.test, que nao
# existe no catalogo - adaptado pra JUnit Jupiter,
# mesmos casos e valores; FakeStore com tipos de
# retorno explicitos. Doc e arquivo principal
# verbatim. Secao "etapa 52" no fim do CHANGELOG
# (o zip punha "## v52" no topo).
# Exige etapa 50 e correcao 154 aplicadas antes;
# arquivo existente diferente aborta sem escrever
# (confere tudo antes). Rodar de novo nao duplica
# nem trava. Nao compilado localmente; Montar
# verde e a validacao.

import pathlib
import sys

ROOT = pathlib.Path.cwd()


NEW_FILES = {'docs/architecture/HOME-RECOMMENDATION-PROFILE-V52.md': '# INKVERSE v52 — Provedor do perfil de recomendação\n\n## Objetivo\nConectar a persistência de interações criada anteriormente ao motor de aprendizagem já existente.\n\n## Implementação\n`HomeRecommendationProfileProvider` lê `HomePreferenceInteractionStore.getAll()` e delega o cálculo a `HomePreferenceLearning.learn()`. O chamador informa o timestamp atual, pesos explícitos e IDs excluídos.\n\n## Limite intencional\nO provider não tenta converter IDs do histórico de leitura ou anime em IDs de catálogo. Essa resolução precisa continuar sendo feita pela camada de integração com IDs qualificados pela fonte, evitando associar obras diferentes por coincidência de IDs.\n\n## Validação pendente\nExecutar testes do módulo `:feature:home` e build completo no GitHub Actions. A integração com a Home visual ainda depende de um ponto de composição que forneça interações com IDs resolvidos.\n', 'feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeRecommendationProfileProvider.kt': 'package app.inkverse.feature.home.discovery\n\n/**\n * Builds the current recommendation profile from persisted, source-qualified interactions.\n *\n * The provider intentionally receives the clock value from its caller so the result is\n * deterministic in tests and does not introduce hidden time dependencies.\n */\npublic class HomeRecommendationProfileProvider(\n    private val interactionStore: HomePreferenceInteractionStore,\n) {\n    public fun getProfile(\n        nowEpochMs: Long,\n        explicitGenreWeights: Map<String, Float> = emptyMap(),\n        excludedItemIds: Set<String> = emptySet(),\n    ): HomeRecommendationProfile = HomePreferenceLearning.learn(\n        interactions = interactionStore.getAll(),\n        nowEpochMs = nowEpochMs,\n        explicitGenreWeights = explicitGenreWeights,\n        excludedItemIds = excludedItemIds,\n    )\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeRecommendationProfileProviderTest.kt': 'package app.inkverse.feature.home.discovery\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertTrue\nimport org.junit.jupiter.api.Test\n\nclass HomeRecommendationProfileProviderTest {\n    private class FakeStore(\n        private val values: List<HomePreferenceInteraction>,\n    ) : HomePreferenceInteractionStore {\n        override fun getAll(): List<HomePreferenceInteraction> = values\n        override fun append(interaction: HomePreferenceInteraction): Unit = Unit\n        override fun remove(itemId: String): Unit = Unit\n        override fun clear(): Unit = Unit\n    }\n\n    @Test\n    fun profileUsesPersistedInteractionsAndExplicitWeights() {\n        val store = FakeStore(\n            listOf(\n                HomePreferenceInteraction(\n                    itemId = "source-a:manga:42",\n                    format = HomeCatalogFormat.MANGA,\n                    genreIds = setOf("action", "fantasy"),\n                    type = HomePreferenceInteractionType.READ_OR_WATCH_PROGRESS,\n                    occurredAtEpochMs = 900,\n                ),\n            ),\n        )\n\n        val profile = HomeRecommendationProfileProvider(store).getProfile(\n            nowEpochMs = 1_000,\n            explicitGenreWeights = mapOf("romance" to 5f),\n            excludedItemIds = setOf("source-b:anime:9"),\n        )\n\n        assertTrue(profile.genreWeights.getValue("action") > 0f)\n        assertEquals(5f, profile.genreWeights.getValue("romance"))\n        assertEquals(setOf("source-b:anime:9"), profile.excludedItemIds)\n        assertEquals(setOf(HomeCatalogFormat.MANGA), profile.preferredFormats)\n    }\n\n    @Test\n    fun emptyStoreProducesEmptyInferredProfile() {\n        val profile = HomeRecommendationProfileProvider(FakeStore(emptyList())).getProfile(1_000)\n        assertTrue(profile.genreWeights.isEmpty())\n        assertTrue(profile.preferredFormats.isEmpty())\n    }\n}\n'}

CHANGELOG_SECTION = '\n## INKVERSE etapa 52 — provedor do perfil de recomendação\n\n- Adicionado `HomeRecommendationProfileProvider` em `:feature:home`, que lê as interações persistidas do `HomePreferenceInteractionStore` (etapa 50) e delega o cálculo ao motor de aprendizagem `HomePreferenceLearning` (etapa 49), ligando persistência e aprendizagem sem tela nova.\n- O chamador informa o instante atual, pesos explícitos de gêneros e IDs excluídos, mantendo o resultado determinístico e testável.\n- Limite: o provedor não converte IDs internos do histórico de leitura/anime em IDs de catálogo; essa resolução continua na camada de integração, com IDs qualificados pela fonte, e a seção visual de recomendações na Home ainda depende desse ponto de composição.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None:
        print("ABORTA: CHANGELOG.md nao encontrado; nada foi escrito.")
        return 1
    if "## INKVERSE etapa 50" not in changelog or "## INKVERSE correcao 154" not in changelog:
        print("ABORTA: etapa 50/correcao 154 nao aplicadas; nada foi escrito.")
        return 1
    if "HomePreferenceInteractionStore" not in (ler("feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomePreferenceInteractionStore.kt") or ""):
        print("ABORTA: persistencia da etapa 50 ausente; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe diferente; nada foi escrito.")
            return 1
    if "## INKVERSE etapa 52" in changelog and CHANGELOG_SECTION.strip() not in changelog:
        print("ABORTA: CHANGELOG.md ja tem etapa 52 diferente; nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        if ler(rel) == conteudo:
            print(f"ja aplicado: {rel}")
        else:
            p = ROOT / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")
    if CHANGELOG_SECTION.strip() in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        texto = changelog if changelog.endswith("\n") else changelog + "\n"
        (ROOT / "CHANGELOG.md").write_text(texto + CHANGELOG_SECTION, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
