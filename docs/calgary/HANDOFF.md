# Handoff — Phase 0B (Downtown Calgary data discovery)

Read [AGENTS.md](../../AGENTS.md), [status](PROJECT-STATUS.md), [decisions](DECISIONS.md), [integrity policy](06-DATA-INTEGRITY-POLICY.md) and [Phase 0B discovery](08-PHASE-0B-DATA-DISCOVERY.md) first. This checkpoint stops at the Phase 0B approval gate.

## State

- Phase 0A: **merged** to `main` via PR #1 (merge `87bc045`). Earlier "draft/unmerged" notes are superseded.
- Phase 0B: branch `discovery/phase-0b` from `87bc045`; documentation-only changes under `docs/calgary/`; draft PR targets `jessalynetc/living-calgary:main`. Ending SHA and PR link are in the PR metadata and task report.
- Agent: Claude Code (cloud), model `claude-opus-5-5` per session metadata.

## Environment notes (Claude Code Cloud)

The Default environment blocked all provider hosts (proxy 403). The owner approved a personal environment **`living-calgary`** allowing: data.calgary.ca, www.calgary.ca, www.calgarytransit.com, api.weather.gc.ca, wateroffice.ec.gc.ca, open.canada.ca, www.alberta.ca, open-meteo.com, www.openstreetmap.org, docs.overturemaps.org, eccc-msc.github.io. Hosts not allowed include dd.meteo.gc.ca, overpass-api.de and geodiscover.alberta.ca. No GDAL/pyproj (bbox→EPSG:3776 used a local TM formula). Nothing was installed.

## Reproduce

All metadata calls are listed in 08 §6 and the JSON `phase0b.access_log`. Portal metadata: `https://data.calgary.ca/api/views/<id>.json`. Counts: SODA `$select=count(*)&$where=within_box(<geom>,51.0610,-114.1000,51.0400,-114.0340)`. Scratch files (metadata JSON/PDFs) were kept outside Git.

## Next (only after owner approval)

Phase 0C per the 08 §5 ranking: E1 Multipatch conversion, E2 DEM + CGVD28 chain, E3 GTFS-RT CTrain coverage, then E4–E6. Each needs approved download ceilings and tooling (GDAL/pyproj or equivalent is not present). Do not create `cities/calgary/` or adapters.
