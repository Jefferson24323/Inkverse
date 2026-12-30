#!/usr/bin/env python3
# INKVERSE pacote 134 - arquitetura v31: coordenacao de pesquisa
# em multiplas fontes (provider/coordenador com supervisorScope;
# nenhuma tela muda, sem ligar extensoes concretas ainda).
# Construido sobre o main com pacotes 11-133; nao desfaz nada.
# Conferido: libs.kotlinx.coroutines.core existe no catalogo
# (kotlinx-coroutines-core 1.11.0); ancoras pos-133; linhas
# Kotlin <=120. Ajustes vs zip: a chamada do merge virou
# merge(*...toTypedArray()) - o merge e vararg Iterable e o zip
# passava uma List<List<..>> como unico argumento, o que nao
# compila; linhas em branco duplas do teste e a linha em branco
# antes do fechamento da classe removidas (formatador). Secao do
# CHANGELOG no fim, padrao das etapas. Exige etapa 30 aplicada
# antes. Rodar de novo nao duplica; arquivo diferente aborta sem
# escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()


NEW_FILES = {"docs/architecture/HOME-MULTI-SOURCE-SEARCH-STEP-31.md": '# INKVERSE — Etapa 31: coordenação de pesquisa em múltiplas fontes\n\n## Objetivo\n\nCriar uma fronteira de domínio para consultar fontes de catálogo independentes sem permitir que a falha de uma fonte interrompa as demais.\n\n## Implementação\n\n- `HomeCatalogSearchProvider`: contrato suspenso por fonte, com `sourceKey` estável.\n- `HomeCatalogProviderResult`: resultado individual, incluindo erro isolado.\n- `HomeCatalogSearchResult`: agrega itens e contadores de fontes bem-sucedidas/falhas.\n- `HomeCatalogSearchCoordinator`: executa consultas em paralelo com `supervisorScope`, normaliza a consulta, adapta os registros e mescla IDs qualificados pela fonte.\n- Cancelamentos de coroutine são propagados corretamente; exceções comuns de provedor são convertidas em resultado de falha.\n\n## Limites\n\nA etapa entrega o contrato e o coordenador. Não liga automaticamente as extensões Android existentes nem substitui `GlobalSearchViewModel`. Adaptadores concretos para fontes de mangá e anime, além da integração visual, permanecem pendentes. O resultado de cada fonte preserva a ordem dos provedores fornecidos.\n\n## Verificação\n\nForam adicionados testes para falha isolada de provedor e normalização do termo de pesquisa. A execução dos testes e a compilação Android dependem do ambiente Gradle.\n'}
EDITS = [('feature/home/build.gradle.kts', '    implementation(projects.core.common)\n}', '    implementation(projects.core.common)\n    implementation(libs.kotlinx.coroutines.core)\n}'), ('feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt', 'import java.util.Locale\n', 'import java.util.Locale\nimport kotlinx.coroutines.CancellationException\nimport kotlinx.coroutines.async\nimport kotlinx.coroutines.supervisorScope\n'), ('feature/home/src/main/kotlin/app/inkverse/feature/home/discovery/HomeDiscovery.kt', '            .filter { seen.add(it.id.trim().lowercase(Locale.ROOT)) }\n            .toList()\n    }\n}\n', '            .filter { seen.add(it.id.trim().lowercase(Locale.ROOT)) }\n            .toList()\n    }\n}\n\n/** A catalogue provider that can execute one independent search request. */\npublic interface HomeCatalogSearchProvider {\n    public val sourceKey: String\n\n    public suspend fun search(query: String): List<HomeCatalogSourceEntry>\n}\n\n/** Result of one provider request; failures are isolated from other providers. */\npublic data class HomeCatalogProviderResult(\n    val sourceKey: String,\n    val items: List<HomeCatalogItem>,\n    val errorMessage: String? = null,\n) {\n    public val succeeded: Boolean get() = errorMessage == null\n}\n\n/** Aggregated result for a multi-provider discovery request. */\npublic data class HomeCatalogSearchResult(\n    val items: List<HomeCatalogItem>,\n    val providerResults: List<HomeCatalogProviderResult>,\n) {\n    public val successfulSourceCount: Int get() = providerResults.count(HomeCatalogProviderResult::succeeded)\n    public val failedSourceCount: Int get() = providerResults.size - successfulSourceCount\n}\n\n/**\n * Runs enabled providers concurrently. A failing provider does not cancel other searches;\n * results are merged in provider order and source-qualified IDs prevent cross-source collisions.\n */\npublic class HomeCatalogSearchCoordinator {\n    public suspend fun search(\n        query: String,\n        providers: List<HomeCatalogSearchProvider>,\n    ): HomeCatalogSearchResult = supervisorScope {\n        val normalizedQuery = query.trim().take(HomeDiscoveryPolicy.MAX_QUERY_LENGTH)\n        val requests = providers.map { provider ->\n            async {\n                try {\n                    val items = HomeCatalogAdapter.adapt(provider.search(normalizedQuery))\n                    HomeCatalogProviderResult(provider.sourceKey, items)\n                } catch (exception: CancellationException) {\n                    throw exception\n                } catch (exception: Exception) {\n                    HomeCatalogProviderResult(\n                        sourceKey = provider.sourceKey,\n                        items = emptyList(),\n                        errorMessage = exception.message?.takeIf(String::isNotBlank) ?: "Falha ao consultar a fonte",\n                    )\n                }\n            }\n        }\n        val providerResults = requests.map { it.await() }\n        HomeCatalogSearchResult(\n            items = HomeCatalogAdapter.merge(*providerResults.map(HomeCatalogProviderResult::items).toTypedArray()),\n            providerResults = providerResults,\n        )\n    }\n}\n'), ('feature/home/src/test/kotlin/app/inkverse/feature/home/discovery/HomeDiscoveryTest.kt', '            HomeCatalogSourceEntry("provider", "1", "Title", format = HomeCatalogFormat.ALL)\n        }\n    }\n}\n', '            HomeCatalogSourceEntry("provider", "1", "Title", format = HomeCatalogFormat.ALL)\n        }\n    }\n\n    @Test\n    fun `coordinator keeps successful providers when another provider fails`() = kotlinx.coroutines.runBlocking {\n        val providers = listOf(\n            object : HomeCatalogSearchProvider {\n                override val sourceKey = "working"\n                override suspend fun search(query: String) = listOf(\n                    HomeCatalogSourceEntry(sourceKey, "1", "Solo Leveling", format = HomeCatalogFormat.MANHWA),\n                )\n            },\n            object : HomeCatalogSearchProvider {\n                override val sourceKey = "broken"\n                override suspend fun search(query: String): List<HomeCatalogSourceEntry> {\n                    error("provider unavailable")\n                }\n            },\n        )\n\n        val result = HomeCatalogSearchCoordinator().search(" Solo Leveling ", providers)\n\n        assertEquals(listOf("working:1"), result.items.map { it.id })\n        assertEquals(1, result.successfulSourceCount)\n        assertEquals(1, result.failedSourceCount)\n        assertEquals("provider unavailable", result.providerResults[1].errorMessage)\n    }\n\n    @Test\n    fun `coordinator caps and trims query before provider request`() = kotlinx.coroutines.runBlocking {\n        var receivedQuery = ""\n        val provider = object : HomeCatalogSearchProvider {\n            override val sourceKey = "capture"\n            override suspend fun search(query: String): List<HomeCatalogSourceEntry> {\n                receivedQuery = query\n                return emptyList()\n            }\n        }\n\n        HomeCatalogSearchCoordinator().search("  ${"x".repeat(150)}  ", listOf(provider))\n\n        assertEquals(HomeDiscoveryPolicy.MAX_QUERY_LENGTH, receivedQuery.length)\n    }\n}\n')]
CHANGELOG = '\n## INKVERSE etapa 31 — coordenação de pesquisa em múltiplas fontes\n\n- `HomeCatalogSearchProvider` é a fronteira por fonte e `HomeCatalogSearchCoordinator` consulta os provedores em paralelo com `supervisorScope`: a falha de uma fonte não cancela os resultados das outras, cancelamento propaga, a consulta é normalizada (aparada e limitada) e os resultados são mesclados por ID qualificado pela fonte.\n- Nenhuma tela muda: é a camada de orquestração pronta pra provedores; ligar as extensões/fontes concretas na interface é a próxima integração.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 30" not in changelog:
        print("ABORTA: etapa 30 nao aplicada (pacote 133); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-UNIFIED-SEARCH-STEP-30.md") is None:
        print("ABORTA: doc da etapa 30 nao existe (pacote 133); nada foi escrito.")
        return 1
    for rel, conteudo in NEW_FILES.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1
    pendentes = {}
    for rel, antigo, novo in EDITS:
        atual = pendentes.get(rel, ler(rel))
        if atual is None:
            print(f"ABORTA: {rel} nao existe; nada foi escrito.")
            return 1
        if novo in atual:
            print(f"ja aplicado: {rel}")
        elif atual.count(antigo) == 1:
            pendentes[rel] = atual.replace(antigo, novo)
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
    for rel, conteudo in pendentes.items():
        (ROOT / rel).write_text(conteudo, encoding="utf-8")
        print(f"atualizado: {rel}")
    if "etapa 31" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 134")
    return 0


if __name__ == "__main__":
    sys.exit(main())
