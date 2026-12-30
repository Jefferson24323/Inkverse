#!/usr/bin/env python3
# INKVERSE pacote 109 - arquitetura v6: integracao de dados do Watch.
# WatchRepositoryImpl sobre as tabelas anime existentes (sem segundo
# banco, sem schema novo), binding Metro AppScope, 3 consultas de
# leitura novas no anime.sq e dependencia data -> feature:watch.
# Construido sobre o main com pacotes 11-108; nao desfaz nada.
# Rodar de novo nao duplica. Arquivo existente e diferente aborta
# sem sobrescrever (confere tudo antes de escrever).
import pathlib
import sys

ROOT = pathlib.Path.cwd()

DOC = "# INKVERSE — Watch data integration (step 6)\n\n## Goal\n\nConnect the `feature:watch` domain contract to the anime tables already owned by the SQLDelight `data` module. The legacy anime tables remain the single source of truth; this step does not introduce a second database or alter manga tables.\n\n## Changes\n\n- `data` now depends on `feature:watch` and provides `WatchRepository` through the existing Metro `AppScope` binding mechanism.\n- `WatchRepositoryImpl` reads the anime library, anime details, episodes and continue-watching rows from SQLDelight.\n- Playback progress updates reuse `updateAnimeEpisodeProgress` and `upsertAnimeHistory`.\n- Manual watched/unwatched changes reuse `markAnimeEpisodeSeen` and `markAnimeEpisodeUnseen`.\n- Three read queries were added to `anime.sq`; no schema/table change was made, so no database migration is required.\n\n## Data behavior\n\n- `getLibrary()` returns anime rows with `favorite = 1`.\n- `getAnime()` can return a saved anime even when it is not in the library; `inLibrary` reflects the persisted favorite flag.\n- `getEpisodes()` returns persisted episodes ordered by episode number and upload date.\n- `getContinueWatching(limit)` uses the existing bounded continue-watching query and excludes completed/seen episodes according to that query's rules.\n- `saveProgress()` ignores an episode ID that does not exist, persists position/duration and refreshes the anime history row. Completion is marked at 90% when duration is known.\n- `setWatched()` changes the existing `seen` flag through the established SQLDelight queries.\n\n## Deliberate limitations\n\n- The Watch domain contract currently exposes only library/detail/episode/progress operations. Catalog search, source discovery, downloads and player launch still use the existing app flows; they are not falsely represented as migrated.\n- The feature's repository binding is now available to the app dependency graph, but this step does not replace legacy screens or player entry points.\n- `genre` is exposed as a comma-separated list, matching the current source model's string representation.\n\n## Validation\n\nThe Gradle wrapper could not start because the environment could not resolve `services.gradle.org` to download Gradle 9.9.4. Compilation and tests are therefore **not verified**. Run `./gradlew :data:compileDebugKotlin :app:compileDebugKotlin` and the relevant unit tests in an environment with the required Gradle distribution and dependencies available.\n"

