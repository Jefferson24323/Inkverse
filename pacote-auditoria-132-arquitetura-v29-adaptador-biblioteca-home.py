#!/usr/bin/env python3
# INKVERSE pacote 132 - arquitetura v29: adaptador da biblioteca
# pro catalogo da Home (LibraryHomeCatalogAdapter no app liga os
# LibraryManga ja persistidos ao modelo de descoberta unificada;
# nenhuma tela muda, sem busca remota nem anime nesta etapa).
# Construido sobre o main com pacotes 11-131; nao desfaz nada.
# Conferido no main: ReadContentType em
# app.inkverse.feature.read (pacote do zip confere);
# ReadContentClassifier.classify(title, genres, manualOverride) e
# ReadContentTypeOverride.read(notes) com essas assinaturas;
# LibraryManga.manga e Manga id/title/source/genre/author/artist/
# notes com esses tipos; app ja depende de feature.home e
# feature.read. Ajuste vs zip: import HomeCatalogAdapter
# reordenado pro spotless (zip trazia fora de ordem). Secao do
# CHANGELOG no fim, padrao das etapas. Exige etapa 28 aplicada
# antes. Rodar de novo nao duplica; arquivo diferente aborta sem
# escrever (confere tudo antes).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

NEW_FILES = {'docs/architecture/HOME-LIBRARY-CATALOG-INTEGRATION-STEP-29.md': "# Home library catalogue integration — Step 29\n\n## Goal\n\nConnect the unified Home discovery model to a real source of application data without introducing a second catalogue database.\n\n## Implementation\n\n- Added `LibraryHomeCatalogAdapter` in the application layer.\n- It adapts existing `LibraryManga` records into `HomeCatalogSourceEntry` values and delegates stable ID construction and normalization to `HomeCatalogAdapter`.\n- Content format is resolved with the existing `ReadContentClassifier` and the explicit override stored in the existing manga notes marker (`ReadContentTypeOverride`).\n- The provider-qualified identity uses the persisted source ID and manga ID, preventing collisions between sources.\n- Invalid entries (non-positive manga/source IDs or blank titles) are omitted.\n\n## Scope and limitations\n\nThis is a real adapter for the locally persisted library, not a remote discovery provider. It does not perform network search, enumerate all remote source catalogues, or provide anime records. Anime remains a separate feature in the current application architecture and needs a dedicated repository contract before it can be merged into this catalogue safely.\n\nThe adapter preserves the existing classification policy. Ambiguous records therefore follow the classifier's current default rather than being guessed as manhwa/manhua/comic.\n\n## Validation\n\nStatic inspection confirms the adapter uses existing `LibraryManga`, `ReadContentClassifier`, `ReadContentTypeOverride`, and `HomeCatalogAdapter` contracts. Full Android compilation and unit-test execution remain required in an environment with the configured Gradle distribution and dependencies available.\n", 'app/src/main/java/eu/kanade/tachiyomi/ui/inicio/discovery/LibraryHomeCatalogAdapter.kt': "package eu.kanade.tachiyomi.ui.inicio.discovery\n\nimport app.inkverse.feature.home.discovery.HomeCatalogAdapter\nimport app.inkverse.feature.home.discovery.HomeCatalogFormat\nimport app.inkverse.feature.home.discovery.HomeCatalogItem\nimport app.inkverse.feature.home.discovery.HomeCatalogSourceEntry\nimport app.inkverse.feature.read.ReadContentType\nimport app.inkverse.feature.read.domain.ReadContentClassifier\nimport app.inkverse.feature.read.domain.ReadContentTypeOverride\nimport tachiyomi.domain.library.model.LibraryManga\n\n/**\n * Bridges the application's persisted manga library into the unified Home discovery model.\n * It deliberately adapts only records already present in the library; it does not claim to\n * fetch remote catalogue results or anime entries.\n */\nobject LibraryHomeCatalogAdapter {\n\n    fun adapt(library: Iterable<LibraryManga>): List<HomeCatalogItem> =\n        HomeCatalogAdapter.adapt(library.mapNotNull(::toSourceEntry))\n\n    private fun toSourceEntry(item: LibraryManga): HomeCatalogSourceEntry? {\n        val manga = item.manga\n        if (manga.id <= 0L || manga.title.isBlank() || manga.source <= 0L) return null\n\n        val contentType = ReadContentClassifier.classify(\n            title = manga.title,\n            genres = manga.genre.orEmpty(),\n            manualOverride = ReadContentTypeOverride.read(manga.notes),\n        )\n\n        val format = when (contentType) {\n            ReadContentType.MANGA -> HomeCatalogFormat.MANGA\n            ReadContentType.MANHWA -> HomeCatalogFormat.MANHWA\n            ReadContentType.MANHUA -> HomeCatalogFormat.MANHUA\n            ReadContentType.COMIC -> HomeCatalogFormat.COMIC\n        }\n\n        return HomeCatalogSourceEntry(\n            sourceKey = manga.source.toString(),\n            contentId = manga.id.toString(),\n            title = manga.title,\n            subtitle = manga.author ?: manga.artist,\n            format = format,\n            genreIds = manga.genre.orEmpty().toSet(),\n        )\n    }\n}\n"}
CHANGELOG = '\n## INKVERSE etapa 29 — adaptador da biblioteca pro catálogo da Home\n\n- `LibraryHomeCatalogAdapter` no app adapta os `LibraryManga` já persistidos pro modelo de descoberta unificada (`HomeCatalogSourceEntry`/`HomeCatalogAdapter`), com formato pelo `ReadContentClassifier` respeitando o override manual das anotações e ID qualificado por fonte+obra; registros inválidos (ID/fonte não positivos ou título em branco) ficam de fora.\n- Nenhuma tela muda: é adaptador da biblioteca local, sem busca remota, sem enumerar catálogos das fontes e sem anime, que precisa de contrato próprio antes de entrar no catálogo unificado.\n'

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None


def main():
    changelog = ler("CHANGELOG.md")
    if changelog is None or "etapa 28" not in changelog:
        print("ABORTA: etapa 28 nao aplicada (pacote 131); nada foi escrito.")
        return 1
    if ler("docs/architecture/HOME-CATALOG-ADAPTERS-STEP-28.md") is None:
        print("ABORTA: doc da etapa 28 nao existe (pacote 131); nada foi escrito.")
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
    if "etapa 29" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(changelog.rstrip("\n") + "\n" + CHANGELOG, encoding="utf-8")
        print("atualizado: CHANGELOG.md")
    print("OK pacote 132")
    return 0


if __name__ == "__main__":
    sys.exit(main())
