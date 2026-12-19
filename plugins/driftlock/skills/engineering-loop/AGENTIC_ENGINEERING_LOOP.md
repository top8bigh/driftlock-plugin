---
status: active
project: vault
type: rules
---
# Agentic Engineering Loop - From Paste-Relay To Orchestrated Build

> **Summary:** How to take a project from "vibe coding" (owner pastes prompts between a
> builder chat and a reviewer chat, one hit-list item at a time) to "agentic engineering"
> (one orchestrated session runs the build<->review loop in-harness, fans the hit list out
> in parallel, and surfaces to the owner only for the genuinely human gates). This is the
> execution layer for [[PROJECT_OPERATING_FRAMEWORK]] - same roles and gates, automated
> relay.
>
> **Sources:** [[PROJECT_OPERATING_FRAMEWORK]] (sections 0, 1, 3, 5, 12),
> [[CODEX_REVIEWER_BRIEF]], owner decisions 2026-06-29 and 2026-06-30.
>
> **Last updated:** 2026-12-18. **Status:** in use. The loop was first run on one sandbox
> project and one production project; the two postures below come from that.
>
> **Words used here.** *Builder* and *reviewer* are two different actors from two different
> vendors; the examples use Claude as the builder and the Codex CLI as the reviewer. A
> *sandbox* project is one its owner has explicitly named non-production in the project's own
> rules, with no external users, no live integrations, no production credentials, no customer
> data and no irreversible outside effects. Every other project is *production-posture*,
> including one nobody has classified yet. *Golden* means a counted, checked-in baseline of the
> project's real output.

---

## 1. The bottleneck this removes

In a paste-relay loop the **owner is the message bus**: paste scope -> reviewer, paste the
reviewer's verdict -> builder, paste commit clearance, paste the memory-update prompt. Four
chats, ~6 manual relays per fix, one roadmap item at a time. Two stacked taxes:

1. **Relay latency** - a human carrying messages between two stateless chats.
2. **Serial cadence** - one hit-list item per loop, no parallelism.

Agentic engineering removes the human from the *mechanical relay* while keeping the
human on the *judgment gates* (taste, live-smoke, production clearance, golden
verification). The [[PROJECT_OPERATING_FRAMEWORK]] already anticipates this in section
3 (AFK loop mode) and section 0 (parallel-agent isolation); the harness can now execute
what the framework had to simulate with a human.

## 2. Locked decisions (owner, 2026-06-29)

- **Reviewer = a second vendor's CLI, shelled in.** The loop invokes the reviewer CLI on the
  diff and parses a structured GREENLIGHT / HOLD, preserving real model + actor diversity (the
  framework's "builder and reviewer must be different actors" rule). A fresh-context
  review subagent from the builder's own vendor is the cheap first filter (framework 4b /
  `/code-review` + `/security-review`), NOT a substitute for the load-bearing reviewer gate.
  The load-bearing scope and diff gates must be a different vendor's CLI; a same-vendor review
  can never authorize a commit, a push or any step of autonomy.
- **One toolchain across projects.** When more than one project adopts the loop, stand the
  same spine up in each so the commands and files are identical everywhere.
- **Autonomy is golden-gated** (see section 4). The loop stops whenever a manual owner
  check is needed OR whenever it cannot PROVE the golden output still holds. This is
  the direct response to the "output silently, slowly got worse" failure - quality is
  enforced as a counted tripwire, never a vibe.
