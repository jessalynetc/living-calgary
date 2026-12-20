# Phase 0C experiments (isolated; not production adapters)

Report: [docs/calgary/09-PHASE-0C-VALIDATION.md](../../docs/calgary/09-PHASE-0C-VALIDATION.md). Provenance: [manifest.json](manifest.json).

Every script takes `--bbox S W N E` (WGS84; default = DECISION LC-016 Downtown + Beltline) and `--work DIR`
(default `_work/`, gitignored). Changing `--bbox` is all that is needed to scale to the whole city. Raw and intermediate
data are never committed (LC-019).

Environment: Python 3.12 with system GDAL 3.8.4 bindings; venv `.geo/venv-0c` (versions in DECISIONS LC-018).

```sh
PY=.geo/venv-0c/bin/python; D=experiments/phase-0c
$PY $D/e1_fetch.py                    # 369 MB Multipatch FGDB (ceiling 400 MB)
$PY $D/e1_buildings.py --parts        # -> _work/e1/building.parquet (+ building_parts.parquet)
$PY $D/e1_align.py                    # vs City roof outlines (uc4c-6kbd)
$PY $D/e1_engine_read.py              # bake.py's own building SQL against the output
$PY $D/e2_fetch_dem.py                # range-reads only intersecting ATS sections -> _work/dem_bbox_3776.tif
$PY $D/e2_terrain.py                  # int16 fit, base-vs-DEM offsets, Terrarium comparison
$PY $D/e3_gtfsrt.py --minutes 15      # CTrain presence; in-memory parse, aggregates only
$PY $D/e3b_tripupdates.py             # one Trip Updates sample
$PY $D/e4_weather.py                  # SWOB stations: distance, cadence, completeness
# citywide example (no extra download for E1):
$PY $D/e1_buildings.py --parts --bbox 50.8428 -114.3158 51.2124 -113.8599 --work $D/_work/city --zip $D/_work/bld/Buildings_3D.gdb.zip
```
