# INKVERSE navigation shell

## Purpose

`feature:home` owns the framework-agnostic navigation state shared by the main app shell. It does not replace the existing Navigation 3 graph in `app` and does not directly launch reader or player activities.

## Main sections

- `HOME`: cross-catalogue dashboard.
- `READ`: manga, manhwa, manhua and comics.
- `WATCH`: anime and video experiences.
- `DISCOVER`: cross-catalogue discovery.
- `PROFILE`: user preferences and reading/watching statistics.

## State transitions

`InkverseNavigationState` stores the selected top-level section and a lightweight feature-owned back stack. `reduceInkverseNavigation` is a pure reducer and can be unit-tested without Android or Compose.

Feature destinations are represented by `InkverseDestination(section, key, contentId)`. The `key` is owned by the feature and must be treated as an opaque identifier by the shell. A feature adapter in `app` is responsible for translating destinations into the existing Navigation 3 routes or legacy events.

## Integration boundary

This stage adds the shared contract only. Existing Navigation 3 routes, manga reader, anime screens and player remain authoritative and unchanged. Do not route a destination to a placeholder screen. The next integration step should add adapters in `app`, then migrate one section at a time with regression checks.

## Back behavior

`Back` removes the last feature destination. When the stack becomes empty, the selected section returns to `HOME`. Platform back handling and predictive-back behavior remain owned by the app shell.
