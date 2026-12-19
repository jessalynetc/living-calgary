# Upstream architecture audit

Audit baseline: `a0ba8ba50f7724fda38c9d2cc91703f7df4dee53`. Paths and line numbers below refer to that immutable baseline, not a future upstream version. Findings distinguish code inspection from execution. Read [validation evidence](validation-evidence.json) for executed checks.

## Architecture and data flow

`shared/city.ts` defines the `City` contract (line 9), chooses `CITY` with Boston as fallback (`cityId`, line 113), and checks configuration (`check`, line 124). Server configuration comes from disk; `web/vite.config.ts` inlines the chosen city at build time through `__CITY__` and copies city static assets. Build and runtime must use the same city. This is one selected city per process/build, not a simultaneous multi-tenant server.

`server/src/core/load.ts` defines city adapter/registry directories before engine directories (lines 17–18). `loadAdapters` discovers default exports recursively, ignores underscore helpers, and gives a city's adapter precedence by ID (line 25). `loadRegistry` does the same for JSON source arrays (line 47). Loading failures are logged and skipped, so tests must catch omissions. `loadRules` loads the selected city's `rules.ts`; absent rules do not inherit Boston rules. A city cannot currently plug in arbitrary server routes or UI panels; `server/src/main.ts` owns routes and `web/src/ui/app.ts` owns the main UI.

```mermaid
flowchart LR
  C[city.json] --> L[City selection and loaders]
  P[External providers] --> A[Engine and city adapters]
  L --> A
  A --> S[Normalized store]
  S --> I[City rules]
  I --> S
  S --> H[SQLite history]
  S --> E[Shared SSE snapshots and deltas]
  E --> W[Browser live state and Three.js]
  G[GIS sources] --> B[Offline city bake]
  B --> T[Compressed binary tiles and optional layers]
  T --> W
```

## GIS download, processing, and tile generation

`tools/bake.sh` dispatches to `cities/<CITY>/bake.sh` when present, otherwise to `tools/bake/world.sh`. It separates non-Boston `.geo/<city>` caches and refuses another city's existing tiles. `tools/bake/world.sh` downloads a regional OSM PBF, static GTFS zips, clipped Overture data, and Terrarium elevation. It creates a Python environment and installs requirements if missing: **running bake would violate Phase 0A's installation/download restriction**, so it was not executed.

`tools/bake/fetch_overture.py` finds the newest release dynamically, uses DuckDB spatial/httpfs extensions to clip buildings/water, and asserts nonempty, correctly located output. The dynamic release and unpinned Python requirements are reproducibility risks: future bakes should record exact versions, inputs, release IDs, and checksums. Network range access and DuckDB extension downloads must also be permitted.

`tools/bake/osm_extract.py` extracts streets, rail, areas, and water. `tools/bake/fill_dtm.py` samples Terrarium data into a 10 m ground raster, filling missing local DTM cells when supplied. `tools/bake/geo.py` uses a centre-based local metric approximation; x is east, Python n is north, browser z is south (`shared/geo.ts`). The engine is not a general CRS conversion library. Official projected inputs and vertical datums must be transformed explicitly before baking.

`tools/bake/bake.py` constructs ground/roads/rail, water, extruded buildings, trees and lights. Tiles are 1 km for near geometry (`g`, `b`, `m`, `t`), 4 km for distant ground/buildings (`f`, `l`). `tools/bake/shapes.py` adds GTFS route paths keyed by rail route ID and bus short name. `tools/bake/codec.py` writes LBT2 sections using component deltas, zigzag, byte planes and gzip. The browser worker and `web/src/engine/codec.ts` decode them; `tiles.ts` handles distance-based LOD and eviction.

Boston's `cities/boston/bake.sh` adds I3S model decoding, USGS LiDAR/HAG rasters, official lights, records, maps, future buildings, years and tours. Its `bake/` directory is a specialized pipeline, not a FileGDB/Multipatch importer. Calgary should author a city-local conversion/recipe only after sample validation; no evidence yet supports direct ingestion of Calgary's proposed official 3D deliverable.

