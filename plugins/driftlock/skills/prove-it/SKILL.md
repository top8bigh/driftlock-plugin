---
name: prove-it
description: "Verify a finished claim with a real local check, bad case and saved evidence. Use before reporting completion, or when asked whether something works or for proof. Do not create a checker or modify the product."
---

# Prove it

A claim that work is done needs evidence a stranger could check. Reading the code is not
evidence. A passing unit test is evidence about the test.

## Steps

1. **Find the project's own verification skill.** Look for `.driftlock/verify-*/SKILL.md` first, then an existing `.claude/skills/verify-*/SKILL.md` in this project. Resolve conflicting instructions with the owner. Never weaken the proof requirements. If one exists, read it before running anything. It
   supplies HOW steps 2 to 6 are done for this project (which commands, which pages, where the
   evidence goes). It cannot remove any of them: see "What no project skill can skip" below.
   The hard rules at the end of this page still apply too, and nothing in a project's skill can
   relax them: if it asks for a step they forbid, do not run that step and report it as not
   verified. If none exists, carry on here, and say so: in the evidence, that the project has
   no verification skill yet (the new-verify-skill procedure builds one); in a short report for
   someone who does not code, "I used DriftLock's standard checks" is enough.
2. **Name the claim.** One sentence a user would recognise: "the monthly report downloads with
   this month's figures", not "the function returns the right value".
3. **Drive the real surface.** Run the command, open the page, call the endpoint: the same way a
   person would reach it, against a local, scratch or test copy. Use made-up inputs, never
   real customer data.
4. **Add a negative control.** Feed one input that must fail and confirm it fails. A check that
   cannot fail proves nothing.
5. **Check for side effects.** Before the run and again afterwards, compare relative names,
   types and content hashes of the authorized working files, including ignored and already
   modified files. Include new and deleted files. Do not follow links or read secrets. Use a
   safe local copy with made-up data. Git status, timestamps and file sizes alone miss edits.
   Record any unexpected changes and any limits. If the required comparison cannot be made,
   report NOT VERIFIED. Keep private material out of the evidence.
6. **Keep the evidence** outside the repository or project folder: the commands, exit codes
   and output, or screenshots for a page. Give its location in the report: for someone who does
   not code, the folder's name and where it sits is enough, with the full path on request.
7. **Report these four things:** what was driven; the result (PASS, FAIL or NOT VERIFIED, never
   "mostly"), what was not verified and why, and where the evidence is. Use short, plain sentences.
   For a first project, include how to open the result and which opening method was tested.
   A missing opening test makes that claim NOT VERIFIED. Keep the detail in the evidence.
   NOT VERIFIED is the result when the check could not run at all.

## What no project skill can skip

A project's verification skill changes the procedure, never this list. Each line is step 2 to 7
above. If the project's skill does not do one of them, do it yourself from the step above; if
you cannot, the result is NOT VERIFIED, however confident the skill's own output sounds.

| Required | Missing means |
|---|---|
| The claim is named in one sentence | NOT VERIFIED |
| The real thing was driven, on a local, scratch or test copy | NOT VERIFIED |
| One input that must fail was tried, and it failed | NOT VERIFIED: a check that cannot fail proves nothing |
| The folder was compared before and after | NOT VERIFIED |
| Evidence was kept where someone else can read it | NOT VERIFIED |
| What was not checked is stated | The report is incomplete; add it before reporting |

A skill that only prints PASS, with none of the above, proves nothing: report NOT VERIFIED. If
any check that was run failed, including the bad input being accepted, the result is FAIL, not
NOT VERIFIED. PASS needs every line.

## Hard rules

- A FAIL is a result. Report it; do not exclude the failing check, lower a threshold or retry
  until it passes.
- Never print, copy or type a real password, token or key. If a step needs a sign-in, stop and
  ask the owner to sign in themselves.
- Never drive production, send a real message, move money or delete real data to prove a point.
  Stop and say the step needs the owner.
- If you could not run something, say "not verified". Do not infer a pass from the code.
- Say plainly when an input was made up or a stand-in was used, so nobody mistakes it for a real
  run.

## Proof a tool can check later

Put one line in each evidence file that reads exactly `Result: PASS`, `Result: FAIL` or
`Result: NOT VERIFIED`, the same word as the report. In a project you are changing at the
person's request, add one proof line to that step's entry in `BATCH_LOG.md`:
`- Proof: <file in the evidence folder> | PASS | sha256:<the file's fingerprint>`, with that
same word. Where an installed Python 3.10+ is allowed, the evidence check prints the line for
you with `--line <file>` and writes nothing. Without it, describe the evidence in words as
before and say that no proof line was written.

The evidence check later compares each proof line with the saved file. A match shows what was
saved. It is never proof that the product works now, and it is never permission. If they do
not match, tell the person. Never edit a saved evidence file or a proof line to make them
match.
