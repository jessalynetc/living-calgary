# Vibe Coding usage — Phase 0A

Actual values only. This is an evidence checkpoint, not a token/billing estimate. [validation-evidence.json](validation-evidence.json) contains the machine-readable inspected-path list and results. Git diff/PR metadata supplies final file/commit counts.

| Metric | Actual value / availability |
|---|---|
| Coding agent | OpenAI Codex Cloud |
| Model | GPT-6, as identified by session instructions; exact deployment/build ID unavailable |
| Sub-agents / Claude executions | 0 / 0; collaboration setup documented, no parallel agent execution performed |
| User task prompts | 1 substantive Phase 0A task brief; environment-context messages excluded |
| Input tokens | Unavailable: session did not expose usage telemetry |
| Output tokens | Unavailable: session did not expose usage telemetry |
| Total task duration | Unavailable: exact task-start/end telemetry not exposed; not estimated from command/test timing |
| Inspection timestamp | First recorded environment snapshot `2026-12-19T22:54:49Z`; this is not asserted to be task start |
| Files inspected | 63 explicit paths recorded, through full reads, excerpts or targeted search matches; minimum enumerated scope, not every line of every file |
| Files created | 17 verified tracked additions: 2 shared instruction files, 13 requested Calgary Markdown documents, 2 JSON inventories/evidence files; confirmed by staged Git diff |
| Existing tracked files modified | 0; staged scope check confirmed |
| Total shell commands | Unavailable as a complete instrumented count (compound commands/subprocesses included); do not confuse tool calls with commands |
| Commands evidenced | Git status/remotes/log/branch/ls-remote; GitHub metadata/issues/settings read; OS/tool/resource/GDAL/Python/browser checks; validation commands below; final documentation/diff/delivery checks |
| Dependency installations | 0 |
| Large dataset downloads / bakes / deployments | 0 / 0 / 0 |

## Actual validation

| Check | Result |
|---|---|
| Boston typecheck / production build | Passed / passed |
| `npm test` | 6 test files passed; 68 tests passed |
| Seattle typecheck / production build | Passed / passed |
| `CITY=seattle npm test` | 5 test files passed; 54 tests passed, 2 tile tests skipped |
| Native SQLite | In-memory query succeeded, SQLite 3.53.2; server created a disk database |
| Feed-disabled Seattle local server | Correct page title and initial SSE snapshot; zero sources; health HTTP 200 with `ok:false`; process stopped |
| Browser readiness | Playwright launched system Chromium 156 headless; WebGL2 context true; no visual scene/GPU benchmark |
| Calgary portal HEAD | Proxy CONNECT HTTP 403; no provider validation |
| Actions settings read | GitHub HTTP 403; enabled state unavailable, no changes made |
| Documentation/scope review | Recorded in final `documentation_checks` evidence and task report |

Preinstalled dependencies and Boston tiles were used. No Calgary endpoints, GIS conversion, vendor quotas/prices, Claude environment, persistent-host durability or public deployment were validated. Final push/PR results and ending SHA are delivery outcomes recorded by GitHub and the task report; they cannot be inferred from this pre-commit document.

# Vibe Coding usage — Phase 0B

| Metric | Actual value / availability |
|---|---|
| Coding agent | Claude Code (cloud session, started from iOS) |
| Model | `claude-opus-5-5` (session `configured_model` and `last_served_model`) |
| Sub-agents | 0 |
| User task prompts | 1 Phase 0B brief + 2 in-session environment approvals (environment creation, licence host) |
| Input / output tokens | Unavailable: not exposed to the agent |
| Duration | Session created 2026-12-20T02:12:20Z (session metadata); end time recorded in the PR timestamp |
| Network requests to providers | Metadata/terms/count requests only (listed in 08 §6); 2 metadata PDFs (~1.2 MB total) |
| Data file downloads / installs / bakes / deployments | 0 / 0 / 0 / 0 |
| Files created / modified | 1 created (08 doc); 6 modified (inventory JSON, status, handoff, decisions, changelog, this file) |
| Cloud environment changes | Created personal environment `living-calgary` (owner-approved), then added one host (owner-approved) |

