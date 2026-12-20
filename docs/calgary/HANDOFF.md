# Handoff — Phase 1.2 (aircraft, About text, haze)

## State
Branch `phase-1.1/calgary-polish` from `main` (`220a9c9`), draft PR → `main`. Decisions LC-024 … LC-028 in [DECISIONS](DECISIONS.md).

## Environment (Claude Code Cloud, `living-calgary`)
Allowlist adds `extensions.duckdb.org` (HTTPS only; DuckDB's default extension URL is plain HTTP, so `overture_water.py` sets an https repository; a fresh container may need the extensions pre-downloaded into `~/.duckdb/extensions/v2.0.1/linux_amd64/`). The proxy injects a placeholder AWS key, so S3 reads use an explicit anonymous DuckDB secret. GDAL needs `/usr/bin/python3.12`; the bake venv uses system site packages (`CALGARY_VENV`).

## Aircraft (personal use only, LC-029/030)
Off by default. To see aircraft locally: `CITY=calgary CALGARY_AIRCRAFT_PERSONAL=1 npm start`. Any other value, or none, keeps the feed dormant (tested in `cities/calgary/tests/aircraft.test.ts`). Never set it on a public deployment without adsb.fi's written permission.
In this cloud container Node's `fetch` ignores the proxy and DNS only resolves hosts allowed when the container started, so a host added later needs `NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt` on the server command (runtime only).

## Reproduce
`CITY=calgary npm run bake` (≈1 min once raw data is cached under `.geo/calgary/`; first run downloads the 369 MB 3D buildings zip and 15 DEM sections). `CITY=calgary npm run build && CITY=calgary npm start`. Headless screenshots need `sessionStorage['lb.force']='1'` (software WebGL).

## Next (only after owner approval)
Aircraft source (LC-026); City OGL reply (LC-027); daytime render (wait for daylight; an engine time override would be an engine change).

## Phase 1.2 measurements
**Aircraft (FACT, 2026-12-20 14:32:53–14:52:39 UTC, 80 snapshots every 15 s, server polling adsb.fi every 5 s):** 6–14 aircraft (median 12) in the feed, 0 errors, all via adsb.fi. Data age at snapshot: median 4.2 s, 95th percentile of per-snapshot maximum 42.8 s. Share of time any aircraft was directly over the Downtown + Beltline box: **0 %**; within the box padded by 0.1° lat / 0.15° lon (≈11 km, includes YYC): **100 %**. ASSUMPTION: YYC approaches and departures pass east and north of the core, so aircraft are seen at the edge of the scene, not over it.
**Renderer (FACT):** headless Chromium reports `ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero)), SwiftShader driver)`: software rendering, no GPU.
