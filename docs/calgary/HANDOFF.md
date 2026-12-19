# Phase 0A handoff

Read [AGENTS.md](../../AGENTS.md), [status](PROJECT-STATUS.md), [decisions](DECISIONS.md), and [integrity policy](06-DATA-INTEGRITY-POLICY.md) first. This checkpoint stops before Phase 0B approval.

## Reproduce the starting context

Repository: `jessalynetc/living-calgary`; default/base branch `main`; initial branch `work`; phase branch `discovery/phase-0a`; initial upstream/fork SHA `a0ba8ba50f7724fda38c9d2cc91703f7df4dee53`. Verify current refs and working tree before doing anything; do not reset another agent's edits. Inspect final task/PR metadata for delivery SHA rather than assuming this baseline is the phase completion SHA.

All tracked 0A changes are shared instructions and `docs/calgary/` documents/JSON. Source engine, city examples, package metadata/lockfiles, workflow and license remain unchanged. Existing node_modules and Boston tiles were supplied by the environment. Ignored dist and `data/phase0a-smoke/` were created by checks; they are not deployment or committed artifacts.

## Validation already performed

Using existing dependencies: `npm run typecheck`, `npm test`, `npm run build`; same commands with `CITY=seattle`. Boston 68 pass; Seattle 54 pass/2 skipped (no Seattle tiles). A feed-disabled Seattle server used loopback 8791, separate ignored DATA_DIR and empty TILES_DIR, and was terminated afterward. It returned HTTP 200 health with `ok:false` and zero sources, correct Seattle title, SSE snapshot; SQLite disk file creation and separate in-memory native binding succeeded. Playwright/system Chromium headless and WebGL2 context creation succeeded, not a visual scene test. [Evidence](validation-evidence.json) records what remains untested.

Do not rerun bake, install packages, poll live feeds, or enable Actions to “complete” this phase. Network CONNECT failure to Calgary is an environment restriction. Actions settings read returned GitHub HTTP 403; no approval review rejection occurred and no setting was changed.

## Recommended next scope, after owner approval

Phase 0B should identify authoritative metadata/terms and published download details for physical geometry/terrain/hydrology/limits plus GTFS, then weather/water/air quality. Fill unknowns in the documentation inventory with cited evidence, preserve validation state distinctions, identify exact gaps and prepare small bounded 0C experiments. No adapters, City Pack, full bake or large downloads. Assign Codex GIS/transit discovery and Claude environment/civic/environmental/license review on separate branches if the owner elects parallel work. Resolve shared inventory edits through one integrator.

## Delivery and recovery

[Draft PR #1](https://github.com/jessalynetc/living-calgary/pull/1) was created successfully in the Calgary fork after pushing the initial documentation commit `2b26e48a278dfe35fd92cb53bb712b334e7aa2d0`. It is open, draft and unmerged; use it for owner review. The task report and PR head show the ending SHA after this receipt update. The recovery commands below are conditional, not outstanding manual work.

Authorized delivery is commit/push this phase branch and create a **draft** PR with base `jessalynetc/living-calgary:main`. No merge. If push/PR fails, keep the local committed branch reviewable and report the exact Git/tool error, final SHA and manual action. From an authorized checkout, the equivalent steps are:

```sh
git push -u origin discovery/phase-0a
gh pr create --repo jessalynetc/living-calgary --base main --head discovery/phase-0a --draft --title "Phase 0A: repository setup and architecture discovery" --body-file /path/to/reviewed-pr-body.md
```

Use these only if task output confirms delivery is still needed; first check for an existing matching PR. The local reviewed body is prepared outside Git in `/workspace/scratch/living-calgary-phase0a-pr.md` for this task. For a new environment reconstruct it from the delivered changes/evidence. Do not open a PR against the parent repository. Do not synchronize upstream as part of delivery recovery.