## Phase 0B validation

| Check | Result |
|---|---|
| `preliminary-sources.json` parses; all `technically_validated` false | Passed (36 sources) |
| Local Markdown links in changed docs | Passed (0 broken) |
| Diff scope | Only `docs/calgary/` (6 modified, 1 added) |
| Credential scan (grep for key/token/password/AKIA patterns) | No matches; signed S3 redirect URLs were not recorded |
| `npm run typecheck` | **Not passable in this environment**: `error TS2688: Cannot find type definition file for 'node'` — `node_modules` absent in fresh container; installing dependencies is out of scope. No source code changed. |
| `npm test` | **Not run**: `sh: 1: vitest: not found` (same cause) |

# Vibe Coding usage — Phase 0C

| Metric | Actual value / availability |
|---|---|
| Coding agent / model | Claude Code (cloud); `claude-opus-5-5` per session metadata |
| Sub-agents | 0 |
| User prompts | 1 Phase 0C brief + 2 "continue" after interruptions |
| Tokens | Unavailable to the agent |
| Installs | apt: gdal-bin, python3-gdal, proj-bin, python3-pyproj, python3-numpy, time; pip (venv `.geo/venv-0c`): shapely, duckdb, numpy<2, scipy<1.14, rasterio, mapbox_earcut, pillow, requests, gtfs-realtime-bindings (versions in DECISIONS LC-018); `npm ci` |
| Downloads | 368.8 MB Multipatch GDB; 11.2 MB DEM (compressed, range reads); 21.6 MB static GTFS; 30 × ~11.7 KB vehicle positions; 0.8 MB trip updates; 9.4 MB roof outlines; 0.1 MB city boundary; 60 KB Terrarium; ~3.3 MB SWOB/station JSON |
| Environment changes | None (existing `living-calgary` allowlist sufficed) |
| Bakes / deployments / `cities/calgary/` / engine edits | 0 / 0 / not created / none |

## Phase 0C validation

| Check | Result |
|---|---|
| `npm ci` | exit 0 (lockfile unchanged) |
| Boston `npm run typecheck` / `npm test` / `npm run build` | pass / 6 files, 64 passed + 4 skipped / pass |
| Seattle `CITY=seattle` typecheck / test / build | pass / 5 files, 54 passed + 2 skipped / pass |
| Skips | baked-tile tests (`describe.skipIf(!existsSync(meta.json))`); no `web/public/city` in this container. 0A's 68 Boston passes ran with supplied Boston tiles, so this is an environment difference, not a regression |
| JSON parse (`preliminary-sources.json`, `manifest.json`, `results/*.json`) | pass |
| Local doc links in changed Markdown | pass (0 broken) |
| Credentials scan of staged diff (AKIA, X-Amz-Signature, api_key/password/secret/bearer) | no matches |
| Raw data in diff | none: no .zip/.tif/.parquet/.pb/.asc/.geojson/.gdb, no file >200 KB; only scripts, manifest, aggregate results JSON (44 KB) and docs |
| Diff scope | `docs/calgary/` + `experiments/phase-0c/` only |
| Re-run after final edits | Boston typecheck pass, 64 passed + 4 skipped; Seattle typecheck pass, 54 passed + 2 skipped |

# Vibe Coding usage — Phase 2A

Agent: Claude Code (cloud). Work done by the agent: data validation scripts (`experiments/phase-2a/`), city-local bake steps (`cities/calgary/bake/calgary_layers.py`, `ctrain_schedule.py`), the scheduled CTrain feed and its tests, config, screenshots, docs. Owner decisions taken from the brief (LC-033 … LC-036); every engine change was held back for the owner (min_height, edge fog, 120 m cap). One context compaction happened mid-phase; facts in doc 10 come from saved result files, not memory.

## Phase 2A validation

Typecheck, all three cities' tests and builds, JSON parse, credential scan: see the PR description for the exact results.