- **Two reviewer gates + decision routing (owner, 2026-06-29).** The reviewer gates BOTH the
  SCOPE (reviews the scope packet, ANSWERS the technical open decisions, GREENLIGHT/HOLD before
  any code) and the DIFF (GREENLIGHT/HOLD before push). The scope gate catches a *wrong design*
  while it is still words (wrong column/key, a missing dedupe or security primitive, mis-sliced
  work, a wrong module boundary); the diff gate catches a *wrong implementation* of a right
  design. **Routing rule:** a question with a verifiable correct answer is the reviewer's
  (canonicalization/validation rules, return-value semantics, slice + module boundaries, test
  strategy, library/pattern choice); a business / product / taste / risk judgment is the
  owner's (priority + direction, taste, golden-ratchet sign-off, live-smoke, production deploy).
  The scope packet SPLITS its open decisions into these two buckets - never hand the owner a
  question the reviewer can answer. Rationale: catching a wrong design at scope-time costs a
  sentence; catching it after a full diff is built costs the rebuild.

## 3. Toolchain mapping (framework concept -> harness primitive)

| Framework concept (human era) | Agentic primitive (automated) |
|---|---|
| Owner relays messages between builder and reviewer | One orchestrator session hands off to a reviewer step automatically |
| Reviewer chat window | The reviewer CLI (for example `codex`) invoked from the loop, carrying [[CODEX_REVIEWER_BRIEF]] |
| Copy/paste session prompts (the project's `AGENT_SESSION_PROMPTS`) | `.claude/commands/*.md` slash commands (`/scope`, `/build`, `/review`, `/commit`, `/close-session`) |
| One fix at a time | Workflow pipeline over the backlog + a git worktree per item (framework 0) |
| 4b self-review | `/code-review` + `/security-review` subagents (fresh context) |
| Hit list as roadmap prose | Structured backlog: each item has `priority`, `blocked_by`, `AFK \| HUMAN` |
| "NO MORE TASKS" stop | Loop stop sentinel when the AFK queue is dry |
| Continuous durable-doc update | every ship/commit/decision/finding updates the project's `ROADMAP` / `BATCH_LOG` / `DECISIONS` / `OPEN_QUESTIONS` IN-TURN; `/close-session` is only a final reconciliation sweep |

## 3b. The file-based handoff (.agents/) - the automated relay made concrete

The top row of section 3's table ("owner relays messages" -> "one orchestrator hands off
automatically") is realized by a small in-repo convention: **`.agents/`**. It is the spine that
lets the builder use the reviewer as a parallel reviewer / planner / QA / risk sidecar WITHOUT
the owner copying messages between two chats.

- **One-way channel.** The builder shells the reviewer in (its CLI on PATH); the reviewer cannot
  call the builder, and we do not want it to - the builder is the single orchestrator and single
  writer. The **response file is the bridge**: the reviewer's verdict is persisted to disk where
  the builder reads it. That - not a new reviewer->builder channel - is what removes the owner as
  the mechanical relay.
- **Lifecycle.** The builder writes `.agents/codex_requests/<NNN-kind-slug>.md`, runs
  `python .agents/ask_codex.py <id>.md`; the helper shells `codex exec --sandbox read-only`
  carrying `.agents/CODEX_BRIEF.md` + the request, and writes the verdict to
  `.agents/codex_responses/<id>.md`. **The reviewer never writes repo bytes** (read-only sandbox
  + the brief's absolute boundary); the helper writes the response. This retires the "the owner
  relays messages between you and the builder" framing in [[CODEX_REVIEWER_BRIEF]] for any
  repository that has the spine.
- **The two gates are two request kinds.** `/scope` -> a `scope` request; `/review` -> a `diff`
  request. A clean `diff` GREENLIGHT stays load-bearing (authorizes commit + push, sandbox posture).
- **Parallel lanes (the point during long builds).** Build turns can run 20+ minutes; rather
  than idling the reviewer until the end-gate, the builder fires ONE sidecar request at the start
  of a build and collects it when the build lands: `scope` (next slice), `risk` (adversarial
  failure-mode hunt), `qa` (owner live-smoke checklist), `audit` (docs/repo consistency),
  `artifact` (diagnosis of a bad output file), `backlog` (queue grooming). The reviewer stays
  read-only and never edits the files the builder is building; any spike is throwaway, never the
  committed implementation.
- **Hygiene.** Request/response instances are gitignored (working artifacts); the convention files
  (README, CODEX_BRIEF, REQUEST_TEMPLATE, ask_codex.py) are tracked and portable. Starter
  copies ship in the `spine/` folder next to this rulebook; its README says how to set them up.

Every framework gate and role is unchanged - this only automates the relay the owner carried by hand.

## 4. The golden-gate autonomy model (the heart)

The loop's autonomy is bounded by its ability to **prove non-regression against a
counted golden baseline**. This is what stops the silent-decay failure mode.

**The tripwire must exist in code first.** The project keeps a harness that renders or
captures its real output and compares it with the checked-in golden, plus a test that fails
when they differ. A project with no such harness has no autonomy to grant: build it before
phase 3 (section 6).

**Counted invariants the golden must assert** (hard numbers, never eyeballing). Each project
lists its own; the shape is always "a count that must not drop, and counts that must agree":
- Every item the output declares has the thing it promises. In a document that lists
  entries and promises an attachment for each, attachment count **==** declared-entry count; a
  drop is a hard RED.
- No drop in the number of declared items.
- No drop in the number of links or references the output carries.
- All required sections present.

**The decision rule each loop iteration:**

```
run the project's gate + golden/parity harness
  |
  +-- golden GREEN  AND  no HUMAN-tag (section 5) -->
  |        sandbox project the owner authorized for Phase 3 (section 6):
  |             commit + push on a clean reviewer GREENLIGHT, confirm CI green
  |        any other sandbox project: STOP at a reviewable diff
  |        production-posture project: STOP at a reviewable diff; owner clears deploy
  |
  +-- golden shows ANY drop, OR harness can't run, OR slice touches a
           user-visible output surface or anything that feeds one -->
           STOP. Surface a live-smoke packet for owner verification. NEVER auto-commit
           a change to an output surface.
```

**Ratchet, never silent drift:** the golden baseline only moves *up* with an explicit
owner sign-off. The loop may never lower the baseline to make a slice pass - a drop is
RED and stops the loop. This is the codified defense against "slowly getting worse."

## 5. HUMAN-stop triggers (the loop always stops and asks)

- The golden / parity bar drops, or the harness cannot run.
- The slice touches a **user-visible output surface** (the generated report or
  document) or **anything that feeds one** (a data source, an image step, a transform):
  owner live-smoke required, whether or not the golden covers that surface yet. Adding a
  new output surface or feeder is itself a stop.
- **Production posture:** any deploy of a credential or quota store, or any
  auth / quota / tenant-isolation surface - owner-cleared, never autonomous.
- **Aperture-widening:** enabling self-serve for a new
  user/domain, or any step toward EXTERNAL/paying customers, is an explicit OWNER decision
  against the transition-risk set (a proven restore drill + authenticated resource/cost
  limits + an admin-action audit trail + customer lifecycle), never a switch the loop
  flips. Dogfood/sandbox success is not production readiness.
- A new dependency is introduced (treat as a review item, framework 15).
- A reviewer HOLD that the loop cannot resolve within N fix rounds.
- Any item tagged `HUMAN` in the backlog (taste, an unresolved decision, a live/secret
  step).

Everything else (the `AFK`-tagged, unblocked backlog that touches no output surface and
nothing that feeds one) the loop may clear to a reviewable diff on its own - after burn-in.

## 5b. When NOT to stop (don't manufacture an owner gate)

The section-5 triggers are the ONLY reasons to involve the owner. A stop is warranted
only when a check is BOTH (a) blocking the loop right now AND (b) something the agent
cannot verify itself. If either is false, proceed - do not surface it. Over-stopping
re-creates the human-as-message-bus bottleneck this whole loop exists to remove.

- **The commit/push is autonomous** on a clean reviewer GREENLIGHT (section 2 / framework
  3), in a project that has reached Phase 3 (section 6). Never stop to ask "should I commit/push?"; if the harness blocks the push, fix it
  with a settings permission rule - don't route the decision to the owner.
- **Don't hand over a future / conditional checklist.** A post-deploy live-smoke is NOT
  a current check when no deploy is happening; presenting it as "what remains is yours"
  is noise (and "it's yours" + "no need to run it yet" in one breath is self-
  contradictory). Raise a live-smoke at the MOMENT the owner actually deploys, not before.
- **A finished slice is done.** Built, gated, pushed, CI green, AND its durable docs updated
  (BATCH_LOG row, ROADMAP status, any DECISIONS/OPEN_QUESTIONS deltas) = end there, with at most a
  one-line "shipped; <next> is next." No pending-obligation framing, no premature QA. (The doc update
  is part of "done," not a deferred pass.)

(The rule in one line: stop only when a manual check is genuinely necessary now and the
agent cannot verify it itself.)

## 6. Rollout (earn the autonomy; framework section 3 "burn-in")

- **Phase 0 (no autonomy, immediate paste relief):** ship `.claude/commands/` slash commands,
  a structured `BACKLOG` file, `AGENTS.md` and the `.agents/` reviewer handoff in the
  repository.
- **Phase 1 (single-item in-harness loop):** orchestrator scopes -> **reviewer scope gate**
  (answers the technical open decisions + GREENLIGHT/HOLD) -> builds -> `/code-review` +
  `/security-review` -> **reviewer diff gate** -> STOP at diff. Owner watches, tunes the loop
  prompt, and is asked only for OWNER-LEVEL decisions. Removes ~5 of the 6 relays per fix.
  Stop-at-diff for EVERY project here, sandbox or not.
- **Phase 2 (fan-out):** Workflow pipelines the `AFK` backlog with a worktree per item;
  merged to trunk one at a time through the gate. Owner does ONE review pass over the
  queued diffs. Golden gate runs on every item that touches an output surface or its feeders.
- **Phase 3 (named sandbox projects only):** auto-commit on a clean reviewer GREENLIGHT **when
  the golden bar is green and no HUMAN-trigger fired**. A project enters Phase 3 only when its
  own rules name it as Phase-3-authorized and record the owner's dated authorization; being a
  sandbox is not enough by itself. A production-posture project stays stop-at-diff +
  owner-cleared deploy permanently.

## 7. Prerequisites / blockers

- **The reviewer CLI is installed and signed in** on the machine that runs the loop. The
  reviewer gate then runs for real at BOTH the scope and diff gates; the fresh-context review
  subagent from the builder's vendor is only a labeled fallback if the reviewer CLI drops off
  PATH (model diversity lost). Phase 1 is blocked until this holds.
- **The repository has the full spine:** `.claude/commands/`
  (`/scope /build /review /commit /close-session /resume`), `AGENTS.md`, the `.agents/`
  reviewer handoff, and a structured `BACKLOG.md`.

## 8. What does NOT change (keeps it engineering, not faster vibe coding)

- The project's offline gate command + the CI server-side twin stay the
  objective green/red record.
- Trunk-based commits, `git fetch` first, `git commit -F`, verify local == origin
  (framework 5). No PRs, unless the project's own rules route work through pull requests;
  then those rules apply.
- Privacy / honesty / encoding hard rules (framework 8) and the security surface
  (framework 15) are unchanged and reviewer-enforced.
- The production carve-out (framework 3): the autonomous greenlight loop is for
  **sandbox** projects; production deploys keep owner clearance.

## Related pages

- [[PROJECT_OPERATING_FRAMEWORK]] - the roles, gates, and build loop this automates
- [[CODEX_REVIEWER_BRIEF]] - the standards the shelled-in reviewer carries
- The project's own `AGENT_SESSION_PROMPTS` - the paste-prompts that become slash commands
- The project's own `SOUL` - the values the loop must keep (customer-first security,
  QA-mindset, honesty)
