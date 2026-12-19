# Cloud storage and deployment strategy

**Proposed architecture, not approved or provisioned.** A fully cloud-based workflow is feasible in principle: GitHub for source/decisions, separate compute for GIS, licensed raw/intermediate artifacts in object storage, immutable tile distribution, and a persistent Node process with SQLite on a durable volume. This task's 8 GiB/7.5G-free workspace and restricted network do not establish full production bake readiness.

## Artifact boundaries

| GitHub source repository | External/ignored artifacts |
|---|---|
| Source, city configuration, instructions, English documentation, reviewed registries | API keys and credentials: secret store/environment only |
| Transformation scripts, manifests, input/version references and checksums | Raw large GIS, expanded Geodatabases/point clouds, intermediate rasters |
| Small explicitly licensed/sanitized fixtures and expected metadata | Large city tile packages, runtime SQLite/WAL, node_modules, builds and temporary files |
| Decision/test/handoff records without private data | Restricted third-party data: do not redistribute without permission |

Existing `.gitignore` covers `.geo/`, `web/public/`, `release/`, `data/`, databases, env files, node_modules and dist. It is not a license or secret scanner. Check every staged file. Do not add raw datasets through Git LFS as a workaround for inappropriate repository storage.

## Candidate services and tradeoffs

| Need | Low-cost candidates | Fit, limits and checks before selection |
|---|---|---|
| GIS processing | Prepared cloud development environment for samples; GitHub Actions for bounded jobs; on-demand cloud VM/batch for full bake | Free runner quotas/resource/time ceilings vary. Full official-model/LiDAR bakes may require more RAM/disk than this instance. Check current limits, provision only after approval; preemptible compute needs checkpoints |
| Raw/intermediate GIS | S3-compatible object storage, e.g. Cloudflare R2 or Amazon S3; temporary compute disk for scratch | Confirm source redistribution/retention rights, object/egress/API fees, region, access control and resumable transfer; do not make all inputs public by default |
| Generated tiles | GitHub Releases for occasional licensed versioned archives; object storage/CDN for per-tile serving | Release assets have file-size/platform limits; verify current limits against measured archive. Version/hash URLs, correct Content-Encoding and caching/CORS are required. Many tiny tiles can increase request costs |
| Static web bundle | Same Node host initially; static CDN/Pages later if routing permits | GitHub Pages alone cannot run Node, feed polling, SSE or SQLite. Split frontend/backend requires deliberate origin/API/CSP routing review |
| Persistent application | Small Linux VM/VPS with Docker and Caddy/Cloudflare as upstream describes; managed container host with persistent disk as alternative | Must support long-running HTTP, source polling, streaming and native modules. Free plans may sleep, kill streams or have ephemeral filesystems. No always-free guarantee |
| Historical observations | SQLite on single writable durable local volume plus private backup | Appropriate initial single writer; object storage is not a live SQLite filesystem. Multiple replicas need a separate persistence design; managed DB is an engine change |
| Automated tests | Existing GitHub Actions matrix plus bounded mock/fixture tests | Keep offline checks distinct from permitted integration probes; protect secrets, do not enable/change workflows during 0A |

No current vendor price, quota, region policy or availability was verified. Upstream deployment cost/performance tables are attributed historical claims, not quotes or Calgary capacity measurements. Prefer free tiers for small tests and a predictable low-cost always-on host only if approved. Potential cost drivers include outbound tile bytes, request counts, retained raw data and persistent disk/backups.

## Reproducible cloud GIS plan (future)

1. Confirm licenses and obtain metadata/size before download. Select minimal spatial samples first.
2. Record source URL/query, dataset version/date, CRS WKT, vertical reference, checksum, acquisition time and terms evidence in a manifest. Pin Python/native dependencies and transformation versions; current upstream bake finds latest Overture dynamically.
3. Stage raw inputs outside Git; verify checksum and resume downloads safely. Keep original and normalized outputs distinct. Budget raw + decompressed + intermediate + output + temporary copies.
4. Run city-local transforms in bounded chunks; log RSS/time/disk and validation failures. Avoid relying on session persistence or full machine CPU count.
5. Generate immutable versioned tile packages with source attribution and a manifest. `tools/pack-city.sh` already supports reproducible tar metadata and a SHA256 in city `tiles.env`; only run in a later phase and replace release address intentionally.
6. Validate decoded geometry, source identity, data provenance and browser performance before distribution. Preserve raw/derived license distinctions and explicitly label estimates/simulations.

## Hosting and recovery requirements

Build with `CITY=calgary` and run with the same city when a pack exists. Use separate `DATA_DIR` and tiles path per city. Keep Node native bindings compatible with the deployment image. Verify `/api/health` semantics (with zero feeds our smoke returned HTTP 200 and `ok:false`), SSE compression/heartbeat/reconnect across the real proxy, disk retention, city mismatch refusal, restart policy and resource limits. Back up SQLite using a WAL-safe method and prove restore before public reliance. Keep source keys server-side. Confirm data region and retention/privacy choices with the owner.

Direct object-store tile hosting may need code or routing changes: the current client uses same-origin `/city/` and the server supplies gzip headers. A reverse proxy can preserve that interface; do not assume replacing a base URL is already supported.

## Feasibility decision

No known requirement forces local owner hardware. The current task environment cannot yet support the entire official-data bake: provider network access is blocked, required Python modules are absent, persistence/time limits are unverified, and Boston's documented 10 GB RAM exceeds the 8 GiB quota. Small validation plus appropriately sized cloud batch compute is the proposed path. Source sizes and any service account quotas could change that conclusion; measure them in 0C before approving a budget. No service was purchased, configured or deployed.
