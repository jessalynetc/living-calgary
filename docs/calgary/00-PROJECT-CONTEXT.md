# Living Calgary — Phase 0A

Product owner and designer: Jessalyn Li. Living Calgary is an independent, interactive, data-driven 3D portrait of Calgary, Alberta, Canada, built on Philip Anderson and the Living Boston contributors' MIT-licensed multi-city engine. It is not an official municipal service. Code licensing does not grant data rights.

## Confirmed repository facts

Observed on 2026-12-19 in Codex Cloud:

| Item | Evidence/result |
|---|---|
| Repository | `https://github.com/jessalynetc/living-calgary` |
| Owner / visibility | `jessalynetc` / public; GitHub repository metadata |
| Fork | GitHub REST reports `fork: true`; parent and source are `RealMithrandir/living-boston` |
| Default branch | `main`, confirmed by repository metadata and `git ls-remote --symref origin HEAD` |
| Initial branch | `work`, clean working tree; no evidence it was a mandatory platform-managed branch |
| Phase branch | `discovery/phase-0a`, created from the initial checkout |
| Starting SHA | `a0ba8ba50f7724fda38c9d2cc91703f7df4dee53` |
| Upstream baseline | Same SHA, confirmed by read-only `git ls-remote https://github.com/RealMithrandir/living-boston.git HEAD` |
| Local remote | Only `origin`, targeting the Calgary fork; no upstream synchronization performed |
| Existing instructions | No tracked `AGENTS.md` or `CLAUDE.md` found; inherited `CONTRIBUTING.md` preserved |
| Open issues | Connected GitHub issue search `repo:jessalynetc/living-calgary is:open` returned an empty list at inspection |
| Workflows | One workflow, `.github/workflows/check.yml`; reviewed, unchanged |

The baseline commit is an upstream merge titled “Say ‘Part of Living World’ under every city's title.” Repository identity remains Living Boston in inherited package metadata and README; that is preserved during this checkpoint. No claim is made about later upstream changes.

## Authorized scope and ownership

GitHub is the single source of truth; the owner needs no local checkout. All setup, tests, and documentation were performed in a cloud checkout. Codex Cloud and Claude Code Cloud should use independent branches and exchange committed evidence and handoffs. This task used one Codex agent; multi-agent collaboration instructions have been prepared for subsequent work.

Phase 0A authorizes repository inspection, a task branch, architecture/data/environment research, shared instructions, documentation, verification, commit, push, and a draft PR to this fork's `main`. It does not approve any proposed feature, provider, cloud purchase, deployment, workflow change, or engine modification. Preserve Boston/Seattle and all upstream attribution.

## Reading order and evidence labels

Read [status](PROJECT-STATUS.md), [audit](01-UPSTREAM-ARCHITECTURE-AUDIT.md), [readiness](02-CLOUD-ENVIRONMENT-READINESS.md), [compatibility](03-CALGARY-COMPATIBILITY.md), [inventory](04-PRELIMINARY-DATA-INVENTORY.md), [storage](05-CLOUD-STORAGE-AND-DEPLOYMENT.md), [integrity policy](06-DATA-INTEGRITY-POLICY.md), and [roadmap](07-DEVELOPMENT-ROADMAP.md). [Decisions](DECISIONS.md), [handoff](HANDOFF.md), [changelog](CHANGELOG.md), and [usage](VIBE-CODING-USAGE.md) complete the checkpoint.

- **Confirmed fact:** repository metadata or user-provided context, attributed as such.
- **Verified finding:** direct code inspection or a recorded test; its limits must accompany it.
- **Proposed decision:** recommendation awaiting owner approval.
- **Assumption:** explicit working premise, not verified data.
- **Technical risk / open question:** unresolved behavior or dependency.
- **Owner approval required:** a future scope, policy, budget, or release gate.

Phase 0A's content is ready for owner review, not owner-approved. The final delivery SHA and PR are reported by the task and GitHub PR metadata; a commit cannot contain its own final SHA without changing it.
