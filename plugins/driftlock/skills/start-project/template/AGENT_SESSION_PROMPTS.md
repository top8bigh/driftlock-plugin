# {{PROJECT_NAME}} Session Prompts

Copy/paste these into your AI assistant.

- Prompt 0 is the tool-neutral first-project bootstrap. Run it once.
- Prompt 1 is the session-startup prompt for every later session. The intended ongoing route is a
  file-aware assistant opened on your working folder; the browser route stays supported as the
  fallback. This is the general session-start route.
- Prompts 2-5 are ADVANCED file-aware coding prompts. They assume a code repository, local file
  access, git, and in some cases a separate builder agent and reviewer agent. Use them only when that
  workflow fits your project. They are NOT the general session-start route.

## 0. Start from a plain-language idea (run once)

In Claude Code with the DriftLock plugin, type `/driftlock:start-project` and your idea instead.
With any other assistant, give it the 15 starter files and send:
```text
Follow START_WITH_AI.md in the DriftLock starter files I gave you. Create the initialized project
folder or downloadable project ZIP it specifies. Here is my project:

{{DESCRIBE THE PROJECT IN YOUR OWN WORDS}}
```

## 1. Session startup - any assistant, either route (the general later-session prompt)

Choose your route first:

- **File-aware AI (intended ongoing route):** open your project folder with the assistant.
- **Browser / chat-only AI (fallback):** start a new chat and attach your eight project files -
  AGENTS.md, CLAUDE.md, SOUL.md, ROADMAP.md, DECISIONS.md, OPEN_QUESTIONS.md, BATCH_LOG.md, and
  REVIEW_NOTES.md. Do not rely on a new chat retaining prior attachments or complete context.

Then send:
```text
Ground yourself in this project from AGENTS.md, CLAUDE.md, SOUL.md, ROADMAP.md, DECISIONS.md, and
OPEN_QUESTIONS.md. Read BATCH_LOG.md and REVIEW_NOTES.md as additional history and risk context
when they contain project-specific entries. Treat "None yet", "Not decided", and
"Not dated" as unknown, not as proof of absence. Do not infer the absence of a repository, project
location, code, budget, deadline, shipped work, or an unseen file from those markers or unavailable
information; report absence only when supplied project evidence explicitly establishes it, and do
not characterize the contents or state of a file you cannot inspect. Then brief me on the current
direction, what is decided, what is still open, and one best next step. Present that next step
under the exact heading "AI recommendation - proposed, not approved" - copy that heading exactly,
on its own line - then give exactly one actionable next step beneath it, and add no other action,
recommendation, suggestion, or parallel-track item anywhere in your response. Do not edit files,
generate replacement file contents, or begin the work until I choose a task.
```

## Advanced coding workflow (optional)

Everything below this heading assumes a code repository, local file access, and git. It is optional.
It does not apply to non-coding projects, and it is not the general session-start route - prompt 1 is.

Optional advanced coding-workflow rule:
```text
Claude builds. Codex reviews. The owner decides direction. Durable docs are surgical but not stale:
update them when material facts change (shipped slice, locked decision, live-smoke result, owner
directive, opened/closed question). Commit/push is autonomous on a clean review GREENLIGHT (per the
repo's posture); production deploys + live-smoke stay owner-cleared. Ground and reconcile before acting;
brief, then wait.
```

### Standing parameters for the advanced coding workflow (follow unless this project's notes or repo override them)
- Read first, act second. Brief before any change; never start work unprompted.
- Source of truth: project notes = intent & decisions; git/code = state. On conflict, trust state and flag it.
- Durable-doc edits are SURGICAL + CANONICAL: assume multi-session; append/patch (don't rewrite); one
  fact in one place; keep the state/roadmap doc current as material facts change.
- Technical decisions with a verifiable right answer route to Codex/review. Owner decisions are
  direction, product/taste, legal/risk acceptance, live-smoke pass, and deploy clearance.
- Nothing external or irreversible without owner clearance: no deploys, publishes, force-pushes, or
  data deletion. (Autonomous commit/push only if the repo's posture grants it.)
- Surface a manual check ONLY when it blocks NOW and you can't self-verify; otherwise proceed and
  report. No premature/conditional checklists. When a manual check is needed, write it like a QA
  test suite: exact URL/action/setting, expected result per step, one PASS line, failure decoding,
  and stop conditions.
- Every user-facing claim (output confidence, trust/legal copy, docs) must be TRUE of the deployed
  system. No secrets/PII in tracked files. Match existing style + encoding.

## 2. ADVANCED (file-aware coding projects with a code repository): session startup / catch-up (ground -> reconcile -> brief -> wait)
```text
Start a {{PROJECT_NAME}} session. Before ANY work - no scoping, code, or edits - GROUND yourself,
RECONCILE against reality, then STOP and brief me. Follow the Standing parameters above.

GROUND (read what exists; state/roadmap first, then the rest):
  this project folder: AGENTS.md, CLAUDE.md, SOUL.md, ROADMAP.md, DECISIONS.md, OPEN_QUESTIONS.md,
    BATCH_LOG.md, REVIEW_NOTES.md, plus any project-specific audit notes
  the code repository named in CLAUDE.md, if any: AGENTS.md + any .agents/ handoff convention (these override generic behavior)
  your auto-memory for this project
  git: branch, HEAD vs origin, clean/dirty tree, recent commits

RECONCILE: the project notes state INTENT; git + code state REALITY. Where they disagree, trust the code/git
and FLAG the drift (the repo may be multi-session). Follow PROJECT_OPERATING_FRAMEWORK.md.

BRIEF me, then wait: WHERE (branch / tip / clean-or-dirty), DONE (last 1-3 slices), IN FLIGHT,
NEXT (each tagged AFK/loop-runnable vs HUMAN/needs-my-call, with blockers), OPEN DECISIONS,
DRIFT/RISKS. Do not begin or /scope anything until I tell you which item to work on.
```

## 3. ADVANCED (file-aware coding projects): reviewer review handoff
```text
Review {{PROJECT_NAME}} work read-only per CODEX_REVIEWER_BRIEF.md. I will give you: approved scope,
files changed, module boundary, verification results, a do-not-commit list, a live-smoke plan if
runtime behavior changed, and the diff. Return a structured GREENLIGHT or HOLD with reasons.
```

## 4. ADVANCED (file-aware coding projects): close-session reconciliation
```text
Code work is done for now. Reconcile the project notes against reality: BATCH_LOG.md, ROADMAP.md,
DECISIONS.md, OPEN_QUESTIONS.md, REVIEW_NOTES.md, and any project-specific docs should already have
been updated when material facts changed. Patch any drift now, keep it short and factual, and do not
paste transcripts.
```

## 5. ADVANCED (file-aware coding projects): reviewer reply when I paste assistant context
```text
I am pasting Claude output/context. Do not start coding. Reply in this structure only:
1. Summarize what happened, clearly separating confirmed facts from inference.
2. Say whether a manual smoke/test is required now. If yes, give a numbered QA-style checklist with
   exact URLs/actions/settings, expected result per step, one PASS line, failure decoding, and stop
   conditions.
3. Give me the copy-pasteable message I should tell Claude next, with boundaries and gates.
```
