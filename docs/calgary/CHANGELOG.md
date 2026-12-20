# Calgary project changelog

## Phase 0A — 2026-12-19

- Established project context, source-of-truth and approval boundaries on a dedicated discovery branch.
- Added canonical shared agent instructions and a Claude entry point without modifying inherited guidance.
- Audited multi-city selection, Seattle, GIS bakes/rendering, adapters/registries, history/SSE/rules, tests, deployment and inherited Actions.
- Added cloud readiness, compatibility/reuse analysis, data inventory, storage/deployment proposals, integrity policy and gated roadmap.
- Recorded 28 discovered, unvalidated source leads in a separate machine-readable documentation inventory; no runtime sources registered.
- Recorded actual local validation and limitations. No feature/engine/workflow/package/license/reference-city changes, installation, large download, bake or deployment.

- Pushed the discovery branch and opened [draft PR #1](https://github.com/jessalynetc/living-calgary/pull/1) against the Calgary fork main; recorded the delivery receipt. No merge performed.

Owner approval and any next-phase work remain pending. Final Git commit identifiers are supplied by delivery metadata/task report.

## Phase 0B — 2026-12-20

- Corrected status: Phase 0A PR #1 is merged into `main` (87bc045).
- Proposed downtown extent ASSUMPTION-DT-1 (10.77 km²) from official City community boundaries; Beltline listed as an option.
- Reviewed provider metadata/licences for City 3D buildings (Multipatch, CGVD28), DEM, footprints, hydrology, roads, bridges, parks, city limit, LRT, GTFS/GTFS-RT, ECCC weather/AQHI, WSC 05BH004, Open-Meteo, OSM, Overture.
- Inventory schema v2: 36 sources (24 metadata_reviewed, 1 gap, 11 out of scope); none technically validated.
- Added [08-PHASE-0B-DATA-DISCOVERY.md](08-PHASE-0B-DATA-DISCOVERY.md) with layer map, licence summary, gaps and a ranked 0C plan.
- No adapters, City Pack, engine/package/workflow changes, downloads of data files, installs, bakes or deployments.
