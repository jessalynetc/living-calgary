# Phase 2A — Calgary character (Downtown + Beltline)

Branch `phase-2a/calgary-character` from `main` (`f8989be`). Decisions LC-033 … LC-040 in [DECISIONS](DECISIONS.md). Thesis: Calgarians recognise the city at a glance from things only Calgary has (Plus 15, river pathways, CTrain). Principles: real or labelled; recognisability over volume; extent only from the bbox parameter.

Screenshots were taken at **real local midday, 11:49–11:52 Calgary time (UTC−6)**, i.e. 17:49–17:52 UTC. FACT (owner, 2026-12-20): this is the first year Alberta did not switch to winter time, so UTC−6 is correct in winter; the container's time-zone data agrees. No Light override was used. Renderer (FACT): `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero)), SwiftShader driver)`.

## Summary

| Task | Status | Result | Screenshots |
|---|---|---|---|
| T1 Plus 15 | Done | 85 walkways drawn raised: base at the posted clearance, 3.5 m deep (ESTIMATE). The 64 duplicates that blocked streets are removed. Hover shows "Plus 15 skywalk network — City of Calgary". Look: **A glass** (owner, LC-046). Dedicated night "glowing walkway" look moved to P1 | [A day](screenshots/p2a-p15-a-glass-day.png), [A night](screenshots/p2a-p15-a-glass-night.png), [both options](screenshots/p2a-p15-options.png) |
| T2 River pathways + bridges | Done | 292 City pathway segments (16.4 km) fill gaps in OSM, which has priority. 5 pedestrian bridges labelled. 0 segments in the water | [river pathways](screenshots/p2a-river-pathways.png), [river after fog fix](screenshots/p2a-river-fogscaled.png) |
| T3 CTrain timetable estimate | Done | Built city-locally and stays P0: 4,111 trips, holiday calendar, ~21 trains at midday, runs with all networks down (test). "Scheduled, not live" in the hover label, About **and the legend** (engine E6, LC-047) | [CTrains on the line](screenshots/p2a-ctrain-scheduled.png), [legend and About](screenshots/p2a-legend-scheduled.png) |
| T4 Opening view | Done | Owner chose A (skyline as subject) shifted east so the Calgary Tower site is in frame (LC-048). Default **A1** `{x:-50, z:-300, dist:2000, az:165, tilt:13}`, phone `{dist:2400, tilt:15}`: from the north across the Bow and Prince's Island. No sea plane at the edges in A1, A2, A3 or the phone view (checked by eye). Note: the tower itself is missing from the model (see "P1 candidate: landmark detail") | [A1 chosen](screenshots/p2a-open-A1-chosen.png), [A1 phone](screenshots/p2a-open-A1-phone.png), [A2](screenshots/p2a-open-A2.png), [A3](screenshots/p2a-open-A3.png) |
| T5 Citywide pre-check | Done (recommendation only) | Estimate table and 2B prerequisites below, all ESTIMATE | — |
| Haze (carried over from Phase 1.2) | Done | Edge fog scales with the frame (LC-043); tile culling fix for high-altitude cities (LC-045, owner-confirmed). Every engine change is listed in [ENGINE-CHANGE-LEDGER](ENGINE-CHANGE-LEDGER.md); upstream notes in [UPSTREAM-FEEDBACK](UPSTREAM-FEEDBACK.md) (draft, not sent) | [before](screenshots/p2a-open-chosen.png), [after](screenshots/p2a-open-fogscaled.png) |

## T1 — Plus 15 network

**Source (FACT):** City of Calgary "Plus 15 Bridges", `fu7z-c7ar`, portal licence "See Terms of Use" (Open Government Licence – City of Calgary; LC-019/027 still open). Fields: `bridge_name, posted_clearance, location, const_dec, conn_type, structure_type, cross_loc, cross_row, modified_dt, polygon (MultiPolygon)`. 87 citywide, **85 in the bake frame**. Structure types: 77 Bridge Enclosed, 7 Bridge Open to Sky, 1 Enclosed.

**Height (FACT):** `posted_clearance` present on 82 of 85 (min 4.0, median 4.7, max 6.3 m): the clearance under the walkway. No deck/roof height attribute. ESTIMATE if drawn: underside at the posted clearance (4.6 m where missing), walkway depth 3.5 m.

