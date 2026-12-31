#!/usr/bin/env python3
"""INKVERSE pacote 212 - arquitetura v53.

Motor de recomendacoes personalizadas do zip
INKVERSE-arquitetura-v53 (diferenciado da v52; o resto do
zip e snapshot antigo e nao sobe): o engine compoe o
perfil aprendido das interacoes persistidas com o ranking
existente, e o RecomendacoesInicioViewModel passa a
usa-lo como entrada unica, sem mudar a secao Para voce.
Teste adaptado de kotlin.test pra JUnit Jupiter. Sem
migracao, sem apagar dado. Nunca toca
.github/workflows/. Exige o pacote 211 ja aplicado (secao
dele no CHANGELOG); antes dele, aborta sem escrever nada.
Idempotente e convergente de estado parcial.
"""

import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent

EDICOES = [('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/RecomendacoesInicioViewModel.kt', 'import app.inkverse.feature.home.discovery.HomeCatalogItem\nimport app.inkverse.feature.home.discovery.HomePreferenceInteraction\nimport app.inkverse.feature.home.discovery.HomePreferenceInteractionType\nimport app.inkverse.feature.home.discovery.HomeRecommendationPolicy\n', 'import app.inkverse.feature.home.discovery.HomeCatalogItem\nimport app.inkverse.feature.home.discovery.HomePersonalizedRecommendationEngine\nimport app.inkverse.feature.home.discovery.HomePreferenceInteraction\nimport app.inkverse.feature.home.discovery.HomePreferenceInteractionType\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/RecomendacoesInicioViewModel.kt', '    private val profileProvider =\n        HomeRecommendationProfileProvider(interactionStore)\n', '    private val profileProvider =\n        HomeRecommendationProfileProvider(interactionStore)\n    // INKVERSE pacote 212 (arquitetura v53): entrada unica\n    // do fluxo perfil aprendido -> ranking, sem duplicar a\n    // composicao que o pacote 187 fazia na mao.\n    private val recommendationEngine =\n        HomePersonalizedRecommendationEngine(profileProvider)\n'), ('app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/RecomendacoesInicioViewModel.kt', '        val ranqueadas = HomeRecommendationPolicy.rank(\n            catalogue = catalogo,\n            profile = perfil,\n            limit = MAX_CANDIDATOS,\n        )', '        val ranqueadas = recommendationEngine.recommend(\n            catalogue = catalogo,\n            nowEpochMs = System.currentTimeMillis(),\n            excludedItemIds = idsContinuar,\n            limit = MAX_CANDIDATOS,\n        )')]

