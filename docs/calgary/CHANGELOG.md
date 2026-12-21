# Calgary project changelog

## Phase 2A — 2026-12-20

- Plus 15 (fu7z-c7ar) validated; 64 skywalks that the bake extruded from the ground as street-blocking blocks removed from the City building input (city-local).
- City river pathways (qndb-27qm) merged under OSM priority (292 segments, 16.4 km); five pedestrian bridges (vchq-db2i) labelled.
- CTrain positions from the static GTFS timetable (city-local feed `ctrain-scheduled`), labelled "Scheduled, not live" in hover and About; tests for holidays and for running with all networks down.
- Opening view set in `cities/calgary/city.json`; credits list the new City layers.
- Owner-approved engine changes: opt-in `min_height` (Plus 15 drawn raised), opt-in height cap up to 255 m, edge fog scaled to the frame. Tile culling relative to ground for high-altitude cities (owner-confirmed; **candidate to contribute back upstream**). Boston/Seattle paths unchanged. Citywide 2B estimates and prerequisites in doc 10.
- Plus 15 look set to glass (LC-046); opening view corrected to face north-east toward YYC; engine-change ledger added (`ENGINE-CHANGE-LEDGER.md`).
- Engine E6: legend wording per city; Calgary legend says "Scheduled, not live". Opening view A/B candidates for the owner (B default, pending). `UPSTREAM-FEEDBACK.md` drafted (not sent).
- Opening view A1 chosen by the owner (skyline across the Bow, Calgary Tower site in frame). Found that Calgary Tower is dropped at conversion (TIN geometry); recorded as P1 candidate, not fixed.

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

## Phase 0C — 2026-12-20

- Recorded owner decisions LC-016–LC-020 (Downtown + Beltline extent, 0C approval and ceilings, tool installs, licence OPEN RISK, no river surface/level in v1); LC-021 branch base.
- Added isolated, bbox-parameterised experiments under `experiments/phase-0c/` with a provenance manifest; raw data gitignored.
- E1: City Multipatch buildings converted to the engine's building parquet schema (13,281 in extent; bake SQL compatible).
- E2: City 2 m DEM fetched by range reads (11.2 MB); CGVD28 chain established; int16 fit confirmed; base-vs-DEM distribution measured.
- E3: Calgary GTFS-rt vehicle positions contain no CTrain; Trip Updates do (predictions).
- E4: weather station suitability; E5: resource measurements and citywide extrapolation (City area 852.64 km²).
- Added [09-PHASE-0C-VALIDATION.md](09-PHASE-0C-VALIDATION.md); inventory marks technically validated sources.
- No `cities/calgary/`, engine, adapter, package/lockfile, workflow, licence, Boston or Seattle changes; no bake or deployment.

## Phase 1 — 2026-12-20
- `cities/calgary/` (PR #4): city config, registry, SWOB weather, dormant marine, city-local bake (City 3D buildings, City DEM, OSM API).

## Phase 1.1 — 2026-12-20
- Decisions LC-024 … LC-028; docs close-out for Phase 1; inventory marks Phase 1 sources.
- Attribution: About → Sources lists OSM (ODbL), Overture, OGL–City of Calgary, ECCC.
- Water: Overture water fetched again (water-only city script); inland water confirmed from OSM and checked against DEM and community boundaries.
- Extras turned off: celestrak, usgs-earthquakes, inaturalist, jpl-close-approaches; aircraft dormant pending terms.

## Phase 1.2 — 2026-12-20
- **Engine (upstream candidate):** About text configurable per city (`text.about`, `text.aboutIf`, `text.creditsIf`); Boston and Seattle unchanged (regression test). Separate commit.
- Calgary About text lists only what exists (buses, CTrain track and stations, airport weather, rivers and terrain; aircraft only when on).
- Aircraft for personal local use behind `CALGARY_AIRCRAFT_PERSONAL=1`; adsb.lol blocked; adsb.fi credit shown only when on. Decisions LC-029 … LC-032.

- Phase 2A final round: Calgary Tower TIN restored (LC-051, 4 structures only); opening view SW2 from St. Patrick's Island looking SW (LC-048). Boston/Seattle not re-baked; judged from tests only.
- Phase 2A: opening view K2 (sky behind the skyline); haze diagnosis; E7 per-city atmosphere (LC-052). Sky gradient colours left as an open question.
- Phase 2A closed: E8 sky colours per city (LC-053); K2 opening view is the default. PR #7 ready for review. Visual polish → P1 on a real GPU; all 2A screenshots are SwiftShader `mini` tier.
- LC-054: Calgary weather adapter infers snowfall, overcast and visibility while SWOB reports precipitation (past-hour total when the 10-min gauge reads 0). RUN-LOCALLY-MAC.md added.