**Ends (FACT, [p15.json](../../experiments/phase-2a/results/p15.json)):** 83 touch 2+ City buildings, 2 touch one, 0 float. Median 87 % of each footprint lies inside City building footprints, because **64 skywalks are themselves structures in the City 3D Buildings** (footprint IoU > 0.5, height 10–13 m above the lowest ground). With an estimated 3.5 m deck, 5 walkways would top out above a connected roof (e.g. "Western Canadian Place – 9th Ave Sidewalk").

**Defect found in Phase 1 (FACT):** the engine extrudes every footprint from the ground (`bake.py` l.513–560 never reads `min_height`), so those 64 skywalks were solid blocks across their streets. **Fixed city-locally:** `cities/calgary/bake/calgary_layers.py` removes them from `building.parquet` (original kept as `building_city.parquet`).

**Drawn raised (owner-approved engine change, LC-042).** `bake.py` honours `min_height` when a city's `bake.json` sets `"min_height": true` (default off, so other cities bake as before). `calgary_layers.py` adds the 85 walkways back as structures with `min_height` = posted clearance (4.6 m for the 3 without one, ESTIMATE) and height = clearance + 3.5 m (ESTIMATE). FACT from the served tiles: 85 walkway records, e.g. base 1,053.0 m, top 1,056.5 m above sea level. Their look comes from `bake.json` `landmarks` (existing mechanism): **option A glass** (committed default) or **option B concrete**. At night both use the engine's normal lit-window treatment; a dedicated glowing-band look would be a further engine change.

| Option | Day (12:29 local) | Night (Light preview 21:30) |
|---|---|---|
| A glass | [day](screenshots/p2a-p15-a-glass-day.png) | [night](screenshots/p2a-p15-a-glass-night.png) |
| B concrete | [day](screenshots/p2a-p15-b-concrete-day.png) | [night](screenshots/p2a-p15-b-concrete-night.png) |

Side by side: [p2a-p15-options.png](screenshots/p2a-p15-options.png). In these views the walkways are the slabs bridging the streets between towers.

**Label:** each walkway carries the building name "Plus 15 skywalk network — City of Calgary", so hover shows that text.

## T2 — River pathways and pedestrian bridges

**Sources (FACT):** City "Parks Pathways" (map view `grtb-2v3j` → dataset `qndb-27qm`, MultiLineString, 20,270 citywide, 1,863 in the padded frame; fields include `asset_type` REGIONAL/LOCAL, `material`, `life_cycle_status`, `operational`). City "Bridges" (`vchq-db2i`, 669 citywide, WKT multipolygons, 161 in the frame). Licence as above.

**How (no engine change):** `calgary_layers.py` adds City pathways to the OSM road layer as cycleway-width paths before `bake.py` runs. **Priority: OpenStreetMap first**: a City segment is dropped where ≥ 70 % lies within 6 m of an OSM footway/cycleway/path. Result: 292 added (16.4 km), 1,273 dropped as duplicates, 2 on City bridge polygons (drawn as bridge decks). Pedestrian bridges = a City bridge polygon carrying a footway (OSM or City) and no OSM motor road; named ones get a map label: **Peace Bridge, George C King, New Jaipur, Cushing, Bev Longstaff West Hillhurst Bridge**.

**Alignment (FACT, [path_align.json](../../experiments/phase-2a/results/path_align.json)):** within 200 m of the rivers: OSM 3,228 segments / 250.5 km, City 63 / 2.9 km. Segments with > 2 m in water and not a bridge: **0** (OSM 2 m total). Floating: none by construction (the bake drapes non-bridge paths on the height grid). DEM step along paths: median 0.23 m, p95 2.27 m per 10 m.

**Visual (FACT):** the river corridor lies within ~0.7 km of the frame's north edge and is fully fogged by the edge fog ([p2a-river-edgefog.png](screenshots/p2a-river-edgefog.png)). Pathways are baked but cannot be seen there until the edge fog or the extent changes.

## T3 — CTrain, scheduled (not live)

**Engine check (FACT):** the engine has no timetable vehicle playback ("playback" in the UI is history playback). It does support entities with `basis: 'scheduled'`, shown in the legend as "Scheduled — published, not confirmed". So no engine change was needed.

