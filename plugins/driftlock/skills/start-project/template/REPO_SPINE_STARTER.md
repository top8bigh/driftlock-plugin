# Repo Spine Starter (the code repository, not this notes folder)

The agentic loop ([AGENTIC_ENGINEERING_LOOP.md](AGENTIC_ENGINEERING_LOOP.md)) runs from a small set of files that live in the
CODE repository, not in this notes folder. When you create `{{REPO_PATH}}`, scaffold these so
the scope -> build -> review -> commit loop works from day one. The `.agents/` files have ready
starter copies (see below); the rest are short and written for the project.

## Files to create in the repo root
- **AGENTS.md** - the durable rulebook: roles (Claude builds / Codex reviews / Owner decides), the
  build loop, the TWO gates (scope gate + commit/diff gate), the decision-routing rule
  (verifiable-correct technical questions -> Codex; product / taste / direction / live-smoke /
  deploy -> owner), the gate command, and the rule: **surface an owner check as a step-by-step QA
  checklist** (exact actions + URLs + settings + expected results + pass/fail + failure decoding),
  never a vague "please verify". It should also carry the durable-doc rule: update project memory
  when material facts change, not only at close-session.
- **COMMANDS.md** - paste-able triggers + what each slash command does.
- **ACTIVE_WORKFLOW.md** - the live "who is driving" flag + reviewer wiring (Codex CLI shelled in;
  fallback to a labeled fresh-context subagent if absent).
- **.agents/** (recommended) - a FILE-BASED reviewer handoff so the gates run in-harness with no
  copy-paste relay: `CODEX_BRIEF.md` (the standing reviewer brief loaded every call), `ask_codex.py`
  (writes a request, shells the reviewer READ-ONLY, captures the verdict), and gitignored
  `codex_requests/` + `codex_responses/` instances. The reviewer never writes repo bytes; the helper
  does. Number requests per kind (scope / diff / risk / qa / audit); in a multi-session repo, watch for
  id collisions. `CODEX_BRIEF.md` should also define owner-facing Claude-context replies:
  summarize what happened, say whether a manual smoke is required now, then give the exact
  copy-pasteable message for Claude. Starter copies of `ask_codex.py`, `CODEX_BRIEF.md` and
  `REQUEST_TEMPLATE.md`, with set-up steps, ship with the DriftLock plugin: in Claude Code,
  `/driftlock:engineering-loop` finds them; in the plugin's public repository they are in the
  `engineering-loop` skill's `spine/` folder.
- **BACKLOG.md** - the machine-readable queue: each row has `id` / `priority` / `mode (AFK|HUMAN)` /
  `blocked_by` / `item`. The loop picks the highest-priority unblocked **AFK** row and never
  auto-starts a **HUMAN** row. HUMAN means owner-gated (decision, live-smoke, deploy, destructive data
  op, auth/quota/tenant/report risk), not automatically "manual smoke required."
- **.claude/commands/{scope,build,review,commit,close-session,resume}.md** - the slash commands that
  drive the loop.

## How the two gates work (encode in AGENTS.md)
- **Scope gate** (before code): the reviewer reads the SCOPE PACKET, ANSWERS the technical open
  decisions, and returns GREENLIGHT / HOLD. Catches a wrong design while it is still words.
- **Commit/diff gate** (before push): the reviewer reads the DIFF and returns GREENLIGHT / HOLD.
- Posture is per-project: a sandbox repo may auto-commit on a clean greenlight; a production repo
  keeps deploys owner-cleared. **Once a project has real users/customers the posture tightens** - name
  the graduation triggers (a 2nd worker/instance, recurring lock contention, the first paying customer)
  before you need them, and require backups + a PROVEN restore drill before external onboarding.
- **Owner-interruption discipline:** the loop runs autonomously to a reviewable diff (and commits on a
  clean greenlight if the posture allows). Surface a manual check ONLY when it blocks NOW and the loop
  can't self-verify - never hand over a premature or conditional checklist.

## Gate + CI
- Wire ONE offline gate command (e.g. `{{GATE_COMMAND}}`) and a CI job that runs the same gate on
  push. Tests use synthetic fixtures only. Add a repo-hygiene guard early (fail if secrets / PII /
  build artifacts / databases are tracked).
- For any guard/auth/limit/permission logic, add a MUTATION proof (delete the line -> a test goes red),
  so a security guarantee can't silently rot into a false-green.
- If the project has a user-facing OUTPUT surface (a report, an export, a rendered document), add a
  content-free NON-REGRESSION "golden" guard (counts/structure don't silently drop) + require an owner
  live-smoke after changes to it.
- If the toolchain is encoding-sensitive, pin a source rule (e.g. ASCII-only Python/logs) and enforce
  it in the gate, so a stray non-ASCII byte can't crash a Windows/CI run.

## Reference
- The shared spec: [AGENTIC_ENGINEERING_LOOP.md](AGENTIC_ENGINEERING_LOOP.md) (the model, the phases,
  golden-gated autonomy).
- The reviewer standards the diff gate enforces:
  [CODEX_REVIEWER_BRIEF.md](CODEX_REVIEWER_BRIEF.md).
- A working example should use synthetic or public-safe project content only: no private paths,
  no confidential names, no real customer details.
