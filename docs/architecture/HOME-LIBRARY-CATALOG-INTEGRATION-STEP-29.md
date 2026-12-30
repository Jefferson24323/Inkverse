# Home library catalogue integration — Step 29

## Goal

Connect the unified Home discovery model to a real source of application data without introducing a second catalogue database.

## Implementation

- Added `LibraryHomeCatalogAdapter` in the application layer.
- It adapts existing `LibraryManga` records into `HomeCatalogSourceEntry` values and delegates stable ID construction and normalization to `HomeCatalogAdapter`.
- Content format is resolved with the existing `ReadContentClassifier` and the explicit override stored in the existing manga notes marker (`ReadContentTypeOverride`).
- The provider-qualified identity uses the persisted source ID and manga ID, preventing collisions between sources.
- Invalid entries (non-positive manga/source IDs or blank titles) are omitted.

## Scope and limitations

This is a real adapter for the locally persisted library, not a remote discovery provider. It does not perform network search, enumerate all remote source catalogues, or provide anime records. Anime remains a separate feature in the current application architecture and needs a dedicated repository contract before it can be merged into this catalogue safely.

The adapter preserves the existing classification policy. Ambiguous records therefore follow the classifier's current default rather than being guessed as manhwa/manhua/comic.

## Validation

Static inspection confirms the adapter uses existing `LibraryManga`, `ReadContentClassifier`, `ReadContentTypeOverride`, and `HomeCatalogAdapter` contracts. Full Android compilation and unit-test execution remain required in an environment with the configured Gradle distribution and dependencies available.
