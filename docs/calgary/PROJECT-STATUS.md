# Project status

**Phase:** 0B (Downtown Calgary data discovery) — metadata discovery complete, awaiting owner review. **Owner approval:** Phase 0B approved (extent: Downtown only); 0B results pending review. **Next authorized phase:** none — Phase 0C is not started.

## Phase history

- **Phase 0A** — merged into `main` via [PR #1](https://github.com/jessalynetc/living-calgary/pull/1) (merge commit `87bc045`). This corrects the earlier "draft/unmerged" wording.
- **Phase 0B** — branch `discovery/phase-0b` from `87bc045`; delivered as a draft PR (see [handoff](HANDOFF.md)).

## Phase 0B results

- [08-PHASE-0B-DATA-DISCOVERY.md](08-PHASE-0B-DATA-DISCOVERY.md): downtown extent proposal (ASSUMPTION-DT-1, 10.77 km²), layer→source map, licence summary, gaps, ranked 0C plan.
- [preliminary-sources.json](preliminary-sources.json) schema v2: 36 sources — 24 `metadata_reviewed`, 1 `gap`, 11 out of 0B scope; 0 `technically_validated`. Plus 7 data-level gaps listed in 08 §4.
- Key facts: City 3D buildings are available as Multipatch FGDB (0.35 GB citywide); City 3D and DEM are EPSG:3776 / **CGVD28** (GSD95); 8,589 3D structures and 9,588 roof outlines in DT-1; downtown z-range 1033.7–1289.4 m (within the int16 bake limit); WSC 05BH004 sits inside DT-1 but uses an **assumed datum**; there is no ECCC weather station inside DT-1.

## Blocks and open risks

Licence conflict between the portal OGL v2.1 and the "All rights reserved" notice in the 3D/DEM metadata PDFs (OQ-1). The river water-surface source is missing. The Multipatch conversion toolchain and the vertical datum chain are untested. CTrain presence in GTFS-RT is unknown. Network access to the provider hosts required a new personal environment `living-calgary` (owner-approved in-session). Unapproved: estimated geometry, engine changes, compute/storage budget, deployment.

## Approval gate

Owner reviews Phase 0B, approves or revises ASSUMPTION-DT-1 (and the Beltline option), and decides on the 0C experiments, their download ceilings and tooling. Stop here.
