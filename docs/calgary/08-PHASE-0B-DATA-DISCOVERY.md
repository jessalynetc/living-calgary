# Phase 0B — Downtown Calgary data discovery

**Status:** metadata discovery complete; awaiting owner review at the Phase 0B gate. **Date:** 2026-12-20 (UTC). **Branch:** `discovery/phase-0b` from `main` @ `87bc045`.

Labels used throughout: **FACT** (read from a provider response, cited), **ASSUMPTION** (proposal, not approved), **OPEN QUESTION** (unresolved), **DECISION** (owner-approved). Every source is at most `metadata_reviewed`; **none is `technically_validated`**. Machine-readable details: [preliminary-sources.json](preliminary-sources.json) (`phase0b` block per source).

Method: anonymous reads of City of Calgary portal metadata (`/api/views/<id>.json`), two metadata PDFs, licence pages, MSC GeoMet OGC API collection/station metadata, and SODA **count/extent aggregates only**. No data files (ZIP/GDB/DWG/TIF/GTFS/protobuf) were downloaded. No packages installed.

## 1. Downtown extent proposal — ASSUMPTION-DT-1 (pending owner approval)

DECISION (owner): Phase 0B extent is Downtown Calgary only.

FACT — source: City of Calgary *Community District Boundaries* (`surr-xmvs`, the dataset behind map view `ab7m-fwn6`), OGL–City of Calgary v2.1, queried 2026-12-20T02:14Z. Polygon extents (WGS84):

| Community (code) | South | West | North | East |
|---|---|---|---|---|
| Downtown Commercial Core (DNC) | 51.04375 | -114.08383 | 51.05081 | -114.05539 |
| Eau Claire (EAU) | 51.05042 | -114.08341 | 51.05681 | -114.06747 |
| Chinatown (CHN) | 51.04920 | -114.06763 | 51.05646 | -114.05772 |
| Downtown West End (DNW) | 51.04455 | -114.09473 | 51.05140 | -114.08318 |
| Downtown East Village (DNE) | 51.04318 | -114.05785 | 51.05102 | -114.04068 |
| *Optional:* Beltline (BLN) | 51.03003 | -114.09472 | 51.04486 | -114.04281 |

Union of the five core communities (FACT): S 51.04318, W -114.09473, N 51.05681, E -114.04068.

**ASSUMPTION-DT-1 proposed bbox (WGS84):** `south 51.0400, west -114.1000, north 51.0610, east -114.0340`. That is the core union plus roughly 400–500 m margins, so it takes in the opposite (north) bank of the Bow River (Sunnyside/Hillhurst/Crescent Heights edge, Prince's Island and St. Patrick's Island) and the Bow–Elbow confluence / Inglewood bank east of East Village. The margins are a judgement call and have not been checked against the river polygons. That check is part of 0C experiment E4. *Beltline option:* same bbox with `south 51.0280`.

| Extent | Area (km², spherical) | vs Seattle pack | vs Boston pack |
|---|---|---|---|
| 5 core communities (union bbox) | 5.73 | 0.45 % | 0.24 % |
| **ASSUMPTION-DT-1** | **10.77** | **0.84 %** | **0.46 %** |
| DT-1 + Beltline | 16.93 | 1.32 % | 0.72 % |
| Seattle `cities/seattle/city.json` bounds | 1,280.97 | — | — |
| Boston `cities/boston/city.json` bounds | 2,356.98 | — | — |

Implication (FACT from §3 counts): the elevation range downtown is 1033.7–1289.4 m (ground minimum to rooftop maximum). That sits well inside the int16×16 ceiling (~2048 m) recorded as ENG-03, so ENG-03 is **not triggered** for this extent.

## 2. Phase 1 layer → source map

"Count" = features within DT-1 from SODA `count(*)` (02:14–02:15Z). CRS/datum as stated by the provider.