IMPL = "package tachiyomi.data.watch\n\nimport app.cash.sqldelight.async.coroutines.awaitAsList\nimport app.cash.sqldelight.async.coroutines.awaitAsOneOrNull\nimport app.inkverse.feature.watch.domain.WatchAnime\nimport app.inkverse.feature.watch.domain.WatchAnimeId\nimport app.inkverse.feature.watch.domain.WatchEpisode\nimport app.inkverse.feature.watch.domain.WatchEpisodeId\nimport app.inkverse.feature.watch.domain.WatchPlaybackProgress\nimport app.inkverse.feature.watch.domain.WatchRepository\nimport app.inkverse.feature.watch.domain.WatchSourceId\nimport dev.zacsweers.metro.AppScope\nimport dev.zacsweers.metro.ContributesBinding\nimport dev.zacsweers.metro.Inject\nimport dev.zacsweers.metro.SingleIn\nimport tachiyomi.data.Database\n\n/** Bridges the Watch feature contract to the existing anime SQLDelight tables. */\n@Inject\n@SingleIn(AppScope::class)\n@ContributesBinding(AppScope::class)\nclass WatchRepositoryImpl(\n    private val database: Database,\n) : WatchRepository {\n\n    override suspend fun getLibrary(): List<WatchAnime> =\n        database.animeQueries.getWatchLibrary { id, sourceId, title, thumbnail, description, genre ->\n            WatchAnime(\n                id = WatchAnimeId(id),\n                sourceId = WatchSourceId(sourceId),\n                title = title,\n                thumbnailUrl = thumbnail,\n                description = description,\n                genres = genre.toGenres(),\n                inLibrary = true,\n            )\n        }.awaitAsList()\n\n    override suspend fun getAnime(animeId: WatchAnimeId): WatchAnime? =\n        database.animeQueries.getWatchAnimeById(animeId.value) {\n                id, sourceId, title, thumbnail, description, genre, favorite,\n            ->\n            WatchAnime(\n                id = WatchAnimeId(id),\n                sourceId = WatchSourceId(sourceId),\n                title = title,\n                thumbnailUrl = thumbnail,\n                description = description,\n                genres = genre.toGenres(),\n                inLibrary = favorite == 1L,\n            )\n        }.awaitAsOneOrNull()\n\n    override suspend fun getEpisodes(animeId: WatchAnimeId): List<WatchEpisode> =\n        database.animeQueries.getWatchEpisodes(animeId.value) {\n                id, parentAnimeId, title, number, seen, position, duration,\n            ->\n            WatchEpisode(\n                id = WatchEpisodeId(id),\n                animeId = WatchAnimeId(parentAnimeId),\n                title = title,\n                number = number,\n                isWatched = seen == 1L,\n                positionMs = position,\n                durationMs = duration,\n            )\n        }.awaitAsList()\n\n    override suspend fun getContinueWatching(limit: Int): List<Pair<WatchAnime, WatchEpisode>> {\n        if (limit <= 0) return emptyList()\n        return database.animeQueries.getAnimeContinueWatching(limit.toLong()) {\n                animeId, sourceId, animeUrl, animeTitle, thumbnail,\n                episodeId, episodeUrl, episodeTitle, episodeNumber, episodeThumbnail,\n                position, duration, watchedAt,\n            ->\n            WatchAnime(\n                id = WatchAnimeId(animeId),\n                sourceId = WatchSourceId(sourceId),\n                title = animeTitle,\n                thumbnailUrl = thumbnail,\n                description = null,\n                genres = emptyList(),\n                inLibrary = true,\n            ) to WatchEpisode(\n                id = WatchEpisodeId(episodeId),\n                animeId = WatchAnimeId(animeId),\n                title = episodeTitle,\n                number = episodeNumber,\n                isWatched = false,\n                positionMs = position,\n                durationMs = duration,\n            )\n        }.awaitAsList()\n    }\n\n    override suspend fun saveProgress(progress: WatchPlaybackProgress) {\n        val animeId = database.animeQueries\n            .getAnimeIdByEpisode(progress.episodeId.value) { it }\n            .awaitAsOneOrNull() ?: return\n        val completed = progress.durationMs > 0L &&\n            progress.positionMs >= progress.durationMs * 9 / 10\n        database.animeQueries.updateAnimeEpisodeProgress(\n            id = progress.episodeId.value,\n            positionMs = progress.positionMs,\n            durationMs = progress.durationMs,\n            seen = if (completed) 1L else 0L,\n            watchedAt = progress.updatedAtEpochMs,\n        )\n        database.animeQueries.upsertAnimeHistory(\n            animeId = animeId,\n            episodeId = progress.episodeId.value,\n            positionMs = progress.positionMs,\n            durationMs = progress.durationMs,\n            watchedAt = progress.updatedAtEpochMs,\n        )\n    }\n\n    override suspend fun setWatched(episodeId: WatchEpisodeId, watched: Boolean) {\n        if (watched) {\n            database.animeQueries.markAnimeEpisodeSeen(episodeId.value)\n        } else {\n            database.animeQueries.markAnimeEpisodeUnseen(episodeId.value)\n        }\n    }\n\n    private fun String?.toGenres(): List<String> =\n        this.orEmpty().split(',').map(String::trim).filter(String::isNotEmpty)\n}\n"

QUERIES = '\n-- INKVERSE etapa 6: contrato de leitura do dominio Watch.\n-- Consultas pequenas e explicitas para a camada de dados; as tabelas\n-- existentes continuam sendo a unica fonte de verdade.\ngetWatchLibrary:\nSELECT\n    id, source_id, title,\n    coalesce(custom_thumbnail_url, thumbnail_url) AS thumbnail_url,\n    description, genre\nFROM anime\nWHERE favorite = 1\nORDER BY title COLLATE NOCASE;\n\ngetWatchAnimeById:\nSELECT\n    id, source_id, title,\n    coalesce(custom_thumbnail_url, thumbnail_url) AS thumbnail_url,\n    description, genre, favorite\nFROM anime\nWHERE id = :animeId;\n\ngetWatchEpisodes:\nSELECT id, anime_id, name, episode_number, seen, last_position_ms, duration_ms\nFROM anime_episode\nWHERE anime_id = :animeId\nORDER BY episode_number, date_upload;\n'

