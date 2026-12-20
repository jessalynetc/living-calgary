# Project status

**Phase:** 0C (API and GIS technical validation, Downtown + Beltline) — experiments complete, awaiting owner review. **Next authorized phase:** none — Phase 1 not started.

## Phase history

- **0A** — merged to `main` via PR #1 (`87bc045`).
- **0B** — draft [PR #2](https://github.com/jessalynetc/living-calgary/pull/2) (`discovery/phase-0b`, `c46d03b`), **unmerged** at 0C start.
- **0C** — branch `validation/phase-0c` from `discovery/phase-0b`; draft PR targets `discovery/phase-0b` (LC-021).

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

LC-019 licence conflict (OGL vs "All rights reserved") — re-evaluate before deployment. CTrain has no observed positions. Engine terrain path is Terrarium-only at a 31.25 m grid (ENG-09). The layer CRS is declared WGS84 vs NAD83 in the metadata.

## Approval gate

Owner chooses Phase 1 layers, CTrain approach (scheduled / estimated / omit), fallback policy, engine-change scope (ENG-08–12) and whether to create `cities/calgary/`. Stop here.