| Proposed Phase 1 layer | Source (id) | Format / CRS / vertical | Downtown | Cadence / last updated | Status |
|---|---|---|---|---|---|
| 3D buildings | 3D Buildings – Citywide (`cchr-krqg`) | Multipatch FGDB zip (0.35 GB citywide) + DWG; EPSG:3776; **CGVD28**, GSD95 | 8,589 structures; max height 243.14 m | Annual; LiDAR 2018 + 2020 updates; rows 2026-12-18 | metadata_reviewed; licence conflict (OQ-1) |
| Footprints / roof outlines | Buildings (`uc4c-6kbd`) | Multipolygon; WGS84 | 9,588 | Quarterly; 2026-12-01 | metadata_reviewed |
| Terrain | DEM 2 m (`eink-tu9p`) | GeoTIFF/ASC citywide 1.31 GB; ATS-tiled ASC/XYZ 1.5 GB; EPSG:3776; **CGVD28**, GSD95; bare earth | Citywide (stated) | Irregular; 2022 + 2024 | metadata_reviewed; licence conflict (OQ-1) |
| River (Bow/Elbow) geometry | Hydrology – Line (`5fk8-xqeu`) | Lines; WGS84; 2D cadastral river boundary | 18 lines | Irregular; **2016-09-07** | metadata_reviewed — **not a water surface** → gap G-2 |
| Roads | Street Centreline (`4dx8-rtm5`) | Lines; WGS84 | 2,517 segments | Quarterly; 2026-12-02 | metadata_reviewed |
| Bridges | Bridges (`vchq-db2i`); Plus 15 (`fu7z-c7ar`) | Text geometry / multipolygon; no deck elevation | ? / 85 | Monthly | metadata_reviewed → gap G-3 |
| Parks | Parks (`g9tt-m7s3`) | Multipolygon; CRS not stated | 74 | Monthly; 2026-12-01 | metadata_reviewed |
| City limit (context) | City Boundary (`7t9h-2z9s`) | Polygon; WGS84 | n/a | Irregular; 2026-12-01 | metadata_reviewed |
| Community labels | Community District Boundaries (`surr-xmvs`) | Multipolygon; WGS84 | 5 (+BLN) | Irregular | metadata_reviewed |
| Rail (CTrain) geometry | Tracks – LRT (`ic67-rkd7`); LRT Stations (`2axz-xm4q`) | Lines/points; 2D | 628 / 14 | Irregular / monthly | metadata_reviewed |
| Transit schedule | Calgary Transit Scheduling Data (`npk7-z3bj`) | GTFS ZIP 21.6 MB (citywide only) | expected | Irregular; 2026-12-01 | metadata_reviewed |
| Buses + CTrain live | GTFS-RT Vehicle Positions (`am7c-qe3u`) | protobuf; 30 s | **unknown** (OQ-3) | Continuous | metadata_reviewed |
| Trip updates / alerts | `gs4m-mdc2` / `jhgn-ynqj` | protobuf; 30 s | unknown | Continuous | metadata_reviewed (P2 layers) |
| Weather (observed) | ECCC climate-hourly / SWOB | OGC API GeoJSON | **No station in DT-1**; nearest YYC-area stations | real-time / archive | metadata_reviewed → gap G-4 |
| Weather (estimated) | Open-Meteo | JSON | any point (model) | continuous | metadata_reviewed; free tier non-commercial only |
| River flow/level | WSC 05BH004 Bow River at Calgary | OGC API; LEVEL + DISCHARGE | **inside DT-1** | real-time (30-day window) | metadata_reviewed; **ASSUMED DATUM** (G-5) |
| Elbow flow/level | WSC 05BJ001 / 05BJ010 | same | outside DT-1 (upstream) | real-time | gap G-6 (no downtown gauge) |
| Air quality | ECCC AQHI Calgary (IAKID) | OGC API / XML | city-level index (NAPS 90228 Calgary Central among 3) | not stated | metadata_reviewed |
| Air quality (provincial) | Government of Alberta | — | — | — | gap G-8 (terms/portal not located) |

## 3. Licence and attribution summary

