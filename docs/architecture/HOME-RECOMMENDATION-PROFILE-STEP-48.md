# Home recommendation profile — Step 48

## Purpose

Build a transparent recommendation profile from interactions that have already been resolved to source-qualified `HomeCatalogItem` IDs.

## Design

- `HomeRecommendationProfileFactory.fromInteractions` accepts the current catalogue and the IDs of items the user actually opened.
- Interaction IDs are normalized and matched against source-qualified catalogue IDs. Unknown IDs are ignored.
- Genres found on interacted catalogue items receive a baseline weight. Explicit user genre weights override that baseline.
- Preferred formats are inferred from interaction frequency, with deterministic tie-breaking and a configurable maximum.
- Explicit exclusions are normalized and preserved for `HomeRecommendationPolicy`.

## Important integration boundary

The factory does not equate database IDs from reading/watch history with catalogue IDs. A caller must provide a trustworthy mapping from progress records to source-qualified catalogue IDs. This prevents accidental cross-source collisions and fabricated preference signals.

## Validation

Unit tests cover interaction normalization, genre and format inference, explicit-weight precedence, exclusions, format limits, and invalid limits. Full Gradle/Android build validation remains a CI task.
