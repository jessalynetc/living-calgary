# Living Calgary data integrity policy

This policy governs project research and future integrations. Phase 0A establishes the safeguards; publication and provider choices still require the relevant owner gates. Apply it alongside [upstream adapter rules](../ADAPTERS.md) and preserve upstream licensing/credits.

## Truth and uncertainty

Never fabricate dataset names, API endpoints, geographic coordinates, building heights/dimensions, transit positions, weather observations, historical records, license terms, validation results or test outcomes. Candidate labels from research must be labeled unverified. Unknown is null/absent with an explanation, never a plausible-looking value. Missing data does not mean zero. A failed local network request does not prove a provider is down.

| State | Meaning and required presentation |
|---|---|
| Observed | Reported measurement/authority observation with provider timestamp, method and provenance; not a claim of perfect accuracy |
| Estimated | Computed/modelled/interpolated value with method, input age and limitations; includes forecast model output |
| Scheduled | Published plan, not confirmation it occurred; include timezone and validity interval |
| Historical | Past record with event/reference date, version and gaps; not live |
| Simulated | Representative/creative content with no claimed individual counterpart; label in UI/legend and documentation |
| Unverified | Discovery/research claim without sufficient validation; exclude from integrated runtime data |

The engine's `Basis` union contains the first five states, not unverified. Keep unverified leads in documentation; do not silently map them to observed. Intelligence certainty (observed/correlation/inferred) is a separate concept and must not turn correlation into causation.

## Source lifecycle and acceptance

Discovery → metadata/legal review → bounded technical validation → integration review → monitored runtime. Preserve negative outcomes and restrictions. A discovered source is not validated; a validated endpoint is not automatically integrated. Every integrated/baked source must have:

- Authoritative identity, documentation and exact endpoint/query/download version, provider and coverage.
- Reviewed license/terms URL and retrieval date, required attribution, allowed uses/redistribution, restrictions and privacy assessment. Unclear rights block publication until resolved; MIT code does not license source data.
- Auth/rate limits, expected cadence, units/schema/CRS and vertical datum where relevant.
- Dated reproducible validation evidence, test method, results, sample/checksum or permitted fixture, known limitations and owner of follow-up.
- Provider observation/reference timestamps, acquisition time and processing time kept distinct, plus expiry/staleness rules and validation history.

Promote to upstream `SourceRecord` statuses only when their meaning is met. Never call a source integrated because a record or placeholder adapter exists.

## Freshness and geospatial quality

Display source age, basis and health where data is used. Do not use fetch time to disguise an unknown provider time. If provider time is unavailable, explicitly state it and use an approved fallback/freshness limit. Retain last-good data only with stale status; expire where appropriate. Do not substitute zeros or fake moving entities during outages.

Record CRS/axis order/horizontal units, vertical datum/geoid, measurement method/resolution and observation date. Test control points and bounds after transforms. Validate mesh topology, heights, counts, duplicates, terrain/building/river/bridge alignment and quantization limits. Never present inferred footprints/extrusions/tree locations/procedural façades or synthetic road traffic as measured official geometry. Distinguish public permit approval from completed buildings. A historic city-limit polygon is not proof of building age.

For transit, test agency/static-feed version, route/trip/vehicle identities, service hours, timestamp age and rail/bus coverage. Scheduling and predicted arrivals are not actual vehicle positions. For weather/rivers, distinguish observations from models, stage from discharge, provisional from quality-controlled measurements, and ice/missing values from zero flow. River gauges must not be wired to a sea-level/tide plane without a validated physical mapping.

## Privacy and public repository handling

Publish the minimum necessary information. Remove personal names, contact details, owner/mailing addresses, identifiers and public free text where they are unnecessary. Aggregate/generalize sensitive locations and use delayed data where relevant. Do not expose child-level, health, emergency-response or resident activity data. Public availability is not sufficient justification for republishing personal information. Redaction helpers are only a starting point, not proof of anonymization.

Keep API keys, credentials, private environment details and restricted data out of source, logs, examples, fixtures and screenshots. Use server-side declared secrets; sanitized licensed fixtures only. Review staged diffs and outputs for accidental exposure. If an exposure is discovered, stop publication, inform the owner, revoke/rotate credentials through authorized channels and record remediation without repeating the secret. History rewriting requires separate owner authorization.

## Verification and accountability

Record actual commands, dates, versions, environment, tested commit, expected/actual results, failures and skipped tests. Separate unit/fixture tests, endpoint checks, GIS correctness, visual checks and load tests. Never inherit upstream success claims as locally measured results. Record changes in status/handoff/changelog and keep unresolved questions visible. Any exception or change to these standards requires an explicit decision and owner approval; no silent fallback may contradict them.
