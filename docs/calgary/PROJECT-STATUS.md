# Project status

**Phase:** 2A (Calgary character: Plus 15, river pathways/bridges, scheduled CTrain, opening view) — PR #7 → `main` **ready for review**, not merged; stopped at the Phase 2A gate. Phases 1.1 (PR #5) and 1.2 (PR #6, `f8989be`) merged.

## Phase history

- **0A** — merged to `main` via PR #1 (`87bc045`).
- **0B** — draft [PR #2](https://github.com/jessalynetc/living-calgary/pull/2) (`discovery/phase-0b`, `c46d03b`), **unmerged** at 0C start.
- **0C** — branch `validation/phase-0c` from `discovery/phase-0b`; draft PR targets `discovery/phase-0b` (LC-021).

- **1** — `cities/calgary/` merged to `main` via PR #4 (`220a9c9`).
- **1.1** — branch `phase-1.1/calgary-polish` from `main`; draft PR → `main`.

- **1.1 / 1.2** — merged via PR #5 and PR #6 (`f8989be`).
- **2A** — branch `phase-2a/calgary-character` from `f8989be`; draft PR → `main`. Details in [10](10-PHASE-2A-CALGARY-CHARACTER.md).

## Phase 2A results

| Item | Status | Result |
|---|---|---|
| T1 Plus 15 | Done | 85 walkways raised with `min_height` (E2), A glass (LC-046), 64 duplicates removed |
| T2 River pathways + bridges | Done | 292 City segments (16.4 km) fill OSM gaps; 5 pedestrian bridges labelled |
| T3 CTrain timetable | Done | Scheduled from GTFS, "Scheduled, not live" (E6); runs with all networks down |
| T4 Opening view | Done | K2 from over St. Patrick's Island looking SW (az 254, tilt 6): river bend in front, skyline and Calgary Tower against the sky (LC-048). Owner will review the screenshot again |
| T5 Citywide pre-check | Done (estimates only) | Table above; the 2B bake needs owner approval (MUST ASK) |
| Landmarks | Done for TIN only | Calgary Tower (observation deck) and 3 other TIN structures restored (LC-051) |
| Haze / sky | Done | Diagnosis (LC-052); E7 atmosphere; E8 sky colours (LC-053) |
| E1 About text | Done | Default off |
| E2 `min_height` | Done | Default off |
| E3 `max_height` up to 255 | Done | Default 120 |
| E4 Edge fog scales with frame | Done | Frames of 20 km and more unchanged |
| E5 Culling from the ground | Done | Only where ground > 500 m; upstream candidate |
| E6 Legend wording | Done | Default off |
| E7 Atmosphere (fog, fog colour, exposure) | Done | Default off, regression test |
| E8 Sky keyframe colours | Done | Default off, regression test |

### Moved to P1 / P2

| Item | Where | Note |
|---|---|---|
| Visual polish on a real GPU (quality tier `high`, AO, real exposure and colour) | P1 | Owner reviews on their own computer first. All 2A screenshots use SwiftShader on the `mini` tier |
| Tiers for every building (`--parts` + `min_height`) | P1 | ESTIMATE: tiles 4.2 MB → about 8–12 MB, not measured |
| Plus 15 night glow | P1 | Engine change (LC-046) |
| Saturation per city | P1 if needed | Not added in 2A: the sky colours were enough (LC-053) |
| Calgary Tower antenna (≈22 m, < 2.2 m²) | P1 | Below the bake's 12 m² footprint minimum |
| Rockies / distant terrain | P2 | Not in 2A |
| Citywide bake (2B) | 2B, MUST ASK | Host, storage and geofabrik decisions open (LC-024) |
| Public deployment | Blocked | City OGL in writing (LC-027); adsb.fi permission (LC-030) |

## Phase 1 / 1.1 results

| Item | Result |
|---|---|
| City pack | `cities/calgary/`: Downtown + Beltline, America/Edmonton, metric; registry for every adapter |
| Buildings (ENG-08) | City 3D Buildings, 19,863 footprints in bake frame, city-local recipe, no engine change |
| Terrain (ENG-09) | City 2 m DEM → 10 m grid, 100 % coverage of the frame; grid not refined (LC-024) |
| Streets/parks/LRT | OSM API bbox tiles, contributor data stripped |
| Water | Static shapes from OSM (Bow, Elbow, Prince's Island Lagoon …), 4 m below banks on the DEM; Overture water fetched (ocean-only in engine) (LC-028) |
| Buses | Live, 79–98 vehicles observed |
| Weather | ECCC SWOB, labelled Calgary Int'l 8.6 km NE |
| Aircraft | BLOCKED on data terms (LC-026), dormant |
| Extras | celestrak, usgs-earthquakes, inaturalist, jpl-close-approaches dormant (LC-025) |
| Attribution | About → Sources: OSM (ODbL), Overture, OGL–City of Calgary, ECCC |

## Phase 0C results ([09](09-PHASE-0C-VALIDATION.md))

| Exp | Result |
|---|---|
| E1 3D buildings → engine schema | PASS — 13,281 structures, roof z to 1289.40 m, 2 unreadable, 385 repaired, 100 % bake-SQL readable; ~1.2 m systematic offset vs roof outlines (OPEN QUESTION) |
| E2 DEM + datum | PASS — 11.2 MB transfer; CGVD28 1036–1099 m; base-vs-DEM median +0.03 m, 92.8 % within ±0.3 m; no CGVD2013 conversion needed for v1 |
| E3 CTrain in GTFS-rt | FAIL for CTrain (0 rail vehicles in 30 polls; buses 100 % joined); CTrain present only in Trip Updates (predictions) |
| E4 Weather | PARTIAL — nearest station 8.6 km (1-min cadence), none in extent |
| E5 Resources | Measured per experiment; citywide E1 measured directly; DEM/tile figures ESTIMATE |

Regression: Boston and Seattle typecheck/test/build pass after `npm ci` (see [usage](VIBE-CODING-USAGE.md#phase-0c-validation)).

## Open risks

LC-027: no public deployment until the City confirms OGL coverage of 3D Buildings and DEM. Aircraft source terms (LC-026). LC-019 licence conflict (OGL vs "All rights reserved") — re-evaluate before deployment. CTrain has no observed positions. Engine terrain path is Terrarium-only at a 31.25 m grid (ENG-09). The layer CRS is declared WGS84 vs NAD83 in the metadata.

## Approval gate

Owner reviews Phase 1.1 PR, decides aircraft source (LC-026). Stop here.