CHANGELOG = '\n## INKVERSE etapa 6 — integração de dados do Watch\n\n- Implementado `WatchRepositoryImpl` no módulo `data`, usando as tabelas SQLDelight de anime já existentes.\n- Ligado o contrato `WatchRepository` ao Metro `AppScope`.\n- Adicionadas consultas de biblioteca, detalhes e episódios para o módulo Watch.\n- Progresso e estado assistido continuam usando as consultas existentes; nenhuma tabela nova ou migração foi criada.\n- A compilação permanece pendente porque o ambiente não conseguiu baixar o Gradle 9.9.4 de `services.gradle.org`.\n'

NOVOS = {
    "docs/architecture/WATCH-DATA-INTEGRATION-STEP-6.md": DOC,
    "data/src/main/java/tachiyomi/data/watch/WatchRepositoryImpl.kt": IMPL,
}

def ler(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else None

def main():
    # 1. Conferir tudo antes de escrever qualquer coisa.
    for rel, conteudo in NOVOS.items():
        atual = ler(rel)
        if atual is not None and atual != conteudo:
            print(f"ABORTA: {rel} ja existe e esta diferente; nada foi escrito.")
            return 1

    gradle_rel = "data/build.gradle.kts"
    gradle = ler(gradle_rel)
    if gradle is None:
        print(f"ABORTA: {gradle_rel} nao encontrado; nada foi escrito.")
        return 1
    ancora_gradle = "    implementation(projects.core.metro)\n"
    if "implementation(projects.feature.watch)" not in gradle:
        if gradle.count(ancora_gradle) != 1:
            print("ABORTA: ancora do data/build.gradle.kts nao e unica; nada foi escrito.")
            return 1

    sq_rel = "data/src/main/sqldelight/tachiyomi/data/anime.sq"
    sq = ler(sq_rel)
    if sq is None:
        print(f"ABORTA: {sq_rel} nao encontrado; nada foi escrito.")
        return 1
    ancora_sq = "getAllAnimeNotesForBackup:\nSELECT anime_id, note\nFROM anime_note;\n"
    if "getWatchLibrary:" not in sq:
        if sq.count(ancora_sq) != 1 or not sq.rstrip().endswith("FROM anime_note;"):
            print("ABORTA: fim do anime.sq diferente do esperado; nada foi escrito.")
            return 1

    changelog = ler("CHANGELOG.md")
    if changelog is None:
        print("ABORTA: CHANGELOG.md nao encontrado; nada foi escrito.")
        return 1
    if "## INKVERSE etapa 6" not in changelog:
        if "## INKVERSE arquitetura \u2014 etapa 5" not in changelog:
            print("ABORTA: secao da etapa 5 nao esta no CHANGELOG (pacote 108 ainda nao aplicou); nada foi escrito.")
            return 1

    # 2. Escrever.
    for rel, conteudo in NOVOS.items():
        p = ROOT / rel
        if p.exists():
            print(f"ja aplicado: {rel}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(conteudo, encoding="utf-8")
            print(f"criado: {rel}")

    if "implementation(projects.feature.watch)" in gradle:
        print(f"ja aplicado: {gradle_rel}")
    else:
        gradle = gradle.replace(
            ancora_gradle,
            ancora_gradle + "    implementation(projects.feature.watch)\n",
            1,
        )
        (ROOT / gradle_rel).write_text(gradle, encoding="utf-8")
        print(f"editado: {gradle_rel}")

    if "getWatchLibrary:" in sq:
        print(f"ja aplicado: {sq_rel}")
    else:
        (ROOT / sq_rel).write_text(sq.rstrip() + "\n" + QUERIES, encoding="utf-8")
        print(f"editado: {sq_rel}")

    if "## INKVERSE etapa 6" in changelog:
        print("ja aplicado: CHANGELOG.md")
    else:
        (ROOT / "CHANGELOG.md").write_text(
            changelog.rstrip() + "\n" + CHANGELOG, encoding="utf-8",
        )
        print("editado: CHANGELOG.md")

    print("Pacote 109 aplicado.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
