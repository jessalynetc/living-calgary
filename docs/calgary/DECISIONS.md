# Decisions and proposed changes

Status is explicit: **authorized constraint** comes from the owner's Phase 0A brief; **executed setup choice** is within that scope; **proposed** awaits approval. No roadmap decision is implicitly approved.

| ID | Status | Decision / evidence / consequence |
|---|---|---|
| LC-001 | Authorized constraint | GitHub fork `jessalynetc/living-calgary` is project source of truth; cloud-only reproducibility; preserve upstream engine/reference cities/license |
| LC-002 | Executed setup choice | Created `discovery/phase-0a` at baseline `a0ba8ba50f7724fda38c9d2cc91703f7df4dee53`; no upstream merge or history rewrite |
| LC-003 | Executed setup choice | Calgary documentation under `docs/calgary/`; no inherited doc overwritten; repository `AGENTS.md` canonical and `CLAUDE.md` delegates to it |
| LC-004 | Executed setup choice | Discovery inventory separated from runtime registry because upstream SourceRecord has no discovery status; null unknowns; 28 unvalidated leads |
| LC-005 | Authorized constraint | No implementation, dependency installation, large downloads, workflow/settings changes, services or deployment in 0A; owner approval before next phase/main merge |
| LC-006 | Proposed | Follow Seattle's minimal config/generic GTFS pattern, keeping local additions in a future Calgary pack; official 3D/terrain through city-local bake if samples work |
| LC-007 | Proposed | Minimum-city extent and acceptable estimated fallback require owner selection after discovery; no regional/mountain commitment |
| LC-008 | Proposed | `America/Edmonton`, metric display and no marine adapters; owner selects date/time convention and approved Phase 1 moving/natural layers |
| LC-009 | Proposed | Cloud object artifacts + bounded GIS compute + durable single Node/SQLite host; choose vendor/budget/region only after measured size/runtime and license checks |
| LC-010 | Proposed | Review existing CI before enabling/modifying; retain offline city matrix, later extend image smoke for Calgary if approved |

## Separate candidate engine-change ledger

Nothing in this table was implemented or approved. Each needs a minimal reproduction/acceptance test, backward-compatible design, separate PR and owner scope approval. An upstream PR is not authorized by this ledger.

| ID | Finding | Candidate boundary and alternative | Next evidence |
|---|---|---|---|
| ENG-01 | `web/src/ui/clock.ts:28` names Green/Mattapan in playback; `fleet.ts:101` assumes Boston consist counts | Optional generic route/consist metadata; avoid arbitrary city route names in engine. Alternative: explicitly limit playback/fidelity in first release with owner approval | CTrain actual route IDs, replay fixture and screenshot |
| ENG-02 | `web/src/engine/sky.ts:52`, City seasons enum only supports north/south/evergreen | Optional phenology/calendar configuration preserving defaults. Alternative: label current seasonal visuals representative | Calgary phenology evidence and approved visual requirements |
| ENG-03 | `tools/bake/bake.py:151,432,664` clips/casts absolute elevations to int16 at ×16 | Investigate vertical origin/range/format compatibility only if actual chosen region exceeds it. Alternative: restrict approved extent | Real DEM/model extrema and round-trip test |
| ENG-04 | History `FrameRow`/`writeFrame` drops basis/provider metadata and substitutes zero for missing alt/speed | Versioned history serialization preserving unknowns/provenance, migration/replay design. Alternative: disable/limit affected playback until reviewed | Missing-value fixture and city-independent regression plan |
| ENG-05 | Generic water level heuristics are not a river hydraulic model | Prefer validated city bake geometry; only extend renderer/env model if multiple reach elevations/flow visualization require it. No global tide substitution | Bow/Elbow sample surface/bridge/terrain alignment |
| ENG-06 | Generic bake worker count minimum four versus two-CPU quota | Optional bounded worker control if measured memory warrants; preserve output compatibility. Alternative: larger GIS compute | Small-run RSS/time by worker count in approved 0C scope |
| ENG-07 | City UI panels/routes have no plugin hook | Defer feature demand; prefer existing entity/event/overlay contracts. Generic hook only with concrete approved need | Product requirement and minimal interface proposal |

## Owner decisions pending

Approve/revise 0A and 0B; prioritize extent and core data; define acceptable geometry/weather estimates; choose source/license/privacy standards for publication; approve any 0C network/tooling/sample/budget changes; later select hosting, retention, style, implementation scope and merge/release gates. No paid service or deployment choice has been made.
