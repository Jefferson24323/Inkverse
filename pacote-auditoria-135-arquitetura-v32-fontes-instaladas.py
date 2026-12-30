#!/usr/bin/env python3
# INKVERSE pacote 135 - arquitetura v32: adaptador de pesquisa
# para fontes instaladas (InstalledSourceHomeSearchProvider +
# Factory sobre HttpSource/SourceManager; nenhuma tela muda,
# ainda falta injetar num ViewModel/rota de descoberta).
# Construido sobre o main com pacotes 11-134; nao desfaz nada.
# Conferido no main: HttpSource.id (Long), getSearchManga
# suspend (Source), getFilterList, MangasPage.mangas; SManga
# title/url String, author/artist String?, genre String?
# (deprecado, so aviso) e genres List<String>;
# SourceManager.getOnlineSources() suspend List<HttpSource> e
# Source.name; ReadContentClassifier.classify(title, genres)
# com manualOverride opcional (default null); imports ja em
# ordem spotless; linhas Kotlin <=120 (maior 108). Arquivos
# novos verbatim do zip, sem ajuste. Secao do CHANGELOG no
# fim, padrao das etapas. Exige etapa 31 aplicada antes.
# Rodar de novo nao duplica; arquivo diferente aborta sem
# escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()


NEW_FILES = {'docs/architecture/HOME-REAL-SOURCE-SEARCH-STEP-32.md': '# INKVERSE — Etapa 32: adaptador de pesquisa para fontes instaladas\n\n## Implementação\n\n- Adicionado `InstalledSourceHomeSearchProvider`, que executa a pesquisa de uma `HttpSource` instalada usando a API nativa `getSearchManga`.\n- Os resultados são convertidos para `HomeCatalogSourceEntry`, preservando a identidade da fonte e a URL relativa do item como identificador dentro da fonte.\n- Gêneros e autoria são transportados para o modelo unificado; a classificação de formato reutiliza `ReadContentClassifier`.\n- Adicionado `InstalledSourceHomeSearchProviderFactory`, que obtém as fontes online atualmente carregadas por `SourceManager`.\n- A chamada de rede ocorre em `Dispatchers.IO`.\n\n## Limites\n\n- Esta etapa entrega o adaptador e a fábrica; ainda é necessário injetá-los em um ViewModel/rota de descoberta para expor a pesquisa na interface.\n- A classificação usa os metadados fornecidos pela fonte e as regras existentes. Não garante classificação perfeita quando os metadados são incompletos.\n- Animes não são incluídos: `SourceManager.getOnlineSources()` fornece fontes de catálogo de mangás (`HttpSource`), não um catálogo de anime.\n- Não foi executada compilação Android nem teste instrumentado nesta etapa.\n', 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/InstalledSourceHomeSearchProvider.kt': "package eu.kanade.tachiyomi.ui.inicio.discovery\n\nimport app.inkverse.feature.home.discovery.HomeCatalogFormat\nimport app.inkverse.feature.home.discovery.HomeCatalogSearchProvider\nimport app.inkverse.feature.home.discovery.HomeCatalogSourceEntry\nimport app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadContentClassifier\nimport eu.kanade.tachiyomi.source.online.HttpSource\nimport kotlinx.coroutines.Dispatchers\nimport kotlinx.coroutines.withContext\nimport tachiyomi.domain.source.service.SourceManager\n\n/** Searches one installed online catalogue source and adapts its results to Home discovery. */\nclass InstalledSourceHomeSearchProvider(\n    private val source: HttpSource,\n) : HomeCatalogSearchProvider {\n\n    override val sourceKey: String = source.id.toString()\n\n    override suspend fun search(query: String): List<HomeCatalogSourceEntry> = withContext(Dispatchers.IO) {\n        if (query.isBlank()) return@withContext emptyList()\n\n        source.getSearchManga(1, query, source.getFilterList()).mangas.mapNotNull { manga ->\n            val title = manga.title.trim()\n            val contentId = manga.url.trim()\n            if (title.isEmpty() || contentId.isEmpty()) return@mapNotNull null\n\n            val genres = manga.genres.ifEmpty { manga.genre?.split(',').orEmpty() }\n            val contentType = ReadContentClassifier.classify(\n                title = title,\n                genres = genres,\n            )\n            val format = when (contentType) {\n                ReadContentType.MANGA -> HomeCatalogFormat.MANGA\n                ReadContentType.MANHWA -> HomeCatalogFormat.MANHWA\n                ReadContentType.MANHUA -> HomeCatalogFormat.MANHUA\n                ReadContentType.COMIC -> HomeCatalogFormat.COMIC\n            }\n\n            HomeCatalogSourceEntry(\n                sourceKey = sourceKey,\n                contentId = contentId,\n                title = title,\n                subtitle = manga.author ?: manga.artist,\n                format = format,\n                genreIds = genres.toSet(),\n            )\n        }\n    }\n}\n\n/** Builds providers only from online sources currently loaded by the application's SourceManager. */\nclass InstalledSourceHomeSearchProviderFactory(\n    private val sourceManager: SourceManager,\n) {\n    suspend fun create(): List<HomeCatalogSearchProvider> = sourceManager.getOnlineSources()\n        .sortedBy { it.name.lowercase() }\n        .map(::InstalledSourceHomeSearchProvider)\n}\n"}
CHANGELOG = '\n## INKVERSE etapa 32 — adaptador de pesquisa para fontes instaladas\n\n- `InstalledSourceHomeSearchProvider` pesquisa uma `HttpSource` instalada pela API nativa `getSearchManga` (rede em `Dispatchers.IO`) e converte os resultados pra `HomeCatalogSourceEntry`, com identidade qualificada pela fonte, gêneros, autoria e formato pelo `ReadContentClassifier`.\n- `InstalledSourceHomeSearchProviderFactory` obtém as fontes online carregadas pelo `SourceManager`.\n- Nenhuma tela muda: ainda falta injetar o adaptador num ViewModel/rota de descoberta; anime não entra, pois `getOnlineSources()` fornece fontes de mangá.\n'


def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 31" not in changelog:
        print("ABORTA: etapa 31 nao aplicada (pacote 134); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-MULTI-SOURCE-SEARCH-STEP-31.md") is None:
        print("ABORTA: doc da etapa 31 nao existe (pacote 134); nada foi escrito.")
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
    if "etapa 32" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 135")
    return 0


if __name__ == "__main__":
    sys.exit(main())
