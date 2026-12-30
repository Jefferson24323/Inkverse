# Watch / Player boundary — Step 7

## What this step adds

- `WatchPlaybackSnapshot`: validated, engine-neutral playback readings.
- `WatchPlaybackPolicy`: common resume and 90% completion rules.
- Conversion from a snapshot to `WatchPlaybackProgress`.
- Unit tests for completion, resume bounds and progress conversion.

## Important integration status

This step establishes the contract and policy only. It does **not** yet inject
`WatchRepository` into `PlayerActivity` or replace the existing `AnimeBanco`
persistence path. The existing MPV player continues to own playback and its
current save path remains unchanged, avoiding a risky duplicate-write migration.

## Next integration task

Add an app-layer adapter that receives MPV position/duration snapshots and calls
`WatchRepository.saveProgress` off the main thread. Preserve anonymous-mode
behavior, Chromecast readings, download cleanup and current episode-advance logic.
Only after parity tests should the legacy `AnimeBanco.salvarProgresso` call be
removed or redirected.

## Validation

Tests are added but have not been executed in this environment. A full Android
Gradle build is still required before treating this change as compile-verified.
