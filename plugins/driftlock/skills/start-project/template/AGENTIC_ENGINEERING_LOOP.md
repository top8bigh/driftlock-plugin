# Engineering loop

## 1. When to use it

Use this for a repository with owner-approved engineering work. A plain local example can follow `AIPOS.md`. This page cannot authorize setup, outside sharing or publication.

## 2. Decisions

Only the builder edits. The verifier records the real outcome. The independent reviewer is read-only, uses another provider, and receives the full rules with each request. An owner may veto, pause or change direction at any time. The default is stop at a reviewable diff. All five conditions in `PROJECT_OPERATING_FRAMEWORK.md` section 3 govern any autonomous commit and push. If they are unavailable, stop.

## 3. From a proposal to actual changes

Work through the framework's section 2 in order. Approve a small scope, build, check the real result, conduct the fresh self-review and get an independent review of the exact changes. Keep a dated account of failures, progress, decisions and open issues. Recheck the entire affected surface after a correction.

## 3b. Outside review

The full kit's `Tools/review` is optional. Its guide explains the owner-controlled grant, access list, protected launcher and costs. No project note grants permission. Use no substitute route after a refusal. Only a full, structured answer for the exact snapshot can clear its corresponding gate. If the reviewer lacks the change or standards, require HOLD. Never infer approval from prose. Without authorized review, stop before the gated action.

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
  |        sandbox project the owner authorized for Phase 3 (section 6),
  |        with all five conditions in framework section 3 holding:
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
- A reviewer HOLD that the loop cannot resolve within the agreed number of fix rounds.
- Any item tagged `HUMAN` in the backlog (taste, an unresolved decision, a live/secret
  step).

Everything else (the `AFK`-tagged, unblocked backlog that touches no output surface and
nothing that feeds one) the loop may clear to a reviewable diff on its own - after burn-in.

## 5b. Human decisions

Apply section 5 in addition to the project's hard rules. The limit is three fix rounds for one intended result, unless the project's own notes set fewer. A round is one set of related corrections followed by the next check of the corrected result. The count follows the result across reviewers, conversations, new names and splits of the same correction, as `AIPOS.md` sets out where the project has that page, and only the owner can allow more. The limit clears nothing: a formal HOLD blocks its gate until the required review of the exact change clears it, and a required review is never skipped because an optional one found nothing serious. Do not ask the owner for a check you can safely do. Do not present future tasks as immediate work. An unexpected refusal or missing permission has priority over throughput. Never weaken controls to make progress.

## 6. Levels of automation

0. Use a small ordered backlog. Keep one writer. Confirm the independent review path and permissions.
1. Run one scope, build and review cycle, then stop at the diff.
2. Only if authorized, isolate independent changes and integrate one at a time, repeating the gate for each exact result. Require the owner's inspection of queued changes.
3. Only a personal sandbox explicitly named and authorized by the owner in dated project notes may proceed under all five conditions in framework section 3. There must be no live integrations, real credentials, customers, production data or outside users. The baseline must exist and remain green. Stop on any human trigger.

## 7. Prerequisites

A missing, expired or ambiguous grant, unknown reviewer identity, unapproved cost, failed test, incomplete review, conflicting file or unavailable rule means stop. If the available assistant cannot perform a check, explain the capability needed. Do not forward the work.

## 8. Finish

Check the latest state before reporting. A local test is evidence about local behavior only. Keep completed plans marked done. Never remove one unless that project's own notes or the owner specifically allow it.