NOVOS = {'feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomePersonalizedRecommendationEngine.kt': 'package app.inkverse.feature.home.discovery\n\n/**\n * Composes persisted preference learning with the deterministic recommendation policy.\n *\n * Callers must pass catalogue entries returned by real, enabled providers. The engine\n * does not fetch sources, resolve IDs, or manufacture catalogue metadata.\n */\npublic class HomePersonalizedRecommendationEngine(\n    private val profileProvider: HomeRecommendationProfileProvider,\n) {\n    /**\n     * Produces a ranked list using the latest stored interactions and optional explicit\n     * preferences. Source-qualified item IDs are preserved end-to-end.\n     */\n    public fun recommend(\n        catalogue: Iterable<HomeCatalogItem>,\n        nowEpochMs: Long,\n        explicitGenreWeights: Map<String, Float> = emptyMap(),\n        excludedItemIds: Set<String> = emptySet(),\n        limit: Int = HomeRecommendationPolicy.DEFAULT_LIMIT,\n    ): List<HomeRecommendation> {\n        require(limit >= 0) { "limit must be non-negative" }\n\n        val profile = profileProvider.getProfile(\n            nowEpochMs = nowEpochMs,\n            explicitGenreWeights = explicitGenreWeights,\n            excludedItemIds = excludedItemIds,\n        )\n\n        return HomeRecommendationPolicy.rank(\n            catalogue = catalogue,\n            profile = profile,\n            limit = limit,\n        )\n    }\n}\n', 'feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomePersonalizedRecommendationEngineTest.kt': 'package app.inkverse.feature.home.discovery\n\nimport org.junit.jupiter.api.Assertions.assertEquals\nimport org.junit.jupiter.api.Assertions.assertTrue\nimport org.junit.jupiter.api.Test\n\nclass HomePersonalizedRecommendationEngineTest {\n    private class FakeStore(\n        private val interactions: List<HomePreferenceInteraction>,\n    ) : HomePreferenceInteractionStore {\n        override fun getAll(): List<HomePreferenceInteraction> = interactions\n        override fun append(interaction: HomePreferenceInteraction) = Unit\n        override fun remove(itemId: String) = Unit\n        override fun clear() = Unit\n    }\n\n    @Test\n    fun combines_persisted_learning_with_real_source_qualified_catalogue() {\n        val store = FakeStore(\n            listOf(\n                HomePreferenceInteraction(\n                    itemId = "manga-source:42",\n                    format = HomeCatalogFormat.MANGA,\n                    genreIds = setOf("action", "fantasy"),\n                    type = HomePreferenceInteractionType.READ_OR_WATCH_PROGRESS,\n                    occurredAtEpochMs = 1_000,\n                ),\n            ),\n        )\n        val engine = HomePersonalizedRecommendationEngine(HomeRecommendationProfileProvider(store))\n        val catalogue = HomeCatalogAdapter.adapt(\n            listOf(\n                HomeCatalogSourceEntry(\n                    sourceKey = "manga-source",\n                    contentId = "42",\n                    title = "Already read",\n                    format = HomeCatalogFormat.MANGA,\n                    genreIds = setOf("action", "fantasy"),\n                ),\n                HomeCatalogSourceEntry(\n                    sourceKey = "other-source",\n                    contentId = "42",\n                    title = "Action fantasy story",\n                    format = HomeCatalogFormat.MANHWA,\n                    genreIds = setOf("action", "fantasy"),\n                ),\n                HomeCatalogSourceEntry(\n                    sourceKey = "other-source",\n                    contentId = "43",\n                    title = "Romance story",\n                    format = HomeCatalogFormat.MANHWA,\n                    genreIds = setOf("romance"),\n                ),\n            ),\n        )\n\n        val result = engine.recommend(\n            catalogue = catalogue,\n            nowEpochMs = 1_000,\n            excludedItemIds = setOf("manga-source:42"),\n        )\n\n        assertEquals(listOf("other-source:42"), result.map { it.item.id })\n        assertTrue(result.single().score > 0f)\n    }\n\n    @Test\n    fun explicit_preferences_are_applied_and_limit_is_respected() {\n        val engine = HomePersonalizedRecommendationEngine(\n            HomeRecommendationProfileProvider(FakeStore(emptyList())),\n        )\n        val catalogue = listOf(\n            HomeCatalogItem("a:1", "Anime action", format = HomeCatalogFormat.ANIME, genreIds = setOf("action")),\n            HomeCatalogItem("m:2", "Manga action", format = HomeCatalogFormat.MANGA, genreIds = setOf("action")),\n        )\n\n        val result = engine.recommend(\n            catalogue = catalogue,\n            nowEpochMs = 10,\n            explicitGenreWeights = mapOf("action" to 2f),\n            limit = 1,\n        )\n\n        assertEquals(1, result.size)\n        assertEquals("a:1", result.single().item.id)\n    }\n\n    @Test\n    fun empty_catalogue_or_profile_returns_no_invented_results() {\n        val engine = HomePersonalizedRecommendationEngine(\n            HomeRecommendationProfileProvider(FakeStore(emptyList())),\n        )\n\n        assertEquals(emptyList(), engine.recommend(emptyList(), nowEpochMs = 0))\n        assertEquals(\n            emptyList(),\n            engine.recommend(\n                listOf(HomeCatalogItem("a:1", "No signal", format = HomeCatalogFormat.ANIME)),\n                nowEpochMs = 0,\n            ),\n        )\n    }\n}\n', 'docs/architecture/HOME-PERSONALIZED-RECOMMENDATIONS-STEP-53.md': '# Recomendações personalizadas — etapa 53\n\n## Objetivo\n\nA etapa 53 compõe o perfil aprendido a partir das interações persistidas com o\nranking de recomendações já existente. O novo `HomePersonalizedRecommendationEngine`\né a entrada única para esse fluxo: recebe um catálogo real, solicita o perfil atual\nao `HomeRecommendationProfileProvider` e delega a ordenação ao\n`HomeRecommendationPolicy`.\n\n## Fluxo\n\n1. Fontes reais entregam `HomeCatalogSourceEntry`.\n2. `HomeCatalogAdapter` converte os registros em `HomeCatalogItem`, preservando\n   IDs qualificados por fonte (`sourceKey:contentId`).\n3. O engine consulta as interações persistidas e constrói o perfil no instante\n   informado pelo chamador.\n4. `HomeRecommendationPolicy` pontua apenas itens presentes no catálogo recebido.\n5. IDs excluídos são removidos e o limite solicitado é respeitado.\n\n## Garantias e limites\n\n- Não cria títulos, capas, gêneros ou IDs fictícios.\n- Não mistura IDs iguais de fontes diferentes quando os IDs foram adaptados\n  pelo `HomeCatalogAdapter`.\n- Mantém o cálculo determinístico: o relógio é fornecido pelo chamador.\n- Não realiza consultas de rede nem acessa fontes diretamente.\n- Não grava novas interações; a coleta deve continuar sendo feita pelos pontos\n  reais de abertura/leitura/visualização do aplicativo.\n- No main atual a seção visual já consome recomendações reais\n  (pacote 187, novidades da biblioteca ranqueadas pelo perfil).\n  O pacote 212 ligou o `RecomendacoesInicioViewModel` neste\n  engine como entrada única do fluxo, sem mudar o que a tela\n  mostra: mesmos candidatos reais, mesmas exclusões (o que já\n  está no Continuar) e mesmo limite.\n\n## Testes adicionados\n\n- Combinação de interações persistidas, IDs qualificados e exclusões.\n- Preferências explícitas e limite de resultados.\n- Ausência de resultados quando não há catálogo ou sinais de preferência.\n\nOs testes foram adicionados ao módulo `feature:home` (adaptados\nde `kotlin.test` pra JUnit Jupiter, padrão do projeto). A\ncompilação é confirmada no Montar INKVERSE, não localmente.\n'}

