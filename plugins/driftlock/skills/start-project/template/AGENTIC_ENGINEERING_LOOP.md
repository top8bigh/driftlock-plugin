# Agentic Engineering Loop

Use this when the project has a code repo and AI agents are helping build or review it.

## The Basic Model

- Claude or another builder agent builds.
- Codex or another reviewer agent reviews read-only.
- The owner decides direction, risk acceptance, deploys, and live-smoke results.

The goal is not to add ceremony. The goal is to prevent "looks done" from replacing proof.

## Two Gates

### 1. Scope Gate

Before code changes, the builder writes the intended slice and any technical questions.

The reviewer checks:
- Is the scope clear and small enough?
- Are technical decisions answerable now?
- Are risky surfaces identified?
- Are tests or manual checks planned where needed?
- Is any owner decision required before proceeding?

Output: GREENLIGHT or HOLD.

### 2. Diff Gate

Before commit, release, or handoff, the reviewer inspects the actual changed files.

The reviewer checks:
- Bugs or behavior regressions.
- Missing tests.
- Security or privacy gaps.
- Overbroad refactors.
- Stale docs.
- False or overconfident user-facing claims.

Output: GREENLIGHT or HOLD.

## Repo Spine

For coding projects, add these files to the code repo:

- `AGENTS.md`
- `COMMANDS.md`
- `ACTIVE_WORKFLOW.md`
- `BACKLOG.md`
- `.agents/` reviewer handoff files
- `.claude/commands/` slash command prompts

Use `REPO_SPINE_STARTER.md` for the detailed starter checklist.

## Verification

Every repo should have one offline gate command that proves the important local checks pass.

Examples:
- `python tests/run_all.py`
- `npm test`
- `pytest`
- `cargo test`

The exact command is less important than making it real, repeatable, and documented in `CLAUDE.md`
and the repo spine.

## Manual Smoke Tests

Use manual smoke tests only for surfaces that automation cannot fully prove, such as visual output,
external providers, production settings, and owner taste calls.

Manual smoke tests must include exact steps and expected results. Do not write vague requests like
"please verify."

## Closeout

When a slice is done:

- Update `BATCH_LOG.md` with what changed and how it was verified.
- Update `DECISIONS.md` if a decision was locked.
- Update `OPEN_QUESTIONS.md` if a new owner call appeared.
- Update `REVIEW_NOTES.md` if a recurring risk surfaced.
- Keep the roadmap current.
