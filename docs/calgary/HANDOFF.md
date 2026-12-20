# Handoff — Phase 0C (API and GIS technical validation)

Read [AGENTS.md](../../AGENTS.md), [status](PROJECT-STATUS.md), [decisions](DECISIONS.md), [integrity policy](06-DATA-INTEGRITY-POLICY.md), [0B discovery](08-PHASE-0B-DATA-DISCOVERY.md) and [0C validation](09-PHASE-0C-VALIDATION.md). This checkpoint stops at the Phase 0C gate.

## State

- `main` = `87bc045` (0A). PR #2 (0B, `discovery/phase-0b` @ `c46d03b`) was unmerged at 0C start.
- 0C branch `validation/phase-0c` from `c46d03b`; draft PR base `discovery/phase-0b`. If PR #2 merges first, retarget the 0C PR to `main`.
- Agent: Claude Code cloud, model `claude-opus-5-5` per session metadata.

## Environment (Claude Code Cloud, `living-calgary`)

The allowlist was unchanged in 0C. Not allowlisted (owner approval needed): `cdn.proj.org` (CGVD2013/NTv2 grids), `api.open-meteo.com`. Installed with owner approval (LC-018): apt GDAL 3.8.4 / PROJ 9.4.0 / pyproj 3.6.1. The bindings are built for **Python 3.12**, so use `/usr/bin/python3.12` or the venv `.geo/venv-0c` (system site-packages; numpy pinned 1.26.4 for the GDAL ABI). `npm ci` was run (node_modules gitignored). A fresh container needs these installs repeated. No setup script was saved.

## Reproduce

See [experiments/phase-0c/README.md](../../experiments/phase-0c/README.md). Raw data lands in `experiments/phase-0c/_work/` (gitignored) and is never committed (LC-019). Portal attachment URLs redirect to 300 s signed S3 URLs; `common.signed()` resolves them fresh.

## Next (only after owner approval)

Phase 1 scope per 09 §7. Creating `cities/calgary/`, engine changes (ENG-08–12), production adapters, a full bake, paid services and deployment all still require explicit approval.
