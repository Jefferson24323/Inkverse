# INKVERSE v35 — Discovery cover cards

## Scope

This step carries source-provided manga cover URLs into the unified discovery model and renders them in the Home discovery results.

## Data flow

`HttpSource` search result (`SManga.thumbnail_url`) → `HomeCatalogSourceEntry.coverUrl` → `HomeCatalogAdapter` → `HomeCatalogItem.coverUrl` → Coil 3 `AsyncImage` in `SecaoDescoberta`.

## Reliability

The URL is optional. Blank values are normalized to `null`, and the UI displays a neutral placeholder when a provider does not return a cover. The app does not synthesize cover URLs or claim a cover exists when metadata is absent.

## Remaining work

The result card does not yet open a detail screen. A follow-up step must define a typed navigation payload and resolve the source/content identity through the existing source and manga navigation architecture. Anime catalogue integration and remote pagination are also outside this step.
