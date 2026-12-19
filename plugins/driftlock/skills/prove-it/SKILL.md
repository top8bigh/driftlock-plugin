---
name: prove-it
description: "Prove a piece of work is done before saying it is done. Use before reporting a task as finished, fixed, working, passing or ready, before opening a pull request for it, and whenever the owner asks whether something really works. Drives the real thing, keeps the evidence, and reports honestly what was not checked."
---

# Prove it

A claim that work is done needs evidence a stranger could check. Reading the code is not
evidence. A passing unit test is evidence about the test.

## Steps

1. **Find the project's own verification skill.** Look for `.claude/skills/verify-*/SKILL.md` in
   the repository you are working in. If one exists, read it and follow it; it outranks this
   page. If none exists, carry on here, and say in your report that the project has no
   verification skill yet (`/driftlock:new-verify-skill` builds one).
2. **Name the claim.** One sentence a user would recognise: "the monthly report downloads with
   this month's figures", not "the function returns the right value".
3. **Drive the real surface.** Run the command, open the page, call the endpoint: the same way a
   person would reach it. Use made-up inputs, never real customer data.
4. **Add a negative control.** Feed one input that must fail and confirm it fails. A check that
   cannot fail proves nothing.
5. **Check for side effects.** Compare the state of the checkout before and after (`git status`,
   including new files). Say what the run left behind.
6. **Keep the evidence** outside the repository: the commands, exit codes and output, or
   screenshots for a page. Give its location in the report.
7. **Report in four lines:** what was driven; the result (PASS or FAIL, never "mostly"); what was
   not verified and why; where the evidence is.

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