| Licence | Applies to | Key terms (FACT, quoted/summarised from licence page) | Required attribution |
|---|---|---|---|
| Open Government Licence – City of Calgary **v2.1** ([terms](https://data.calgary.ca/d/Open-Data-Terms/u45n-7awa)) | All City portal datasets above | Worldwide, royalty-free, perpetual, non-exclusive; commercial use allowed; copy/modify/publish/distribute. Excludes personal information, third-party rights, City names/crests/logos; no endorsement; as-is; Alberta law. Version in force at access date governs. | Provider statement, else: “Contains information licensed under the Open Government Licence – City of Calgary.” + link where possible. Transit records also list attribution link calgarytransit.com |
| ECCC Data Servers End-use Licence **v2.1.1 (Aug 2026)** ([page](https://eccc-msc.github.io/open-data/en/licence/)) | Climate/SWOB, WSC hydrometric, AQHI | Same permissive grant incl. commercial; weather alerts must not be altered in content or intent | “Data Source: Environment and Climate Change Canada” (fallback: “Contains information licenced under the Data Server End-use Licence of Environment and Climate Change Canada.”) |
| CC BY 4.0 + Terms ([licence](https://open-meteo.com/en/licence), [terms](https://open-meteo.com/en/terms)) | Open-Meteo | Free API **non-commercial only**; <10,000 calls/day, 5,000/h, 600/min | Link next to displayed data: “Weather data by Open-Meteo.com” |
| ODbL ([OSM](https://www.openstreetmap.org/copyright)) | OSM; Overture Buildings theme (plus CC BY 4.0 parts) | Share-alike for derived databases | “© OpenStreetMap contributors”; state ODbL |

**OPEN QUESTION OQ-1 (licence conflict):** The 3D-building metadata PDF (updated 2022-04-03) and the DEM metadata PDF (updated 2025-03-25) both carry “COPYRIGHT © The City of Calgary. All rights reserved. No part of this propriety product may be reproduced … without the written consent of The City of Calgary and a license agreement.” Both portal records point to OGL v2.1. Which one takes precedence for these attachments has not been established. Publishing derived meshes/terrain should wait for owner review or written clarification from the City (GBS steward contact is listed in the PDFs; not contacted).

## 4. Gaps

**Blocking (must be resolved before choosing Phase 1 physical layers):**

- **G-1 Vertical datum chain.** FACT: City 3D and DEM are CGVD28 (GSD95). Engine bake expectations and any conversion to CGVD2013/ellipsoid (needed if mixing with other sources) are untested. Experiment E2.
- **G-2 River surface.** Hydrology–Line is a 2016 cadastral land/river boundary, not a water polygon, bank, or surface elevation. A water-surface model for the Bow/Elbow has no source yet. Candidates are the DEM's flat water returns (E4) or OSM water polygons (ODbL).
- **G-3 Multipatch conversion feasibility** (E1). Format confirmed; conversion with the existing toolchain is unknown (0A found no GDAL/Python GIS stack).
- **G-9 / OQ-1 Licence conflict** on the 3D and DEM attachments (blocks publication, not 0C internal testing).

**Non-blocking (Phase 1 can proceed with labelling or omission):**

- G-3b Bridges: no deck elevations; the Bridges geometry is a text column. The bake may synthesise decks, so label them estimated.
- G-4 No ECCC weather station inside DT-1. Airport-area observations must be labelled with the station name and distance; Open-Meteo is estimated.
- G-5 WSC 05BH004 uses an **ASSUMED DATUM**. Stage cannot drive a river surface elevation. Show discharge/level as gauge readings only.
- G-6 No Elbow gauge downtown (05BJ001 and 05BJ010 are upstream).
- OQ-3 CTrain presence in GTFS-RT is unknown (E3).
- G-7 GTFS-RT exact download URLs and rate limits are unconfirmed (portal blob form).
- G-8 Alberta provincial AQ portal/terms not located; ECCC AQHI is available.
- DEM `rowsUpdatedAt` (2020-12-14) disagrees with the 2022–2024 filename and "Date of Last Update 2024-06" (OQ-2).

**Deferred (out of Phase 0B scope):** marine (disabled by design); OSM/Overture extracts; 311, permits, assessments, profiles, StatsCan, traffic incidents/cameras, snow clearing, flood maps, historic limits; pathways downtown coverage; airport; layers outside downtown.

## 5. Ranked Phase 0C experiment plan (proposal — not started; needs owner approval of downloads/tooling)

Resource estimates are planning ASSUMPTIONS, not measurements.

| # | Experiment | Objective | Sample source | Download ceiling | Expected RAM / disk / time | Success criteria | Failure criteria |
|---|---|---|---|---|---|---|---|
| **E1** | 3D building format conversion | Prove Multipatch → engine-bakeable mesh for DT-1 | `Buildings_3D.gdb.zip` (only artefact offering Multipatch citywide; ATS-section shapefiles "upon request") | **400 MB** (stated 0.35 GB) | ≤4 GB RAM; ≤2 GB disk; ≤1 h | Clip to DT-1 yields ≈8,589 structures (±1 %); watertight-enough meshes; tallest = 243.14 m ±0.5 m; footprints align with `uc4c-6kbd` within 1 m after EPSG:3776→WGS84 | Driver cannot read Multipatch without disallowed tooling; count/height mismatch >1 %; misalignment >2 m |
| **E2** | Terrain + vertical datum | DT-1 DEM subset in engine range; confirm CGVD28 handling | ATS-section DEM zip — fetch only DT-1 sections if the archive allows ranged/partial extraction; otherwise owner decides on the 1.5 GB pull | **1,500 MB** worst case (target <50 MB if partial) | ≤2 GB RAM; ≤3 GB disk; ≤45 min | Ground z at 3D building perimeters matches `grd_elev_min/max_z` within 0.3 m; range 1033–1100 m; documented datum chain (CGVD28 / GSD95 → engine) | Offsets >0.5 m unexplained; datum grid unavailable; int16 quantisation error >0.1 m |
| **E3** | GTFS-RT CTrain coverage | Measure whether vehicle positions include CTrain and downtown coverage | `am7c-qe3u` vehicle positions + `npk7-z3bj` static GTFS (route_type join) | **30 MB** (21.6 MB static + ≤20 polls ≈12 KB each, ≥30 s apart) | <512 MB; <100 MB; 15 min across a weekday service period | Header timestamp age <90 s; ≥1 CTrain (route_type 0) vehicle in feed; vehicles inside DT-1 counted; trip_id join rate ≥95 % | No rail vehicles across polls in service hours; stale timestamps; auth/rate refusal |
| E4 | River surface & banks | Derive Bow/Elbow water extent/elevation for DT-1 | DEM subset from E2 + Hydrology–Line | 0 extra | reuse E2 | Water polygon consistent with river-boundary lines; surface z plausible vs banks; documented as estimated | Cannot separate water from bare earth |
| E5 | WSC 05BH004 semantics | Confirm units, symbols, provisional flags, timestamps | OGC API hydrometric-realtime (last 24 h) | 1 MB | trivial | Fields parse; timezone confirmed; ASSUMED DATUM recorded | API refusal; missing fields |
| E6 | Weather observation fitness | Compare YYC-area SWOB vs Open-Meteo for DT-1 | swob-realtime, Open-Meteo point | 1 MB | trivial | Provider timestamps; station distance documented | — |

## 6. Evidence log (UTC, 2026-12-20)

- 02:12:42–44 — Proxy `connect_rejected` HTTP 403 for data.calgary.ca, www.calgarytransit.com, api.weather.gc.ca, wateroffice.ec.gc.ca, open.canada.ca, overpass-api.de, open-meteo.com, www.alberta.ca, geodiscover.alberta.ca. The owner approved a personal `living-calgary` environment allowing the official hosts. No mirrors or caches were used.
- 02:13:17–20 — 12 portal metadata records HTTP 200; 02:13:33 terms page; 02:13:51 building metadata PDF; 02:13:52 DEM metadata PDF.
- 02:14:04 — Community list (sector CENTRE). 02:14:39–02:15:07 — counts/extents.
- 02:15:07 — calgarytransit.com guessed developer paths HTTP 404 (site response).
- 02:15:16–29 — MSC GeoMet collections, hydrometric/climate/SWOB/AQHI station queries.
- 02:15:44 — eccc-msc.github.io proxy 403; host approved; licence read 02:18:34.
- 02:15:44–46 — Open-Meteo licence/terms, OSM copyright, Overture attribution, Alberta AQHI page.
- Bbox → EPSG:3776 for the 3D count used a local transverse-Mercator formula (GRS80, CM −114°, k0 0.9999). The NAD83/WGS84 difference (~1 m) was ignored, so the count is approximate.
