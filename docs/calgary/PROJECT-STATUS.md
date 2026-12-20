# Project status

**Phase:** 1.1 (Phase 1 close-out, water, aircraft, attribution) — draft PR open, awaiting owner review. Phase 1 merged via PR #4.

## Phase history

- **0A** — merged to `main` via PR #1 (`87bc045`).
- **0B** — draft [PR #2](https://github.com/jessalynetc/living-calgary/pull/2) (`discovery/phase-0b`, `c46d03b`), **unmerged** at 0C start.
- **0C** — branch `validation/phase-0c` from `discovery/phase-0b`; draft PR targets `discovery/phase-0b` (LC-021).

- **1** — `cities/calgary/` merged to `main` via PR #4 (`220a9c9`).
- **1.1** — branch `phase-1.1/calgary-polish` from `main`; draft PR → `main`.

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
