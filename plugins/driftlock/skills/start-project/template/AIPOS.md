# AI Project Operating System (AIPOS)

This folder carries the portable DriftLock operating layer: durable project memory, consistent
agent inheritance, scoped execution, verification, review, and factual closeout. It does not require
a particular AI vendor or any other software.

First-run initialization is defined by [START_WITH_AI.md](START_WITH_AI.md). The starter files stay
a clean master; the initialized project folder (or a returned project ZIP) is the project workspace.

## Project memory

- `AGENTS.md` - tool-neutral entrypoint; routes every assistant into the same contract.
- `CLAUDE.md` - canonical project context, operating rules, scope, and verification posture.
- `SOUL.md` - values and tie-breakers when a rule is silent.
- `ROADMAP.md` - current direction, shipped outcomes, next slices, and proven blockers.
- `DECISIONS.md` - append-only owner and reviewed decisions.
- `OPEN_QUESTIONS.md` - unresolved owner calls with options and a recommendation.
- `BATCH_LOG.md` - completed slices and the evidence that they work.
- `REVIEW_NOTES.md` - recurring risks and reviewer findings worth checking again.

## Operating loop

1. Ground in `AGENTS.md`, `CLAUDE.md`, `SOUL.md`, `ROADMAP.md`, `DECISIONS.md`, and
   `OPEN_QUESTIONS.md`.
2. Inspect the real project before making factual claims.
3. Brief the owner on current direction, settled decisions, open calls, and one best next step.
4. Work in the smallest useful, reviewable slice the owner approves.
5. Verify risky work with a focused, repeatable check.
6. Use an independent reviewer for consequential or technically risky work.
7. Update durable files when material reality changes; never rely on chat history as project memory.
8. Close with a short `BATCH_LOG.md` entry that names the outcome and evidence.

## File-update contract

Agents must keep the files synchronized with reality:

- A locked choice changes `DECISIONS.md` and is removed from `OPEN_QUESTIONS.md`.
- A new unresolved owner call changes `OPEN_QUESTIONS.md`.
- A completed slice changes `BATCH_LOG.md` and `ROADMAP.md`.
- A recurring risk or review pattern changes `REVIEW_NOTES.md`.
- A changed goal, project boundary, verification method, or owner preference changes `CLAUDE.md`.
- A changed value or non-negotiable changes `SOUL.md` only when the owner actually changes it.
- `AGENTS.md` remains a short router to the canonical contract and should not become a second memory
  store.

Record outcomes and evidence, not transcripts. Never store secrets, private user content, customer
data, or PII in durable project memory.

## Optional engineering layer

For a code repository, also use [AGENTIC_ENGINEERING_LOOP.md](AGENTIC_ENGINEERING_LOOP.md),
[CODEX_REVIEWER_BRIEF.md](CODEX_REVIEWER_BRIEF.md), and
[REPO_SPINE_STARTER.md](REPO_SPINE_STARTER.md). For non-coding work, the eight project-memory files
and this operating loop are sufficient.
