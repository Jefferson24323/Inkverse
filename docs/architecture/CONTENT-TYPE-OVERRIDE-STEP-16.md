# INKVERSE — Content type override (Step 16)

## What changed

Manual format selections are persisted through the existing `Manga.notes` field using a reserved marker:

- `[[INKVERSE_CONTENT_TYPE:MANGA]]`
- `[[INKVERSE_CONTENT_TYPE:MANHWA]]`
- `[[INKVERSE_CONTENT_TYPE:MANHUA]]`
- `[[INKVERSE_CONTENT_TYPE:COMIC]]`

`ReadContentTypeOverride` reads, writes, replaces, and clears this marker while preserving ordinary notes. `LibraryManga.toInkverseReadLibraryEntry()` now checks an explicit override before applying automatic classification. `LibraryViewModel.setInkverseContentType()` persists changes through the existing `UpdateManga` interactor.

## Scope and limitations

This avoids a database schema migration and avoids a second source of truth. The actual Compose edit dialog/control is not yet exposed, so the method is currently an integration entry point for the next UI step. Ordinary note text and its leading/trailing spaces are preserved; only line-break separators left by a removed marker are trimmed at the end. Backup behavior relies on the existing notes field being backed up by the project.

## Validation

Unit tests cover round-trip persistence, replacing an override, and clearing an override. Gradle compilation and tests have not been run in this environment.
