---
name: engineering-loop
description: "The DriftLock engineering loop: how one session runs scope, build, review and commit without the owner pasting messages between a builder and a reviewer, when it must stop for the owner, and when it must not. Use when a project's CLAUDE.md or AGENTS.md points to AGENTIC_ENGINEERING_LOOP, when setting up the .agents/ handoff in a repository, or when running that loop and deciding whether one of its steps must stop for the owner."
---

# Engineering loop

The full rulebook is `AGENTIC_ENGINEERING_LOOP.md` in this skill's folder. It is the one
canonical copy. It is the execution layer for `/driftlock:operating-framework`: same rules, run
in one session.

## Order of authority

The project's own `CLAUDE.md`, `AGENTS.md` and dated owner decisions win wherever they are more
specific or newer. This rulebook grants no authority by itself: a production, deployment,
destructive or irreversible step still needs what the project requires for it.

## Where to look

| You need | Section |
|---|---|
| The bottleneck this removes | 1 |
| The owner's locked decisions | 2 |
| Which tool stands in for which role | 3 |
| The `.agents/` request and response files | 3b |
| How autonomy is earned against a counted baseline | 4 |
| When the loop always stops for the owner | 5 |
| When it must not stop | 5b |
| Rollout order | 6 |
| What must be in place first | 7 |
| What does not change | 8 |

## Setting up the `.agents/` folder

Starter copies of the handoff files are in `spine/` next to this page: `ask_codex.py`,
`CODEX_BRIEF.md`, `REQUEST_TEMPLATE.md` and a README with the set-up steps. Copy them into a
repository only when the owner asks for the reviewer handoff there. `ask_codex.py` needs the Codex
CLI installed and signed in; it runs the reviewer read-only and never overwrites a saved answer.

## Words

The rulebook names no particular project. It speaks of a builder and a reviewer, and of sandbox
and production-posture projects; its opening note defines those words. Its `[[links]]` name the
other two rulebooks, which are `/driftlock:operating-framework` and `/driftlock:reviewer-brief`.
