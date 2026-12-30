# Integration step 4 — legacy navigation bridge

## Purpose

Connect the new INKVERSE section vocabulary to the current navigation model without replacing existing screens prematurely.

## Mapping

| Existing top-level route | INKVERSE section | Notes |
| --- | --- | --- |
| Inicio | HOME | Existing custom home dashboard |
| Library | READ | Existing manga/comics library, currently also hosts anime library UI |
| Updates | DISCOVER | Existing updates feed |
| History | READ | Existing reading history; anime history remains available in its current flow |
| Browse | DISCOVER | Existing source and extension discovery, including anime sources |
| More | PROFILE | Existing settings and utility area; not yet a user-profile implementation |

## Important limitation

There is not yet a dedicated `WATCH` top-level destination. Anime functionality is still reachable through existing home, library, browse, history, and player flows. The bridge deliberately does not classify the generic `Browse` tab as `WATCH`, because that tab also contains manga/source discovery.

## Tests

- Navigation reducer transitions: select section, open destination, back within a stack, and back from a root destination.
- Legacy route mapping: all current top-level routes map to the intended transitional INKVERSE section.

## Next integration gate

Before adding a dedicated WATCH tab, inventory every anime entry point and player route, then decide which existing route owns each feature. Keep the current `Navigator` and result-event flows intact until equivalent behavior is covered by tests.
