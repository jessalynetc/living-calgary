# Development roadmap

All milestones after Phase 0A are **proposed**. Dependencies include the preceding approval gate; no task below authorizes implementation. Jessalyn Li owns product scope, design, budget and merge/release approval. Agent responsibilities are suggested and interchangeable; use independent branches/checkouts and explicit file ownership for parallel work.

## Phase 0A — repository setup and architecture discovery

- **Objective:** establish a cloud-reproducible, evidence-based starting point without feature changes.
- **Dependencies:** access to the Calgary fork, upstream baseline and cloud checkout.
- **Deliverables:** dedicated branch, architecture/reuse audit, Seattle analysis, readiness assessment, preliminary inventory, shared instructions, integrity policy, storage options, roadmap and handoff; documentation commit/draft PR where supported.
- **Acceptance:** repository identity/fork/base SHA recorded; all requested documents present; sources explicitly unvalidated; code/workflows/packages/reference cities unchanged; checks and limitations recorded; diff reviewed; delivery status reported.
- **Risks:** incomplete provider access, inaccurate upstream claims, cloud quotas and permission gaps.
- **Agent responsibilities:** Codex performs audit/docs and records evidence; a later Claude review can independently challenge findings without starting features.
- **Owner gate:** review this checkpoint and explicitly approve or revise Phase 0B. PR stays draft/unmerged until owner action.

## Phase 0B — Calgary data discovery

- **Objective:** identify authoritative sources and legal/metadata constraints for a narrowly selected minimum city.
- **Dependencies:** 0A approval, owner geographic/priority direction, access to public provider documentation.
- **Deliverables:** expanded discovery inventory with official titles/provider links, terms/attribution evidence, documented endpoint candidates, published formats/CRS/datums/coverage/cadence/auth/size, gaps and a ranked 0C experiment plan.
- **Acceptance:** every proposed Phase 1 layer has traceable metadata or an explicit gap; unknowns stay null; metadata review is distinguished from technical validation; no adapters/large downloads/bakes; 0C sample plan has bounded sizes and success/failure criteria.
- **Risks:** licenses, stale portal records, external download hosts, incomplete 3D/LiDAR/transit coverage.
- **Agent responsibilities:** Codex GIS/transit metadata and sample planning; Claude environmental/civic/license documentation review on a separate branch. One integrator resolves overlapping inventory edits through PR review.
- **Owner gate:** approve Phase 0C experiment scope, any network/environment changes, download ceilings and proposed compute budget. Do not provision from a recommendation alone.

## Phase 0C — API and GIS technical validation

- **Objective:** prove technical/legal viability with bounded source samples before designing integrations.
- **Dependencies:** 0B evidence, approved terms and sample/download scope, prepared cloud environment and provider access.
- **Deliverables:** repeatable sample validation scripts/fixtures where licensed; actual endpoint/schema/timestamp results; GTFS joins and coverage; Multipatch conversion and DEM/control-point tests; CRS/vertical datum chain; elevation/river tests; measured RAM/disk/time; reproducibility manifest; proposed engine-change ledger and Phase 1 recommendation.
- **Acceptance:** samples decode and align against authoritative controls; failures documented; licenses permit intended outputs; missing/stale behavior tested; resource budgets measured; no full city bake or deployment unless explicitly added to scope.
- **Risks:** unsupported mesh/texture geometry, vertical shifts, CTrain feed gaps/auth, int16 elevation ceiling, worker memory, unavailable datum grids.
- **Agent responsibilities:** Codex geometry/terrain/CRS experiments; Claude feed parsing/provenance/freshness experiments and independent result review. Keep experiments isolated from production adapters.
- **Owner gate:** choose approved Phase 1 layers, accuracy/fallback policy, extent, necessary engine changes and compute/storage plan. Reject unproven features explicitly.

## Phase 1 — Minimum Living Calgary

