# Project Operating Framework

This is the working model for running serious AI-assisted projects without losing context, quality,
or accountability.

## Roles

### Owner

The owner decides direction, taste, risk acceptance, launch timing, and any external or irreversible
action.

Owner decisions include:
- Product direction.
- Legal or pricing calls.
- Production deploy clearance.
- Public launch choices.
- Manual live-smoke pass/fail when the system cannot self-verify.

### Builder Agent

The builder agent scopes, edits, tests, and updates durable project memory when material facts
change.

The builder should:
- Read before acting.
- Work in small reviewable slices.
- Prefer existing project patterns.
- Keep claims true.
- Update roadmap, decisions, review notes, and batch log when reality changes.

### Reviewer Agent

The reviewer agent inspects plans or diffs read-only. It looks for bugs, missing tests, risky claims,
security gaps, stale docs, and unclear owner gates.

The reviewer should return a clear GREENLIGHT or HOLD with reasons.

## The Operating Loop

1. Ground in project memory and code reality.
2. Reconcile drift between notes and the real state.
3. Brief the owner before work when starting a session.
4. Scope the next slice.
5. Build the smallest useful change.
6. Verify with the project gate and focused checks.
7. Review risky changes.
8. Update durable docs when material facts change.
9. Close the loop with a factual batch log entry.

## Durable Memory Rules

- Keep memory short and current.
- Record decisions, shipped work, risks, and open questions.
- Do not paste full transcripts.
- Do not store secrets, private user content, customer data, or PII.
- If the code and notes disagree, trust the code and fix the notes.

## Owner Interruption Rule

Only stop the owner for a manual check when it blocks now and cannot be self-verified.

When a manual check is needed, write it like QA:
- Exact URL, file, setting, or action.
- Expected result for each step.
- One PASS line.
- Failure decoding.
- Stop conditions.

## Product Readiness Rule

Local success is not the same as real-user readiness. Before widening a project to external users,
check abuse resistance, data handling, supportability, monitoring, lifecycle, legal/trust surfaces,
and rollback paths.