**How:** `cities/calgary/bake/ctrain_schedule.py` keeps route_type 0 from Calgary Transit's static GTFS (4 route ids = Red 201, Blue 202; 4,111 trips; 7 services; 8 holiday exceptions; 10 shapes) in `data/calgary-ctrain.json.gz` (465 kB, gitignored). The feed `cities/calgary/adapters/transit/ctrain-scheduled.ts` works out positions every 10 s: services for the local service day from calendar + calendar_dates, trips past midnight on the previous service day, dwell at stops, linear between departure and next arrival along `shape_dist_traveled`. Trains are `lightrail` (3-car), coloured by line, and **every label reads "CTrain Red Line to … (Scheduled, not live)"**; About adds a sentence while the feed runs. It fetches nothing, so it keeps running when every network request fails (test).

**Observed (FACT):** 21–22 scheduled trains on the line at Sunday 11:45–11:52 local.
ESTIMATE/limitations: delays, short turns and disruptions are not shown; GTFS shapes, not the baked OSM track, give the position (the fleet then snaps to the baked rail route when one matches).

**Stays in P0:** it did not block T1/T2.

## T4 — Opening view

`view.open` = `{x:-300, z:200, dist:2400, az:35, tilt:22}` (phone: dist 3000, tilt 24): looking north-east over downtown and the Bow toward YYC, where aircraft enter from the edge. The first setting (az 215) looked south-west; corrected after the fog fix made it visible ([B](screenshots/p2a-open-B-toward-yyc.png)); the owner then chose A, shifted east (A1, LC-048). [chosen](screenshots/p2a-open-chosen.png), [alternative](screenshots/p2a-open-alt.png). With the edge fog, aircraft beyond the frame are faint.

## Haze verdict (Phase 1.2 T3)

| Hypothesis | Test | Verdict |
|---|---|---|
| Pre-dawn timing | Real midday shots (this phase) | Rejected: same haze at 11:49 |
| Weather/visibility data | SWOB has no visibility; engine defaults to 16 km → `uHaze` = 0, fog density 1.6e-5/m | Rejected |
| Depth of field | Same view with DOF off ([p2a-haze-nodof.png](screenshots/p2a-haze-nodof.png)) | Rejected |
| Software rendering | Same shader on GPU would compute the same fog factor | Unlikely (not testable here) |
| **Edge-of-world fog vs small frame** | `env.ts` l.56: fog rises to 1 within 0.7–1.7 km of the west/north/south edges + 3 km smoothstep + ±1.3 km noise | **Cause** |

Recommendations (owner chose (a), done, LC-043): (a) **engine**: scale the edge margins to the frame size (e.g. a fraction of the box) — small, upstream-worthy, MUST ASK; or (b) **config**: widen `bounds` by ~3 km of context on each side (bigger bake and downloads; extent decision for the owner). (a) is cheaper and keeps the Downtown + Beltline scope.

## T5 — Citywide pre-check (2B), all ESTIMATE unless marked

Basis: this bake (FACT): frame 17.0 km² inside 24 one-km tiles; tiles 4.0 MB; `bake.py` 7.5 s, 291 MB peak RSS; whole recipe ~1 min with cached inputs. Citywide frame = City Boundary bounds (0C): ~41 × 32 km ≈ 1,310 km² of tiles (city area 852.64 km², FACT).

| Layer | Downtown frame | Citywide | Download | Note |
|---|---|---|---|---|
| City 3D Buildings | 19,863 (FACT) | 454,082 structures (FACT, 0C citywide run) | 368.8 MB zip (FACT) | parquet 93.3 MB (FACT) |
| City 2 m DEM | 15 sections (FACT) | 574 sections (FACT) | 1.59 GB zip (FACT) | 10 m grid ≈ 13 M cells |
| OSM | 4.4 MB pbf, 560 k nodes for ~47 km² padded box (FACT) | ~80 MB for the city (ESTIMATE, linear from the core, an upper bound) | API not fit (50 k-node calls) → needs Geofabrik Alberta extract; size not checked (host not allowed) | LC-024 |
| Plus 15 | 85 (FACT) | 87 (FACT) | 59 kB | core only |
| Pathways | 1,863 (FACT) | 20,270 (FACT) | ~16 MB GeoJSON (ESTIMATE) | OSM-dedup step O(n log n) |
| Bridges | 161 (FACT) | 669 (FACT) | 0.8 MB (FACT) | |
| Static GTFS / CTrain | 4,111 trips (FACT) | same | 31 MB zip | already citywide |
| Tiles | 4.0 MB / 24 km² | **~150–220 MB** | | core is the densest, so linear is an upper bound |
| `bake.py` time | 7.5 s | **~7–10 min** | | |
| `bake.py` memory | 291 MB | **~4–8 GB** (it holds all buildings and the whole height grid in memory) | | may need tiling by region |