**Verified code risks:** `tools/bake/bake.py:151` and `:432` clip y×16 to signed 16-bit values, about ±2047.94 m. `:664` casts the height grid to int16 without a range check. Regional landscape elevations require testing before including distant mountains. `:643` chooses at least four worker processes despite this container's two-CPU quota. No bake memory or geometry correctness claim was measured here.

## Rendering and live behavior

| Layer | Code and verified design | Limitation for Calgary |
|---|---|---|
| Terrain, roads, rail | `web/src/engine/ground.ts`, `tiles.ts`; baked terrain and surface geometry | Generic bridge profiles and missing lane counts are representative, not measurements |
| Buildings | `buildings.ts`, bake mesh/extrusion; procedural façades, windows and occupancy | Official meshes need a converter; missing heights are estimated by the generic bake |
| Vegetation | `trees.ts`, `sky.ts:52`; generic seasonal phenology | Northern calendar is tuned to Boston; generic trees are not an authoritative tree inventory |
| Water | `water.ts:61`; sea/inland/far materials and reflections; bake `water_level` at line 75 | Inland polygons may be flattened or terrain-following heuristically; river gauge values must not drive the global ocean/tide plane |
| Sky and winter | `sky.ts:8`, `weather.ts`, `env.ts`; sun/moon from centre/time, snow/rain shader behavior | Visual snow support does not validate Calgary weather, snow depth, or Chinook classification |
| Motion | `web/src/live/fleet.ts`, `models.ts`; route projection/interpolation, bounded aircraft/vessel dead reckoning | Aircraft altitude compression and enlarged models are visual abstractions; CTrain geometry/consists need review |

`server/src/core/adapter.ts` defines polling/streaming adapters and context fetchers, scoped entity/event replacements, env readings, secrets, caches, and timestamps. `shared/model.ts:12` defines five `Basis` values. Entities, events, environment, observations, source records, and health are separate contracts. `Runner` in `core/runtime.ts` manages jitter, retry/backoff, staleness, conditional HTTP caching through `core/http.ts`, and persistence for slower feeds. `core/store.ts` coalesces updates and expires records. This is structurally reusable; individual feeds are not thereby validated for Canada.

`server/src/adapters/transit/gtfs-rt.ts:36` creates an adapter per `CITY.transit` agency. It polls vehicle positions every 15 seconds, caches static route metadata daily, maps basic/extended route types, clips positions, and ignores reports older than ten minutes. Without static metadata it defaults to buses. Its `v.t ?? d.t ?? now` fallback (line 51) can assign fetch time when provider time is missing; Calgary validation must distinguish that limitation. `_gtfs.ts` implements a small custom protobuf/ZIP reader. This path does not integrate trip updates or service alerts automatically; those require city adapters and validation.

## Provenance, history, streams, and intelligence

`SourceRecord` is in `shared/model.ts:114`: required identification/provider/category, nullable docs/endpoint, data type, coverage, auth, pricing, limits, frequency, measured latency, license, class, integration status, nullable manual test, limitations and optional adapter/activation. Its `IntegrationStatus` (line 104) has **no discovered/unverified state**. Therefore [the preliminary inventory](preliminary-sources.json) intentionally uses a separate documentation schema and is outside loader directories. Do not map discovery to `verified`, `baked`, or `integrated`.

Registries are city source arrays plus `registry/engine.json`. Runtime health and `/api/sources` expose source availability and provenance. Existing license/test assertions belong to upstream records; none was independently revalidated here. `DATA_LICENSES.md` distinguishes MIT code from data and describes upstream ODbL tile attribution. Calgary's combined-output licensing must be evaluated separately, including City terms; public accessibility alone is insufficient.

`server/src/core/db.ts:11` opens better-sqlite3 with WAL and NORMAL synchronization. Tables hold gzipped moving-entity frames, events, environment, observations, KV/cache/baselines and source health. `main.ts:26` defaults to 48 hours of frames, 30 days of events and 15-second frames, with periodic pruning. It refuses history owned by a different city (`:32`); database failure can disable history without stopping live operation. Frame serialization (`db.ts`, `writeFrame`) fills absent altitude/speed with zero and does not retain full entity provenance/basis. This is a data-integrity risk for Calgary historical playback and requires separate design, not silent acceptance.