- **Objective:** deliver the smallest trustworthy city with a coherent physical baseline and selected moving/natural layers.
- **Dependencies:** 0C acceptance and approved inputs/licenses/budget, engine gap decisions, verified Calgary coordinates and environment.
- **Deliverables:** `cities/calgary/` configuration, source records for validated sources, city-local bake/adapters/tests, bounded tiles outside Git with manifest/checksum, timezone/metric identity, source/health attribution, approved transit/weather and optional airport; separate PRs for approved generic engine changes.
- **Acceptance:** correct city/bounds/buildings/terrain/rivers; no Boston/Seattle regression; consistent CITY build/runtime; estimates clearly labeled; feeds obey freshness/privacy; reproducible cloud bake/run and browser acceptance evidence; no marine traffic; approved baseline experience works when feeds fail.
- **Risks:** official mesh conversion scope, download budget, river/bridge errors, route naming/playback and native deployment compatibility.
- **Agent responsibilities:** Codex city configuration/bake/geometry; Claude city feeds/tests/integrity review; owner directs visual/product acceptance. Separate branches and interfaces prevent concurrent edits to shared engine files.
- **Owner gate:** accept the minimum city and approve enrichment priorities. Public deployment remains a separate approval.

> Citywide expansion note (LC-024): the OSM API is only fit for Downtown + Beltline. Before a citywide bake, decide whether to allow `download.geofabrik.de` (Alberta extract) or another bulk OSM source.

## Phase 2 — Calgary-specific data enrichment

- **Objective:** add selected civic, mobility and environmental depth with provenance.
- **Dependencies:** stable minimum city, per-source 0C-style validation and approved privacy/license decisions.
- **Deliverables:** selected alerts, trip updates, river gauges/air quality, 311/traffic/permit/assessment/community/amenity layers; bounded adapters, sanitized fixtures, documented joins and retention. Not all candidates are commitments.
- **Acceptance:** each enabled source has validated registry/provenance, measured age/coverage, graceful failure, privacy-safe output, and product value; no unvalidated future building meshes or causal claims.
- **Risks:** personal information, source churn/terms, broad payloads, geography/year joins and UI overload.
- **Agent responsibilities:** divide by domain: Codex mobility/hydrology; Claude civic/community/environmental data with cross-review. Coordinate registry and layer IDs first.
- **Owner gate:** approve each layer batch, public fields/aggregation, narrative implications and next visual phase.

## Phase 3 — original visual identity and data storytelling

- **Objective:** develop Calgary's distinctive appearance and evidence-based stories.
- **Dependencies:** trusted data, approved design direction and accessible interaction requirements.
- **Deliverables:** owner-led art direction, Calgary landmarks/materials, seasonal treatment if approved, historical-map/year/tour prototypes, provenance-aware narrative rules and labeled creative abstractions.
- **Acceptance:** designs approved by Jessalyn; stories cite evidence and uncertainty; historical geometry/dates have validation; identity is original while credits remain; keyboard/screen-reader alternatives and reduced-motion behavior considered.
- **Risks:** visual style implying false measurement, overgeneralized Chinook/seasonal claims, inaccurate historic reconstruction, GPU budget and accessibility.
- **Agent responsibilities:** Codex renderer/performance feasibility and prototypes; Claude narrative/rules/provenance and accessibility checks; owner owns creative direction.
- **Owner gate:** accept visual/narrative direction and authorize release-candidate QA scope. Shader/engine changes remain separately reviewable.

## Phase 4 — QA, performance and deployment

- **Objective:** qualify and release an approved, reliable cloud-hosted application.
- **Dependencies:** accepted product scope, deployment/provider/budget/region decisions, licensed tile distribution and durable persistence plan.
- **Deliverables:** offline/live/GIS/visual/accessibility/performance matrix, real-browser/device coverage, failure/reconnect/load/soak checks, rollback and backup/restore evidence, reviewed CI/deployment changes, runbooks, retention/monitoring and release candidate.
- **Acceptance:** owner-approved measurable performance/accessibility/data-quality targets met; no secret exposure; streams work through chosen proxy; backups restore; restart/retention and host costs verified; attribution complete; release reproducible from GitHub and versioned artifacts.
- **Risks:** free-host sleeping/stream limits, storage growth/egress cost, device regressions and operational data outages.
- **Agent responsibilities:** Codex performance/GIS/build and deploy rehearsal; Claude reliability/data freshness/accessibility and independent release review. Owner approves services, public launch and merge/release.
- **Owner gate:** explicit provisioning/deployment/launch approval and merge authorization; do not infer either from roadmap approval.
