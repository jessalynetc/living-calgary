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
