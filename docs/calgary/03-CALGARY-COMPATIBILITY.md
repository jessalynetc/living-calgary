# Calgary compatibility analysis

All capabilities below are proposals, not approved implementation requirements. Feasibility is architectural assessment, not validated source availability. Priorities: **P0** investigate in 0B/0C before choosing Phase 1; **P1** candidate minimum city; **P2** later enrichment; **P3** later storytelling. Owner selects scope after evidence.

| Proposed capability | Feasibility / route | Data dependencies and technical risks | Priority |
|---|---|---|---|
| Calgary city boundaries | High, configure extent; optional boundary overlay | Authoritative municipal limits still to discover; bounding box is not the legal polygon | P0/P1 |
| Downtown skyline | High with verified geometry | Centre/bounds and landmark coverage; fallback height estimates cannot be presented as measured | P0/P1 |
| Official 3D buildings | Conditional city-local bake extension | Candidate cchr-krqg; delivery format, Multipatch/Z/textures, datum, redistribution and freshness unknown | P0, P1 if viable |
| Building footprints | High, bake input with schema conversion | uc4c-6kbd; IDs, polygon validity, height availability, model deduplication | P0/P1 |
| LiDAR-derived terrain | Conditional city-local raster processing | eink-tu9p is a candidate DEM, not proof of raw LiDAR; bare-earth vs surface, datum/nodata and coverage | P0/P1 |
| Roads | High via generic OSM baseline | Regional extract/terms and official alternatives; lane counts may be inferred | P1 |
| Bridges | Conditional for accuracy | Deck elevations/clearance and structural geometry; generic bake synthesizes arches | P0/P1 |
| Railways | High baseline, conditional fidelity | OSM plus GTFS, vertical separation/tunnels and grade crossings | P1 |
| Bow and Elbow Rivers | Conditional river geometry | Hydrology candidate, banks/slopes/datum; no ocean/tide substitution; discharge is not stage/elevation | P0/P1 |
| Parks | High land-use layer | g9tt-m7s3; boundary/attribute and maintenance-date checks | P1 |
| Pathways | High geometry, conversion may be needed | grtb-2v3j; line semantics, width/elevation/accessibility not assumed | P1/P2 |
| Community boundaries | High named areas/overlay | ab7m-fwn6; stable names/IDs, polygon joins, coordinate order | P1 |
| Regional landscape | Conditional, bounded view recommended | Extent choice, extract sizes, local projection distortion, int16 elevation limit ~2048 m | P0 decision/P2 |
| Transit buses | High if GTFS-RT accessible | am7c-qe3u/static feed, auth, protobuf, timestamps, route/trip joins, coverage | P0/P1 |
| CTrain | High basic motion, fidelity conditional | Rail coverage/type in vehicle feed, actual route IDs, vertical tracks/consists, Boston playback assumptions | P0/P1 |
| Static GTFS | High generic tooling | npk7-z3bj landing page is not confirmed ZIP endpoint; calendars, shapes, agency timezone and version joins | P0/P1 |
| GTFS-RT vehicle positions | High generic adapter | Feed timestamp quality, stale behavior, service-hour coverage, size limits, terms | P0/P1 |
| Transit service alerts | City adapter required | jhgn-ynqj; schema, translations, affected routes and times; generic vehicles adapter does not parse alerts | P2 |
| Trip updates | City adapter required | gs4m-mdc2; trip IDs and schedule/version correlation; prediction must remain estimated/scheduled | P2 |
| Calgary International Airport | Configurable aircraft context | Verified runway endpoints/elevation/geoid and provider coverage/rights; altitude compression is a display choice | P0/P1 optional |
| No marine traffic | High operational configuration | Disable actual AIS adapter IDs; omitting `sea` still defaults to city bounds; remove misleading layer labels through supported text where possible | P1 |
| America/Edmonton timezone | Supported configuration | Intl/IANA support, DST boundary/time parsing validation | P1 |
| Metric units | Supported configuration | `units: metric` uses en-GB/24h defaults; owner decides Calgary date/time convention | P1 |
| Local sunrise/sunset | Supported solar calculations | Verified centre/time; model calculation, not a sensor observation | P1 |
| Winter conditions and snow | Shader support exists | ECCC observations vs Open-Meteo estimates; units/report interval/snow depth/absent fields; previews labeled simulated | P1 basic/P2 fidelity |
| Chinook characteristics | Further research/rules extension | Scientific definition, wind/temperature/pressure evidence; do not infer a Chinook from warm weather alone | P2/P3 |
| Seasonal vegetation | Generic north calendar only | Calgary-specific phenology/species and irrigation; accurate calendar needs optional engine extension | P2 |
| River levels and flow | Gauge entities feasible | WSC stations, datum, units, provisional quality, ice conditions/seasonal gaps; rendering river surfaces is separate | P0 research/P2 |
| Air quality | Sensor/events feasible | Alberta/ECCC/other authoritative station coverage, AQHI vs pollutant measurements and averaging windows | P2 |
| 311 requests | Existing event contract, city adapter | iahh-g8bj; privacy/free text, address generalization, retention and issue/report timestamps | P2 |
| Traffic incidents | Existing event contract, city adapter | 4jah-h97u; expiry, positional accuracy, severity/duplicate reports | P2 |
| Building permits | Events/building records feasible | c2es-76ed; historical vs active status, location/parcel join, no inference of completed construction | P2 |
| Development permits | Events/optional future layer conditional | 6933-unw5; permit is not proof of geometry or construction; avoid fabricating future meshes | P2/P3 |
| Property assessments | Optional records possible | 4bsw-nn7w; parcel/building IDs, valuation year, multiple units; suppress personal owner/contact details | P2 |
| Community demographics | Aggregated overlay requires design | City profiles/Statistics Canada; reference geography/year, census suppression, ecological fallacy | P2/P3 |
| Public amenities | Entities feasible | Specific authoritative datasets undiscovered; completeness, closures, names/locations | P2 |
| Schools and childcare | Entities feasible, privacy review | Specific sources/licensing unknown; facility facts only, no child-level data or sensitive activity | P2 |
| Cultural events | Scheduled events feasible | Authorized feeds/terms, venue/date/timezone/recurrence validation and cancellation | P2/P3 |
| Historical maps | Optional map-list pattern | Licensed georeferenced rasters/tile services not yet identified; control points and dates | P3 |
| Urban development history | Optional year/records layer, conditional | rkvn-tce9 historic limits are not building construction history; dates/demolitions/coverage gaps and uncertainty | P3 |

## Recommended minimum and extension boundaries

Propose a small, verified Calgary extent with terrain, river banks, roads/rail, building geometry, timezone/metric settings and a source/quality panel. Add buses/CTrain and weather only after independent source validation. Airport motion is optional pending terms and datum tests. Keep marine feeds off. Accurate official meshes may be a second geometry step if conversion cannot meet Phase 1 constraints; the owner must approve any estimated fallback and its presentation.

Place local recipes/adapters/rules under `cities/calgary/` in a later approved phase. Do not create a pack now. Keep a separate proposed engine-change ledger for transit playback/consists, seasonal calendar, history provenance/nulls and any proven elevation/river limitation. [The reuse matrix](01-UPSTREAM-ARCHITECTURE-AUDIT.md#component-reuse-matrix) records those boundaries. Custom panels or maps should not expand Phase 1 by accident.

## Open questions and approval required

Owner must choose geographic extent (downtown/city/region), acceptable estimated geometry, Phase 1 transit/weather/airport inclusion, date/time conventions and eventual visual ambitions. Technical validation must establish building/DEM datums, source licenses, CTrain coverage, river behavior and bake resource usage before those choices become implementation commitments.
