# Living Calgary shared project instructions

This is the canonical repository instruction file for Codex Cloud, Claude Code Cloud, and other coding agents. Read it before work. Repository instructions are distinct from personal account settings.

## Start every task

1. Read [project context](docs/calgary/00-PROJECT-CONTEXT.md), [status](docs/calgary/PROJECT-STATUS.md), [decisions](docs/calgary/DECISIONS.md), [handoff](docs/calgary/HANDOFF.md), and [data integrity policy](docs/calgary/06-DATA-INTEGRITY-POLICY.md).
2. Confirm the remote is `jessalynetc/living-calgary`, record the active branch, starting commit, and working tree status. Review open issues and relevant previous decisions. Record access failures rather than assuming there are no issues.
3. Work on a task branch. Concurrent agents use separate branches and separate worktrees or cloud checkouts. Agree on file ownership and handoff; never switch a shared checkout's branch underneath another agent or overwrite its uncommitted changes.
4. Confirm the approved phase and acceptance criteria. Proposals in the roadmap are not authorization to implement them.

## Current gate

Phase 0A is setup, analysis, and documentation only. Stop for Jessalyn Li's approval before Phase 0B. No Calgary City Pack, adapters, engine edits, dependency installation, package/lockfile changes, GIS downloads, tile generation, workflow changes, deployment, or service provisioning is authorized by Phase 0A.

## Architecture and safety

- Preserve the MIT license, original credits, attribution, Boston, and Seattle. Keep Calgary configuration, adapters, bake recipes, rules, and fixtures under `cities/calgary/` when the engine supports it; do not create that pack during Phase 0A.
- Read [upstream architecture](ARCHITECTURE.md), [new city guide](docs/NEW_CITY.md), and [adapter contract](docs/ADAPTERS.md). Record unavoidable engine changes separately in the Calgary decisions log, with evidence, alternatives, and effects on reference cities. Obtain scope approval before implementing them.
- Do not commit directly to `main`, force-push, rewrite history, automatically synchronize upstream, or merge into `main` without owner approval. Pull requests target `jessalynetc/living-calgary:main`, never the original Living Boston repository unless separately authorized.
- Do not change repository visibility, security settings, permissions, or enable/modify inherited Actions without owner approval.
- GitHub is the source of truth. Keep reproducible commands, manifests, checksums, and small licensed fixtures in Git. Keep credentials, raw large GIS data, generated tiles, runtime databases, dependencies, builds, and scratch files out of Git. Follow the existing `.gitignore` and inspect the actual staged diff.
- Never fabricate source details, coordinates, dimensions, observations, licenses, or validation/test results. Preserve unknowns and distinguish observed, estimated, scheduled, historical, simulated, and unverified. Never label stale data live. Minimize personal information.

## Finish and hand off

Record completed work, exact validation commands and results, failures/skips, limitations, and decisions. Update Calgary status, handoff, changelog, and usage evidence as appropriate. Review the full diff and secrets before committing. Report branch, starting/ending SHA, delivery status, and approval gates. Keep documentation in English. Do not claim an integration works from documentation or unit tests alone; live-source and GIS validation are separate gates.