**2B prerequisites (recommendations, not executed):** (1) owner decision to allow `download.geofabrik.de` (Alberta extract) or another bulk OSM source; (2) City reply on OGL coverage (LC-027) before any public use; (3) the engine edge-fog scaling and `min_height` changes; (4) the 120 m building-height cap (below) lifted to the tile format's 255 m; (5) a bake host with ≥ 16 GB RAM, or regional tiling (bake per quadrant and merge the tile manifests); (6) storage for ~2 GB of raw inputs outside Git and ~200 MB of tiles (static hosting or object storage).

## Also found: 120 m height cap (FACT)

`bake.py` clamps every building to 120 m (`np.clip(h, 2.6, 120)`). 36 City structures in the frame are taller (max 243.2 m), so Calgary's tallest towers are cut to 120 m. Owner approved; now configurable up to 255 m, Calgary set to 255 (LC-044).

## Engine changes (owner-approved 2026-12-20, made; full ledger: [ENGINE-CHANGE-LEDGER](ENGINE-CHANGE-LEDGER.md))

| Change | Where | Other cities |
|---|---|---|
| Honour `min_height` (LC-042) | `tools/bake/bake.py`, opt-in `bake.json` `"min_height": true` | off by default: identical |
| Height cap 120 m → configurable, max 255 m (LC-044) | `bake.py`, opt-in `bake.json` `"max_height"`; Calgary 255 | default 120: identical |
| Edge fog scales with the frame (LC-043) | `web/src/engine/env.ts`: frames under 20 km close all four edges, fully fogged at the edge, fade over 4 km × scale | frames ≥ 20 km take the old code path unchanged (Boston ~49 km, Seattle ~34 km by bounds) |
| Tile selection and culling use height above ground (LC-045) | `web/src/engine/tiles.ts`: tile distance, visibility sphere and mesh culling spheres used sea level; at Calgary's ~1,040 m nearby ground tiles were judged far or out of view, so the sea plane 1 km below showed through (previously hidden by the fog) | only where ground is > 500 m above sea level: identical for Boston and Seattle |

[Opening view after the fog fix](screenshots/p2a-open-fogscaled.png), [river](screenshots/p2a-river-fogscaled.png). Earlier fogged shots are kept for comparison.

## P1 candidate: landmark detail (investigated, nothing changed)

**Calgary Tower: missing, not simplified (FACT).** The City 3D Buildings source has it:
- STRUCT_ID 1427271, 197.2 m above its ground, with shaft and observation deck;
- stored as a GEOMETRYCOLLECTION of 1,558 **TIN** triangle meshes.

The Phase 0C converter (`experiments/phase-0c/e1_buildings.py`, reused by the bake recipe) reads geometry through shapely, which can't parse TIN ("Unknown WKB type 16"). It drops the structure as "unreadable geometry", one of the 4 drops counted in `e1_result.json`. What the model shows at the site is the surrounding podium (Tower Centre, 34–39 m) and a small cylinder ([screenshot](screenshots/p2a-calgary-tower-missing.png)). The "Calgary Tower" label comes from OpenStreetMap.

In the bake frame only 4 structures are TIN: Calgary Tower, one 15 m building near Olympic Plaza (STRUCT_ID 6904), and two small 4 m structures. Every other structure is a MULTIPOLYGON and converts.

**Other landmarks:**
- **The Bow** (STRUCT_ID 1371763, 239.8 m) is present. Its crescent plan survives conversion: 57 vertices, area 0.69 of its convex hull.
- What is lost for every structure is **height variation inside one structure**. The converter writes one footprint per structure at its maximum roof height (`--parts` was not used), so podiums, setbacks and tiers are pushed up to tower height, and sloped tops are flat. The Bow's curved façade and every tower's crown are lost the same way.

