# Phase 0C — API and GIS technical validation (Downtown + Beltline)

**Status:** experiments complete; awaiting owner review at the Phase 0C gate. **Date:** 2026-12-20 (UTC). **Branch:** `validation/phase-0c` from `discovery/phase-0b` @ `c46d03b` (PR #2 unmerged at start; LC-021).
**Extent (DECISION LC-016):** WGS84 S 51.0280 / W −114.1000 / N 51.0610 / E −114.0340, 16.99 km² (GRS80 geodesic, measured).

Labels: **FACT** (measured here, cited to a script/result file), **ESTIMATE** (extrapolated; assumptions stated), **ASSUMPTION**, **OPEN QUESTION**, **DECISION** (owner). Scripts live in [`experiments/phase-0c/`](../../experiments/phase-0c/). Every script takes `--bbox S W N E`, and raw/intermediate data goes to the gitignored `experiments/phase-0c/_work/`. Aggregate results (no raw data, no vehicle identifiers) are in [`results/`](../../experiments/phase-0c/results/). Sources, retrieval times, sizes, SHA-256 and licences are in [`manifest.json`](../../experiments/phase-0c/manifest.json). Raw data is **not** committed (LC-019).

Environment: Claude Code cloud, `living-calgary` environment (no allowlist changes in 0C), 4 vCPU, 15 GiB RAM. Tools are listed in LC-018. Resource figures come from `/usr/bin/time -v` (wall time, max RSS).

## Summary

| Exp | Objective | Result |
|---|---|---|
| E1 | Multipatch → engine building input | **PASS** (one systematic ~1.2 m horizontal offset vs roof outlines → OPEN QUESTION) |
| E2 | DEM + vertical datum chain + int16 fit | **PASS** (no CGVD2013 conversion needed for v1; grids identified, not fetched) |
| E3 | CTrain in GTFS-rt vehicle positions | **FAIL for CTrain** (0 rail vehicles in 30 polls); buses PASS |
| E4 | Weather station suitability | **PARTIAL** (no station in extent; nearest 8.6 km, 1-min cadence) |
| E5 | Resource measurements + citywide extrapolation | **PASS** (citywide E1 conversion measured directly; DEM/tiles ESTIMATE) |
| Visual smoke | Render buildings + terrain | **SKIPPED**. The bake and renderer need `cities/calgary/city.json`, and creating `cities/calgary/` requires owner approval |

## E1 — 3D building conversion

**Objective.** Convert the City's Multipatch buildings into the format the engine requires, clipped to the bbox.

**Method.** FACT: the engine has no mesh importer. `tools/bake/bake.py` (~l.394) reads `.geo/overture/building.parquet` (`height, num_floors, min_height, roof_shape, subtype, class, has_parts, name, wkb`) and extrudes each footprint from its own terrain height. [`e1_fetch.py`](../../experiments/phase-0c/e1_fetch.py) downloads `Buildings_3D.gdb.zip`, the only Multipatch artefact (368,822,316 B, SHA-256 `74dbc282…0e01`, ceiling 400 MB). [`e1_buildings.py`](../../experiments/phase-0c/e1_buildings.py) reads it with GDAL OpenFileGDB and, for each structure, does the following:
- Takes the footprint as the 2D union of the non-vertical faces.
- Sets `height` = max face z − `GRD_ELEV_MIN_Z` (relative, so the vertical datum cancels).
- Reprojects to WGS84 and repairs invalid polygons with `make_valid`.
- Writes the bake schema, plus diagnostic columns (`ground_z_cgvd28`, `roof_z_cgvd28`, `stage`, `struct_id`).

With `--parts` it also writes one footprint per roof tier (faces grouped by 0.5 m of roof height) so stepped towers keep their tiers. [`e1_align.py`](../../experiments/phase-0c/e1_align.py) compares the footprints with the City's independent 2D roof outlines (`uc4c-6kbd`). [`e1_engine_read.py`](../../experiments/phase-0c/e1_engine_read.py) runs the bake's exact SQL against the output.

**Results (FACT, `_work/e1/*.json`):**

| Check | Value |
|---|---|
| Layer | `Buildings3D_2023January3`, 457,474 features citywide; declared CRS `Calgary_3TM_WGS_1984_W114` (WGS84 datum) — metadata PDF says NAD83 3TM (OPEN QUESTION E1-Q1) |
| Read inside bbox filter | 13,454 |
| **Kept** | **13,281** |
| Dropped | 171 centroid outside bbox (filter-margin, expected); **2 unreadable geometry** (GEOS exception on WKB parse) |
| Invalid after transform → repaired | 385 → 385 (`make_valid`), 0 unrepairable |
| Ground z (CGVD28) | 1033.11 – 1098.56 m |
| Roof z (CGVD28) | 1042.72 – **1289.40 m** (expected ~1034–1289 ✔) |
| Relative height | min 1.29, median 6.62, p99 71.57, **max 243.16 m** |
| Roof tiers (`--parts`) | 37,669 tier footprints (369 invalid; 9,793 < 12 m² would be skipped by the bake) |
| Citywide run (same script, City bounds) | 457,299 read → 454,082 kept; dropped 20 unreadable, 3,165 non-positive height, 32 unrepairable; 13,730 invalid → 13,698 repaired; **1 `GRD_ELEV_MIN_Z = −32767` sentinel** (found only citywide; now treated as missing → mesh minimum); heights max 243.16 m; roof z max 1300.02 m |
| Bake SQL compatibility | per-building file: 13,281/13,281 rows decode, valid, polygonal; 3 have height ≤ 2 m (bake would fall back to OSM height); 14 < 12 m² skipped by bake |
| Alignment vs official roof outlines | 96.37 % of 3D footprints overlap an outline (482 unmatched); IoU p10/p50/p90 = 0.50/0.70/0.83; centroid offset p50 1.25 m, p90 2.60 m, p99 27.4 m; 88.1 % ≤ 2 m |
| Systematic shift | median vector 3D→outline **dx −0.99 m E, dy +0.73 m N** (~1.23 m) — identical whether the layer is read as WGS84-3TM or EPSG:3776, because PROJ falls back to a null NAD83↔WGS84 shift without grids |

Interpretation: ASSUMPTION — the ~1.2 m shift fits NAD83(original) vs WGS84/CSRS realisation differences in Alberta (EPSG lists NAD83→WGS84 at 1.5–4 m accuracy). Capture method (LiDAR roof planes vs photogrammetric roof edges) could also contribute. It is not resolved without the NTv2 grid (cdn.proj.org, not on the allowlist). It is below the visual scale of the engine's 1/16 m-quantised but ~31 m terrain grid. The p99 27 m tail is consistent with relief displacement of tall towers in aerial roof outlines and one-to-many splits.

**Resources (FACT):** conversion 33.2 s wall, 256 MB max RSS with the bulk Parquet writer (first run 94.1 s with a row-by-row writer, now replaced); alignment 4.8 s, 138 MB; outputs 2.86 MB (per-building parquet) + 5.46 MB (tiers).

## E2 — Terrain + height datum

**Objective.** Fetch a DEM covering the bbox, establish the CGVD28 → engine height chain, and check the int16 limit.

**Method.** [`e2_fetch_dem.py`](../../experiments/phase-0c/e2_fetch_dem.py) indexes all 574 ATS-section ASCII grids in the official 1,593,508,367 B zip by **HTTP range reads**, extracts only the intersecting ones, and mosaics them into a GeoTIFF clip in EPSG:3776 (CGVD28). [`zip_sizes.py`](../../experiments/phase-0c/zip_sizes.py) measures the compressed bytes from the zip central directory. [`e2_terrain.py`](../../experiments/phase-0c/e2_terrain.py) then does three checks:
- Compares ranges against the engine's limits.
- Samples the DEM on a 1 m ring outside each E1 footprint and compares it with that structure's `GRD_ELEV_MIN_Z`. The two come from independent LiDAR epochs (DEM 2022/2024 vs 3D 2018/2020).
- Compares the City DEM with AWS Terrarium z13, the engine's default terrain source (`tools/bake/fill_dtm.py`), on a 150×120 grid.

**Results (FACT, `_work/e2_result.json`):**

| Check | Value |
|---|---|
| Sections / transfer | 12 sections; **11,189,003 B compressed** (+ ~574 small header reads); 71.3 MB as ASCII; GeoTIFF 5.44 MB (2316 × 1838 @ 2 m), 0 nodata |
| DEM range (CGVD28) | **1036.02 – 1099.13 m** |
| Engine int16 limits (FACT from code) | terrain `height.bin` and building vertex z are int16 at 16/m → 2047.94 m max (`bake.py` l.151, 432, 664); building height attribute `u1` → 255 m cap (l.434) |
| Fit | terrain ✔, roof vertices ✔ (headroom **758.5 m**), tallest relative height 243.16 m ✔ under 255 m cap (only 11.8 m margin) |
| Base vs DEM (n = 13,281), ring-min − GRD_ELEV_MIN_Z | p01 −0.74, p05 −0.14, p25 −0.01, **p50 +0.03**, p75 +0.08, p95 +0.28, p99 +0.85 m; mean +0.036, σ 0.38; **92.8 % within ±0.3 m, 98.5 % within ±1 m**; 30 beyond ±3 m |
| Histogram (0.5 m bins) | −3..−2.5: 4 · −2.5..−2: 13 · −2..−1.5: 17 · −1.5..−1: 42 · −1..−0.5: 108 · −0.5..0: 3,750 · 0..0.5: 9,025 · 0.5..1: 197 · 1..1.5: 65 · 1.5..2: 14 · 2..2.5: 8 · 2.5..3: 8 |
| Ring-median − GRD_ELEV_MIN_Z | p50 +0.25 m, p95 +1.75 m (expected: the median of a perimeter on sloping ground sits above its minimum) |
| Terrarium z13 − City DEM (18,000 samples, 6 tiles, 60 KB) | p05 −2.32, **p50 +1.43**, p95 +5.67 m; mean +1.47, σ 2.55 m |
| Control points | **None available**: the City open portal lists no survey-control/benchmark dataset (catalog searches "survey control", "geodetic", "monument", "benchmark"). Alberta ASCM monuments were not reviewed (host not allowlisted). The independent 3D-vs-DEM comparison above is the substitute check |

**Height chain (FACT + DECISION scope).** The City DEM and 3D buildings are both CGVD28 (GSD95), and E1 stores heights *relative* to each structure's ground. In the engine, base = terrain grid sample, top = base + relative height. So **no CGVD28 → CGVD2013 conversion is needed for v1** as long as the terrain comes from the City DEM. A conversion matters only when mixing in ellipsoidal or CGVD2013 sources (for example aircraft altitude, or Terrarium if kept). PROJ 9.4 offers EPSG:5713 → EPSG:6647 via `ca_nrc_HT2_2010v70.tif` + `ca_nrc_CGG2013n83.tif` (0.08 m stated accuracy). Both grids are missing locally and downloadable from `https://cdn.proj.org/` (not allowlisted; not fetched).

OPEN QUESTION E2-Q1: the engine's terrain path is hard-coded to Terrarium (`fill_dtm.py` → `dtm10f.npy`, 10 m), resampled to a **31.25 m** grid (`CELL = TILE/32`) and Gaussian-smoothed. The City DEM's 2 m detail (Bow escarpment, underpasses) would be lost to that grid. Using the City DEM needs a city-local DTM input (ENG-09).

**Resources (FACT):** fetch + mosaic 63.6 s wall (dominated by the 574 header range reads), 139 MB RSS; analysis 5.6 s, 214 MB.

## E3 — CTrain in GTFS-rt

**Objective.** Sample live vehicle positions over a bounded window and establish whether CTrain vehicles appear, the static join rate, freshness, and in-bbox counts.

**Method.** [`e3_gtfsrt.py`](../../experiments/phase-0c/e3_gtfsrt.py) downloads static `CT_GTFS.zip` once (21,592,837 B), then polls `https://data.calgary.ca/download/am7c-qe3u/application%2Foctet-stream` every 30 s (the provider's stated cadence) for 15 min, 2026-12-20 02:51:26–03:05:57 UTC (19:51–20:05 MST, Saturday evening service). It joins `trip_id` → static `route_id` → `route_type`. Feeds are parsed **in memory and discarded**. Only per-poll counts are stored, with no vehicle IDs, labels or positions. [`e3b_tripupdates.py`](../../experiments/phase-0c/e3b_tripupdates.py) takes one Trip Updates sample.

**Results (FACT, `_work/e3_result.json`, `_work/e3b_result.json`):**

| Check | Value |
|---|---|
| Polls | 30/30 successful; total transfer **21,944,787 B** (incl. static) + 817,017 B trip-updates sample (ceiling 30 MB ✔) |
| Static feed | agency Calgary Transit, `America/Edmonton`; 522 routes (518 bus `route_type 3`, **4 rail `route_type 0`**: Red Line 201, Blue Line 202 ×2 versions); calendar 2026-11-30 → 2027-03-14; no `feed_info.txt` |
| Vehicles per poll | 251–257; 258 unique over window |
| **CTrain (`route_type 0`) in vehicle positions** | **0 in every poll** |
| Trip join | 100 % have `trip_id`; **100 %** join to static trips |
| In bbox | 21–26 vehicles per poll (all buses) |
| Header freshness | header age 22.2–49.2 s at fetch; `gtfs_realtime_version` 0.1, FULL_DATASET |
| Per-vehicle timestamp | **absent** (no `VehiclePosition.timestamp`); vehicle age = header age only |
| Trip Updates (1 sample) | 900 trip updates, **31 CTrain** (`route_type 0`), 866 bus, 3 unjoined; header age 16.6 s |

Conclusion: CTrain **cannot** be shown as observed vehicle positions from the open feed. Possible fallbacks, each needing owner choice and engine work (ENG-12), are:
- (a) scheduled positions interpolated along GTFS shapes, labelled *scheduled*;
- (b) predictions from Trip Updates, labelled *estimated*;
- (c) omit CTrain in v1.

**Resources (FACT):** 902.4 s wall (window-bound), 81 MB RSS.

## E4 — Weather station suitability (lightweight)

**Method.** [`e4_weather.py`](../../experiments/phase-0c/e4_weather.py) lists SWOB and partner stations within 25 km of the bbox centre, then pulls 6 h of `swob-realtime` (3.2 MB) to measure the observed interval and field completeness.

| Station (msc_id, provider) | Distance from bbox centre | Interval (median / max) | Completeness (temp, RH, wind spd, wind dir, pressure, precip 1 h, snow depth, visibility) |
|---|---|---|---|
| CALGARY INT'L CS (3031094, MSC) | **8.58 km** | 1 / 2 min | 1.0, 1.0, 1.0, 0.88, 1.0, 1.0, 1.0, **0.0** |
| Calgary International (3031092, NAV CANADA) | 9.47 km | 60 / 60 min | 1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 1.0 |
| COP UPPER (3031875, MSC) | 11.42 km | 60 / 60 min | 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 0.0, 0.0 |
| Calgary/Springbank (3031109, NAV CANADA) | 22.29 km | 60 / 60 min | 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 1.0 |

FACT: no station lies inside the extent. Recommendation (ASSUMPTION): CALGARY INT'L CS as the primary observed source, labelled "observed at Calgary Int'l (8.6 km NE)", with visibility from the NAV CANADA station. Open-Meteo was **not sampled**: its API host `api.open-meteo.com` is not on the allowlist, and adding it needs owner approval. Resources: 2.7 s, 34 MB.

## E5 — Resource measurements and citywide extrapolation

Citywide area FACT: official City Boundary (`erra-cqp9`, created 2023-10-02) = **852.64 km²** (GRS80 geodesic). The brief's "about 825 km²" does not match. Citywide/extent ratio = 852.64 / 16.99 = **50.2×**.

| Step | Downtown+Beltline (FACT) | Per km² | Citywide | Basis |
|---|---|---|---|---|
| E1 download | 368.8 MB (single citywide artefact) | — | 368.8 MB (same file) | FACT |
| E1 conversion time | 33.2 s | 1.95 s | **804 s (13.4 min)** wall | FACT (citywide run, bbox = City Boundary bounds 50.8428/−114.3158/51.2124/−113.8599; includes some structures outside the legal limit) |
| E1 peak RAM | 256 MB | — | **2.05 GB** (all rows held in memory; streaming would cut this) | FACT (citywide run, bbox = City Boundary bounds 50.8428/−114.3158/51.2124/−113.8599; includes some structures outside the legal limit) |
| E1 buildings | 13,281 | 782 | **454,082** kept of 457,299 read (532 / km²: suburbs lower density than downtown, as expected) | FACT (citywide run, bbox = City Boundary bounds 50.8428/−114.3158/51.2124/−113.8599; includes some structures outside the legal limit) |
| E1 output (per-building parquet) | 2.86 MB | 0.168 MB | **93.3 MB** | FACT (citywide run, bbox = City Boundary bounds 50.8428/−114.3158/51.2124/−113.8599; includes some structures outside the legal limit) |
| E1 output (tiers parquet) | 5.46 MB | 0.321 MB | **163.3 MB** (1,296,582 tiers) | FACT (citywide run, bbox = City Boundary bounds 50.8428/−114.3158/51.2124/−113.8599; includes some structures outside the legal limit) |
| E2 DEM transfer (compressed) | 11.2 MB (12 sections covering 35.66 km²) | 0.31 MB per km² of sections | **≤ 1,593.5 MB** (whole ATS zip: 574 sections, 1,449 km² incl. beyond city limits; exceeds the 1.5 GB terrain ceiling) or the 1,312.6 MB citywide GeoTIFF/ASC zip | FACT (archive sizes, header index) |
| E2 GeoTIFF (2 m, float32, deflate) | 5.44 MB | 0.32 MB | ~270 MB | ESTIMATE: linear by area; suburbs are smoother and should compress better, so likely an upper bound |
| E2 fetch time | 63.6 s (header index of all 574 sections dominates) | — | ~10–20 min | ESTIMATE: index cost is fixed; per-section extraction is network-bound |
| Engine terrain grid (31.25 m, int16) | 193 × 129 cells, 0.05 MB raw (24 km tiles) | — | 1,025 × 1,345 cells, 2.76 MB raw (1,344 km tiles over City bounds) | FACT-derived arithmetic from `geo.py` grid rules (no bake run) |
| Engine tiles (`b/ m/ l/ g/ f/ t/`) | **null** | null | null | Not measured: no bake was run (needs `cities/calgary/`; MUST ASK) |
| E3 GTFS-rt | 0.35 MB per 15 min (30 × ~11.7 KB) | n/a (feed is citywide) | ~34 MB/day at 30 s polling | FACT size per poll × 2,880 polls/day (ESTIMATE) |
| E4 SWOB | 3.2 MB per 6 h for 4 stations (1-min station dominates) | n/a | same | FACT |
| Peak disk (`_work`) | 496 MB incl. 369 MB zip, 71 MB ASCII sections | — | ~3.9 GB (zip 0.37 + DEM ASCII ~3.41 + outputs); ASCII sections can be streamed into the GeoTIFF and deleted to cut this | ESTIMATE |

## 6. Proposed engine-change ledger (proposals only — nothing implemented)

| ID | Evidence (0C) | Proposal | Alternative without engine change |
|---|---|---|---|
| ENG-03 | Max absolute z 1289.4 m vs 2047.94 m int16 ceiling | **Not needed** for Downtown+Beltline (citywide max 1300.02 m measured; ground 974.84–1295.63 m — not triggered citywide either) | — |
| ENG-08 (new) | Bake reads buildings only from `.geo/overture/building.parquet` (+ OSM lookup) | Optional `bake.json` key naming a city-local building parquet in the same schema | Place E1 output at that path in a city-local bake recipe (works today; fragile, since `world.sh` would otherwise fetch Overture) |
| ENG-09 (new) | Terrain hard-coded to Terrarium → 10 m `dtm10f.npy` → 31.25 m grid; Terrarium is +1.43 m (median) vs City DEM | Optional city-local DTM input (`bake.json` path) and configurable grid cell size | Write a City-DEM-derived `dtm10f.npy` in a city-local recipe; accept 31.25 m smoothing |
| ENG-10 (new) | Height attribute `u1` caps at 255 m; tallest 243.16 m | Widen the attribute if taller structures are ever in scope | None needed now (11.8 m margin) |
| ENG-11 (new) | One height per footprint; tiers need separate footprints | Use Overture-style `building_part` support (`has_parts`) | Tier parquet (`--parts`) works without engine change; 9,793 small tiers skipped (<12 m²) |
| ENG-12 (new) | 0 CTrain in vehicle positions; 31 CTrain trips in Trip Updates | Schedule-/prediction-based rail motion with `scheduled`/`estimated` basis | Omit CTrain motion in v1; show static LRT track/stations only |
| ENG-01 | (0A) Boston route names in playback | Still applies if CTrain is drawn | — |
| ENG-04 | (0A) history drops basis | Matters if scheduled/estimated CTrain is added | — |

## 7. Phase 1 recommendation (ASSUMPTION — for owner decision)

- **Layers:** City 3D buildings via the E1 per-building parquet (tiers optional); City 2 m DEM as terrain; City Street Centreline / Parks / LRT tracks + stations (metadata-reviewed in 0B, not technically validated in 0C); buses from GTFS-rt (validated); weather observed at CALGARY INT'L CS (labelled with distance); no rivers surface/level (LC-020); no marine.
- **Fallback policy:** never present estimated geometry as measured. Footprint heights are measured (LiDAR), and terrain is measured (LiDAR, bare earth, interpolated under buildings/bridges). If CTrain is wanted, use option (a) or (b) from E3 with explicit basis labels. Otherwise omit it. Buildings that failed conversion (2 in the extent) are omitted, not synthesised.
- **Citywide expansion:** **Supported for buildings, conditional for terrain, unknown for tiles.** E1 ran citywide on this 4 vCPU / 15 GiB container (13.4 min, 2.05 GB) with no extra download. Citywide quality (FACT):
  - 20 unreadable geometries;
  - 3,165 dropped for non-positive height (mesh top ≤ recorded perimeter ground: buried, demolished or erroneous structures — not inspected individually);
  - 32 unrepairable footprints;
  - 1 `GRD_ELEV_MIN_Z = −32767` sentinel, handled.

  Terrain citywide needs the 1.59 GB ATS archive, above the 1.5 GB ceiling, or the 1.31 GB GeoTIFF/ASC zip, inside it. It also needs ENG-09 for City-DEM fidelity. Engine tile sizes and bake time/RAM are **not measured** because no bake was run, and a citywide bake must be approved separately..
- **Before deployment:** re-evaluate the LC-019 licence risk, resolve E1-Q1 (layer CRS) if sub-metre placement matters, and decide whether a city pack and the ENG-08/09 bake inputs are approved.

## 8. Future work (non-goals for v1, DECISION LC-020)

River water surface; river water level; WSC gauge datum mapping (05BH004 "ASSUMED DATUM"); Elbow gauge coverage; CGVD2013/ellipsoidal conversion (only needed for mixed-datum sources); Open-Meteo sampling (needs host approval); Alberta survey-control comparison.

## 9. Validation of this delivery

See [VIBE-CODING-USAGE.md](VIBE-CODING-USAGE.md#phase-0c-validation).