`server/src/core/stream.ts:11` shares a snapshot and broadcasts deltas, compressed once for all gzip clients. Snapshot event `s`, delta `d`, heartbeat `t`, retry/reconnect and slow-client dropping are implemented; `main.ts:46` flushes at 1 Hz, and `web/src/live/store.ts` reconnects. The local smoke test verified an initial uncompressed snapshot only; proxy buffering, compressed streaming, failover and sustained load remain untested here.

`server/src/intel/engine.ts:18` runs city-provided deterministic rules every 20 seconds (`main.ts:51`), maintains persisted baselines/deduplication, and emits observations with evidence/source IDs and certainty `observed`, `correlation`, or `inferred`. It does not use an LLM. Boston rules (`cities/boston/rules.ts`) contain local coordinates, thresholds and source IDs; do not copy them into Calgary without evidence and review.

## Seattle minimum reference and remaining assumptions

Seattle has exactly `city.json`, `bake.json`, `registry/sources.json`, and `adapters/water/tide.ts` as tracked pack files. Only `city.json` is necessary to select a city; `bake.json` with `osm` is necessary for the generic bake. Its two transit records are `transit-kcm` and `transit-soundtransit`; the generic engine adapter handles both. Its small tide adapter publishes a gauge and an env reading. It has no local `rules.ts`, `tiles.env`, custom bake, tests directory, boot image, or optional records/maps/years/tours layers.

The scaffold command is `npm run new-city -- <id> "<name>" <verified-lat> <verified-lon> <half-width-km>` (`tools/new-city.mjs`); **not executed**. It consults OurAirports, Open-Meteo and Geofabrik, and may fall back to UTC, zero geoid height, or a placeholder extract. Its output is a draft to verify, not authoritative coordinates. Generic bake uses lon/lat inputs and the local frame, not Seattle's or Boston's projected CRS. Calgary should later set verified bounds/centre/airport, `America/Edmonton`, metric units, regional OSM, static GTFS and matching vehicle feeds, then add only validated city-local sources. Do not copy Seattle's marine adapter into Calgary.

Engine tests in `tests/`, plus `cities/<CITY>/tests/` when present, run through `vitest.config.ts`. City tests verify registry/adapters, city identity, geo round trips, shaders and optional tiles. Future Calgary tests should add provenance, freshness, CRS/datum, feed ID joins, bounds, fixture parsing and geometry acceptance. Live probes are separate (`server/src/probe.ts`); none ran here.

Remaining behavior: `web/src/ui/clock.ts:28` maps light rail playback to Green branches/Mattapan; `ui/app.ts:98` and `:182` rewrite Red/Orange/Blue names; `live/fleet.ts:101` hardcodes some Boston consist counts. `live/layers.ts` includes Amtrak/Silver Line vocabulary but names can partly be overridden through city text. `shared/units.ts` already supports metric with en-GB dates; the old new-city guide's Fahrenheit limitation is stale. `shared/city.ts` and tile compatibility deliberately default to Boston. Aircraft privacy carrier allowlists began with Boston (`server/src/adapters/air/_privacy.ts`). AIS remains an engine feed; absence of a `sea` field does not disable it. Use audited `DISABLE_ADAPTERS` IDs later. Seasonal preview controls remain global. These are discrete gaps, not grounds for rewriting the engine.

## Component reuse matrix