SECAO_CHANGELOG = '\n## INKVERSE pacote 212 — motor de recomendações personalizadas (arquitetura v53)\n\nZip `INKVERSE-arquitetura-v53` diferenciado da v52: só o\n`HomePersonalizedRecommendationEngine` novo, o teste dele e\no doc da etapa 53 (o resto do zip é snapshot antigo e não\nsubiu). O engine compõe o perfil aprendido das interações\npersistidas com o ranking existente, preservando IDs\nqualificados por fonte, exclusões e limite, sem inventar\ncatálogo. O `RecomendacoesInicioViewModel` (pacote 187)\npassou a usar o engine como entrada única, sem mudar o que\na seção Para você mostra. Teste adaptado de `kotlin.test`\npra JUnit Jupiter. Sem migração, sem apagar dado. Doc em\n`docs/architecture/HOME-PERSONALIZED-RECOMMENDATIONS-STEP-53.md`.\nNOVIDADES pt/en anotado.\n'

NOVIDADE_PT = '- As recomendações do Início ficaram com o motor organizado por dentro: o perfil do que você lê e assiste e o ranking das novidades agora passam por um caminho só, sem mudar o que aparece na seção Para você.\n'

NOVIDADE_EN = '- Home recommendations got their engine organized inside: your reading and watching profile and the new-releases ranking now go through a single path, without changing what shows in the For you section.\n'

def ler(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def main():
    texto_changelog = ler("CHANGELOG.md")
    if "## INKVERSE pacote 211" not in texto_changelog:
        print(
            "Pacote 212 aguardando: o pacote 211 ainda nao "
            "aplicou (secao dele ausente no CHANGELOG). "
            "Nada foi escrito; rode de novo depois do 211."
        )
        return 1

    arquivos = {}
    for caminho, antigo, novo in EDICOES:
        texto = arquivos.get(caminho)
        if texto is None:
            texto = ler(caminho)
        if novo in texto:
            arquivos[caminho] = texto
            continue
        if texto.count(antigo) != 1:
            print(
                "Pacote 212 abortado: ancora nao unica ou "
                "ausente em " + caminho + ": " + antigo[:80]
            )
            return 1
        arquivos[caminho] = texto.replace(antigo, novo, 1)

    for caminho, conteudo in NOVOS.items():
        alvo = RAIZ / caminho
        if alvo.exists():
            if alvo.read_text(encoding="utf-8") != conteudo:
                print(
                    "Pacote 212 abortado: arquivo novo ja "
                    "existe diferente: " + caminho
                )
                return 1
            continue
        arquivos[caminho] = conteudo

    if "## INKVERSE pacote 212" not in texto_changelog:
        arquivos["CHANGELOG.md"] = (
            texto_changelog.rstrip("\n") + "\n" + SECAO_CHANGELOG
        )

    novidades = ler("NOVIDADES.md")
    if NOVIDADE_PT not in novidades:
        if novidades.count("### O que melhorou\n") != 1:
            print("Pacote 212 abortado: NOVIDADES sem ancora pt.")
            return 1
        novidades = novidades.replace(
            "### O que melhorou\n",
            "### O que melhorou\n" + NOVIDADE_PT,
            1,
        )
    if NOVIDADE_EN not in novidades:
        if novidades.count("### What improved\n") != 1:
            print("Pacote 212 abortado: NOVIDADES sem ancora en.")
            return 1
        novidades = novidades.replace(
            "### What improved\n",
            "### What improved\n" + NOVIDADE_EN,
            1,
        )
    arquivos["NOVIDADES.md"] = novidades

    for caminho, texto in arquivos.items():
        alvo = RAIZ / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
    print(
        "Pacote 212 aplicado: motor de recomendacoes "
        "personalizadas da arquitetura v53."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
