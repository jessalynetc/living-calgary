# Cloud environment readiness

Observed in this task's Codex Cloud environment on 2026-12-19. These are observations, not guarantees for future instances or Claude Code Cloud.

| Capability | Observed result | Consequence |
|---|---|---|
| OS / architecture | Debian GNU/Linux 13.7 (trixie), Linux 6.18.64, x86_64 | Linux scripts can run |
| Git | 2.56.1 | Branches/local commits and HTTPS remote reads available |
| Node / npm | v24.22.3 / 11.19.1 | Meets `package.json` engine range; does not replace CI's Node 20/22 checks |
| Python / uv | Python 3.12.14 / uv 0.13.9 | Matches bake's Python target |
| Native build tools | gcc, g++, make present; cmake not found by command lookup | Native toolchain existence checked, compilation not tested |
| GIS CLI | GDAL 3.10.3, `gdalinfo`, `ogr2ogr`, `ogrinfo`; OpenFileGDB read/write driver listed | Driver presence does not prove Multipatch triangulation, textures or Z preservation |
| Other GIS tools | `pdal`, `proj`, sqlite3 CLI not found by lookup | Separate Python/CLI readiness needed for LiDAR/CRS workflows |
| Python modules | numpy/scipy found; shapely, rasterio, pyproj, laspy, osgeo not import-discoverable in current Python | Bake cannot run as-is without a prepared environment; no installation performed |
| Dependencies | `node_modules` already present, 209 MB reported | Reused; no `npm install`, `npm ci`, uv install, or browser download ran |
| SQLite | better-sqlite3 opens in memory, SQLite 3.53.2; server created disk database | Native binding works in this instance; durability across recreation untested |
| Disk | `df -h /workspace`: 7.9G size, 7.5G available at inspection | Shared writable overlay quota, not a durable artifact store; checkout `du` was 629M |
| Memory / CPU | Host report 9.7 GiB; cgroup `memory.max=8589934592` (8 GiB), `cpu.max=200000 100000` (2 CPU quota); no swap | Use container limits, not host memory, for bake planning |
| Network | Environment reports enforced restricted allowlist; GitHub HTTPS remote reads succeeded | No general provider access |
| Calgary portal | Header-only request failed at proxy CONNECT with HTTP 403; no provider HTTP response | Local restriction, not evidence the portal/source is unavailable |
| Browser | Chromium 156.0.8078.79; Playwright launched system Chromium headless; WebGL2 context returned true | Repeatable browser checks possible; no actual scene/visual quality test performed |
| GPU | `/dev/dri` absent | Do not infer hardware acceleration or use this run as a GPU benchmark |
| Container tooling | Docker command present | Daemon, image build and Compose execution not tested |
| Ports | Platform status exposes SSH 22 only | No hosted web preview configured; local HTTP smoke used loopback 8791 and was stopped |
| Time limit | Not exposed | Do not assume unlimited bake duration |
| Temporary storage | Writable workspace scratch and `/tmp` supported | Scratch/intermediates should remain outside tracked files |
| Persistence | Files/database survived short-lived process use; no restart/recreation test or durable disk contract | GitHub is durable source; cloud working files are not an approved persistent datastore |

The platform source and latest published environment config version matched at inspection. No environment settings, network rules, services, secrets, permissions or portals were changed. A browser desktop is advertised, but only scripted Chromium launch/context creation was tested.

## Pipeline feasibility and missing prerequisites

| Work | Assessment | Required Phase 0C evidence |
|---|---|---|
| Generic worldwide bake | Conditionally feasible on cloud compute, not ready here | Approved provider network access; prepared/pinned requirements and DuckDB extensions; small clipped area, disk/RSS/time measurement |
| Large dataset download | 7.5G free may be insufficient for raw + extracted + intermediate + output copies | Content lengths, range/resume support, checksums, terms, disk budget, external staging and restart plan |
| Official 3D Multipatch/FileGDB conversion | Unknown; GDAL driver is only a prerequisite | Small licensed sample, actual geometry type/CRS/Z/textures, triangulation and normals, model counts and overlap/deduplication tests |
| LiDAR terrain | Not ready in current Python environment | Confirm DEM vs point cloud availability, nodata/resolution, DTM vs DSM, LAZ tooling if needed, chunked mosaics and memory budget |
| CRS transformation | Command driver available, transforms untested | Source WKT/EPSG and axis/unit checks, horizontal control points, vertical datum/geoid/grid availability and reproducible transform chain |
| Tile generation/compression | Codec and consumer tested on existing Boston tiles, no Calgary bake | Elevation range, quantization, river/bridge alignment, worker memory, output size and decoded geometry acceptance |
| Persistent Node server | Local startup/page/SSE snapshot passed with feeds disabled | Production host with long-lived process, durable writable volume, restart and resource policy |
| SSE | Initial uncompressed event passed locally | Compressed stream, heartbeat/reconnect, stale/disconnected UI, proxy buffering/timeouts and slow clients |
| SQLite | In-memory binding and disk file creation passed | WAL-safe backup/restore, crash/restart recovery, retention/disk growth and city isolation with durable volume |
| Browser visual testing | Tooling launches and WebGL2 creates a context | Licensed tiles/fixtures, scene smoke and screenshots, phone/integrated GPU/Safari/Firefox/real-device checks |

Upstream documents estimate 4 GB RAM and 1–2 GB disk for the worldwide bake, versus roughly 10 GB RAM and 3 GB inputs for Boston. Those estimates are not measured here and do not include every storage copy. Boston's documented RAM exceeds this 8 GiB limit. The generic bake's minimum four workers may amplify memory on the two-CPU quota. Official Calgary processing must be sized after small samples; changing a worker control would require separately approved code scope.

No dependency installation, large download, GIS bake, tile generation, deployment or live adapter probe occurred. The pre-existing Boston tiles and node_modules came with the environment. Test/build outputs and smoke databases remain ignored local artifacts.

## Claude Code Cloud checklist

Before assigning implementation to Claude: independently record OS/architecture, Git/Node/npm/Python/uv versions, compiler and native SQLite ABI; inspect cgroup limits/free disk and runtime timeout; test approved network hosts/range requests; inspect OpenFileGDB/Multipatch, raster/LAZ/CRS drivers and transformation grids; confirm browser/WebGL and display availability; verify secret handling, separate checkout/branch, GitHub write access, storage persistence and artifact export. Re-run small fixtures before any full bake. No claim about Claude's current environment is available from this task.
