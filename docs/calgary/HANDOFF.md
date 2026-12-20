# Handoff — Phase 1.1 (Calgary polish)

## State
Branch `phase-1.1/calgary-polish` from `main` (`220a9c9`), draft PR → `main`. Decisions LC-024 … LC-028 in [DECISIONS](DECISIONS.md).

## Environment (Claude Code Cloud, `living-calgary`)
Allowlist adds `extensions.duckdb.org` (HTTPS only; DuckDB's default extension URL is plain HTTP, so `overture_water.py` sets an https repository; a fresh container may need the extensions pre-downloaded into `~/.duckdb/extensions/v2.0.1/linux_amd64/`). The proxy injects a placeholder AWS key, so S3 reads use an explicit anonymous DuckDB secret. GDAL needs `/usr/bin/python3.12`; the bake venv uses system site packages (`CALGARY_VENV`).

## Reproduce
`CITY=calgary npm run bake` (≈1 min once raw data is cached under `.geo/calgary/`; first run downloads the 369 MB 3D buildings zip and 15 DEM sections). `CITY=calgary npm run build && CITY=calgary npm start`. Headless screenshots need `sessionStorage['lb.force']='1'` (software WebGL).

## Next (only after owner approval)
Aircraft source (LC-026); City OGL reply (LC-027); daytime render (wait for daylight; an engine time override would be an engine change).
