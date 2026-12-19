# Preliminary data source inventory

The machine-readable [preliminary-sources.json](preliminary-sources.json) is a **documentation-only discovery inventory**. Every source was supplied as a research lead in the owner's Phase 0A brief. No Calgary dataset, provider schema, license, authentication policy, endpoint, spatial coverage or update cadence was technically validated in this checkpoint. The generic portal header probe was blocked by the environment proxy before reaching the provider.

Source names in the JSON are **candidate labels from the brief**, not verified official dataset titles. Each entry has a stable project discovery ID, provider, category, documentation URL (null where none was supplied), confirmed API endpoint (null), expected format/coverage/frequency (null if unknown), license/auth status, discovery/validation states, proposed application, limitations and outstanding questions. Proposed coverage is labeled as a target, not a claim about actual coverage. Format hypotheses for GTFS are explicit hypotheses, not verified downloads.

## Source groups

- GIS: official 3D, footprints, DEM, community boundaries, parks, pathways, hydrology, OpenStreetMap, Overture.
- Transit/mobility: static GTFS, positions, trip updates, alerts, incidents and cameras.
- Environment: ECCC, Water Survey of Canada, Open-Meteo, Alberta monitoring, flood maps, snow clearing lines.
- Civic/history: 311, building/development permits, assessments, community profiles, Statistics Canada and historic limits.

Dataset IDs and owner-supplied URLs are preserved without converting Socrata landing pages to guessed `/resource/` endpoints. Broad sources without a supplied link remain null pending discovery. Missing sources for official city limits, road/bridge detail, airport configuration, amenities, schools/childcare, events and historical maps remain explicit Phase 0B gaps; no invented datasets fill them.

## Why this is separate from the runtime registry

`shared/model.ts:114` defines upstream `SourceRecord`; `IntegrationStatus` at line 104 has integrated, needs-key, baked, verified, restricted, unavailable and rejected states, but no discovered state. The runtime loader reads `cities/<id>/registry/*.json` and `registry/*.json` (`server/src/core/load.ts`). This file stays under `docs/calgary/`, has `inventory_kind: documentation-discovery`, and declares `runtime_registration: false`. It is not a `SourceRecord[]` and no adapter points to it.

In Phase 0B, enrich documentation with authoritative metadata and licensing evidence while keeping technical validation separate. In Phase 0C, use small bounded samples to establish actual endpoints, formats, timestamps, schemas, CRS/datum, coverage, auth, rate limits and output reproducibility. Only then propose runtime records matching upstream types. `verified` needs a dated technical result; `integrated` additionally needs a working adapter and reviewed behavior. No runtime schema change is proposed by Phase 0A.

## Research and validation requirements

For each source: confirm dataset identity/provider; read the exact reuse/attribution terms including derived-data redistribution and privacy; obtain documented API/download URL, auth and limits; record actual extent/CRS/vertical datum and date/cadence; compare a small sample against known authoritative controls; measure timestamps/staleness and schema limits; preserve query/version/checksum/test date and negative results. A source can be public but unsuitable, stale or restricted. Phase 0B metadata discovery does not by itself make it a Phase 0C validated integration.