| Component | Classification | Evidence / action |
|---|---|---|
| City selection, config checks, Vite city injection | Configure for Calgary | `shared/city.ts`; `web/vite.config.ts`; verified inputs, matching build/runtime |
| Adapter loading, runner, HTTP caching, health/store | Reuse as-is | `server/src/core/{load,runtime,http,store}.ts`; offline tests passed |
| SSE transport | Reuse as-is | `server/src/core/stream.ts`; local initial snapshot tested; deployment path still needs testing |
| Source model and loader | Reuse as-is | `shared/model.ts:114`, `core/load.ts:47`; use only after validation |
| Preliminary discovery records | Configure for Calgary | Documentation-only schema; no runtime status for discovery |
| Generic OSM/Overture/Terrarium bake | Configure for Calgary | `tools/bake/world.sh`; not executed; outputs contain estimates |
| Official 3D/DEM/LiDAR ingestion | Extend with Calgary-specific modules | `cities/boston/bake/` pattern; FileGDB/Multipatch and datum conversion unproven |
| Tile codec, LOD, core shaders | Reuse as-is | `tools/bake/codec.py`, `web/src/engine/`; Boston installed-tile tests passed |
| Regional high-elevation geometry | Requires further investigation | `tools/bake/bake.py:151,432,664`; may require engine/format change if range exceeded |
| Inland rivers and terrain alignment | Requires further investigation | Bake `water_level`, `water.ts`; validate slopes and vertical references |
| GTFS vehicles/static routes | Configure for Calgary | `gtfs-rt.ts`, `_gtfs.ts`, `tools/bake/shapes.py`; auth/size/route joins unverified |
| Trip updates / service alerts / civic/environmental feeds | Extend with Calgary-specific modules | `cities/<id>/adapters/` discovery; generic GTFS vehicle path is insufficient |
| Timezone, metric units, airport inputs, marine disabling | Configure for Calgary | `shared/city.ts`, `shared/units.ts`, `DISABLE_ADAPTERS` |
| Historical transit route naming and consist fidelity | Requires engine modification | `ui/clock.ts:28`, `live/fleet.ts:101`; candidate changes only, separately approved |
| Calgary-specific seasonal calendar | Requires engine modification | `sky.ts:52`; existing enum offers north/south/evergreen only |
| Historical missing values / provenance | Requires engine modification | `core/db.ts` `FrameRow` and `writeFrame`; preserve null and basis in future schema design |
| Rules execution | Reuse as-is | `intel/engine.ts`; author Calgary rules separately after validated inputs |
| Calgary intelligence rules | Extend with Calgary-specific modules | Future `cities/calgary/rules.ts`; no Boston threshold reuse without evidence |
| Optional records, overlays, maps, future, years, tours | Extend with Calgary-specific modules | Existing client loaders; city bake outputs, licensing/joins needed |
| Bespoke panels/routes | Requires engine modification | No city plugin hook; defer unless a demonstrated product need earns it |
| Tests and container deployment template | Reuse as-is | Test structure and Docker/Compose; environment/provider constraints still apply |
| Inherited CI workflow | Requires further investigation | Matrix discovers city packs; image job assumes Boston; action availability and enabled state unverified |

## Testing, CI and deployment assessment

Boston: typecheck, 68 tests and build passed using preinstalled dependencies/tiles. Seattle: typecheck, 54 tests and build passed, two baked-tile tests skipped. These do not prove live endpoints, Calgary compatibility, full GIS bakes, browser scene quality, or README performance claims. No packages were installed.

`.github/workflows/check.yml` discovers all city files, tests/builds each on Node 22 plus Boston on 20.19, parses shell/Python/Node scripts, checks Compose, and builds/starts a feed-disabled Docker image. Read-only contents permission is appropriate. The image job still asserts Living Boston and over 100 registry entries; it does not smoke-test Calgary. `actions/checkout@v7` and `setup-node@v7` availability was not independently checked. This workflow is a useful inherited baseline, not yet approved Calgary CI. Actions enabled state could not be read (GitHub HTTP 403); no settings were changed and no run was manually triggered.

`Dockerfile`, `compose.yaml`, and `docs/DEPLOY.md` describe a persistent Node/SQLite server and tile mount behind Cloudflare or Caddy. Upstream CPU/memory/price figures are upstream claims, not Calgary measurements or current vendor quotes. Review native modules, city build arguments, durable storage, SSE proxy behavior, backups and privacy before deployment.
