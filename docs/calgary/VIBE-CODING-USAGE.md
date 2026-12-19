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