**Possible approaches (none needs a new engine change):**
1. **Read TIN in the converter.** Convert each TIN to polygons with OGR, e.g. `ogr.ForceToMultiPolygon`, before handing it to shapely. Calgary Tower then comes back as a ~197 m column on its true footprint. City-local, small; the observation deck would still be missing.
2. **Tiers via `--parts` and `min_height`.** The converter already has a `--parts` mode (one footprint per roof plane). Add each part's bottom height as `min_height`, which the approved E2 honours. Stepped towers keep their podiums, and overhangs like the Calgary Tower deck sit at the right height. City-local; it needs checks for part count (bake size) and slivers.
3. **Hand-made landmark meshes** (exact Calgary Tower deck, The Bow's curve) would need an engine change: the bake only extrudes footprints and has no custom-mesh path. Not recommended for P1.

Recommendation: 1, then 2, both in `cities/calgary/`, with before/after screenshots and tile-size measurements.

## Phase 2A final round (LC-048 third round, LC-051)

- FACT: Calgary Tower is restored, observation deck included (`screenshots/p2a-calgary-tower-restored.png`). Method 1 (read the TIN) plus method 2 (parts with base heights), applied only to the 4 TIN structures in the frame. Tiles grew from about 4.0 MB to 4.2 MB, which includes Plus 15.
- DECISION: opening view SW2 (see LC-048). Screenshots: `p2a-open-SW1/SW2-chosen/SW3/SW2-phone.png`.
- P1: tiers for every building (podiums and setbacks) via `--parts` + `min_height`. ESTIMATE, not measured: City 3D models average about 2–3 parts per building, so tiles would grow by about 2–3×, from 4.2 MB to about 8–12 MB, with matching growth in draw calls. Measure with `--parts` before deciding.
- P2: the Rockies / distant terrain. Not in 2A.

## Haze diagnosis and E7 (LC-052)

Same camera (K2), same build, one change at a time. Software renderer (SwiftShader), 1440×900. Metrics: whole-frame mean brightness and saturation, and brightness contrast (standard deviation) of the far city band. Screenshots: `screenshots/p2a-haze-diagnosis.png`.

| Item | Setting | Brightness | Saturation | Far contrast | Effect |
|---|---|---|---|---|---|
| Sun angle | 16:30 live (sun ≈ at the horizon, engine floor 3.2°) | 114 | 0.119 | 14.8 | **Main cause** |
| Sun angle | Light 12:30 (sun ≈ 15°) | 146 | 0.186 | 25.5 | +56% saturation, +72% contrast |
| Distance fog | density ×0.5 | 146 | 0.186 | 25.7 | Negligible here (fog starts beyond ≈0.8 × focus distance; the frame is only 4–6 km) |
| Distance fog | off | 145 | 0.187 | 25.9 | Negligible |
| Visibility | ECCC sends none (FACT, sources.json), so the 16 km default and haze 0 | — | — | — | None now; the haze term is 0 |
| Quality tier | SwiftShader → `mini` (no AO/reflections, 1024 shadows) vs forced `high` | 146 | 0.191 | 24.8 | Small: AO adds depth; users with a GPU get `high` |
| Exposure | ×0.85 / ×1.15 | 138 / 153 | 0.195 / 0.177 | 24.7 / 25.0 | Small; lower exposure keeps a little more colour |
| Fog colour | neutral grey (0.66, 0.67, 0.68) at noon | — | — | — | Colours the far band at the world edge, which reads as grey sky |
| Sky gradient | `KEYS` in `sky.ts`: horizon beige at low sun | — | — | — | Upper sky stays beige-grey; **outside E7** |

**ESTIMATE:** in December, most of the "grey" comes from the low winter sun and the sky gradient, not from fog. E7 (fog colour bluer, density 0.6, exposure 0.92) gives a clearer, bluer far band but does not change the upper sky. Before/after: `p2a-e7-before-noon / after-noon / before-dusk / after-dusk.png`.

## E8 — sky colours per city (LC-053)

`sky.keys` in `city.json` replaces the horizon (`hor`), zenith (`zen`) or sky light (`sky`) of an engine keyframe, chosen by its solar altitude. Calgary sets only `hor` and `zen` at −0.5°, 4°, 12° and 28°:
- **Noon:** clear pale blue at the horizon, deeper blue overhead.
- **Dusk:** a pink horizon under a blue-violet zenith, not daytime blue.

Saturation was not added: after the sky colours, the sky reads blue at noon and pink-blue at dusk, and the buildings were not the problem. Before and after: `p2a-e8-before-noon / after-noon / before-dusk / after-dusk.png` (K2, Light 12:30 and 16:15, same build except `sky`). The before images already include E7.

## Phase 2A final status (closing)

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
