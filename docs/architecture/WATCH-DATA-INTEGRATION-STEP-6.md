# INKVERSE — Watch data integration (step 6)

## Goal

Connect the `feature:watch` domain contract to the anime tables already owned by the SQLDelight `data` module. The legacy anime tables remain the single source of truth; this step does not introduce a second database or alter manga tables.

## Changes

- `data` now depends on `feature:watch` and provides `WatchRepository` through the existing Metro `AppScope` binding mechanism.
- `WatchRepositoryImpl` reads the anime library, anime details, episodes and continue-watching rows from SQLDelight.
- Playback progress updates reuse `updateAnimeEpisodeProgress` and `upsertAnimeHistory`.
- Manual watched/unwatched changes reuse `markAnimeEpisodeSeen` and `markAnimeEpisodeUnseen`.
- Three read queries were added to `anime.sq`; no schema/table change was made, so no database migration is required.

## Data behavior

- `getLibrary()` returns anime rows with `favorite = 1`.
- `getAnime()` can return a saved anime even when it is not in the library; `inLibrary` reflects the persisted favorite flag.
- `getEpisodes()` returns persisted episodes ordered by episode number and upload date.
- `getContinueWatching(limit)` uses the existing bounded continue-watching query and excludes completed/seen episodes according to that query's rules.
- `saveProgress()` ignores an episode ID that does not exist, persists position/duration and refreshes the anime history row. Completion is marked at 90% when duration is known.
- `setWatched()` changes the existing `seen` flag through the established SQLDelight queries.

## Deliberate limitations

- The Watch domain contract currently exposes only library/detail/episode/progress operations. Catalog search, source discovery, downloads and player launch still use the existing app flows; they are not falsely represented as migrated.
- The feature's repository binding is now available to the app dependency graph, but this step does not replace legacy screens or player entry points.
- `genre` is exposed as a comma-separated list, matching the current source model's string representation.

## Validation

The Gradle wrapper could not start because the environment could not resolve `services.gradle.org` to download Gradle 9.9.4. Compilation and tests are therefore **not verified**. Run `./gradlew :data:compileDebugKotlin :app:compileDebugKotlin` and the relevant unit tests in an environment with the required Gradle distribution and dependencies available.
