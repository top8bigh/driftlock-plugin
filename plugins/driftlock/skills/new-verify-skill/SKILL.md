---
name: new-verify-skill
description: "Build a verification skill for the current project: a small helper plus notes that let an agent drive the project's real commands, pages or API and keep proof, so later work can be proven done without the owner checking by hand. Use only when the owner asks for a verification skill, or asks for a project's work to be provable or safe to leave running unattended. Never start it on your own during other work."
---

# New verification skill

The goal is one folder, `.claude/skills/verify-<project>/`, that a future agent can follow with
no other context to prove the project still works. `/driftlock:prove-it` uses it once it exists.

If the pstack plugin is installed, read its `create-verification-skill` skill first and follow
it; this page adds the lessons DriftLock learned building its own. If it is not installed, this
page is enough.

## What to build

- `SKILL.md`: when to use it, the hard limits, the commands, where evidence goes, what a pass
  does and does not prove.
- One helper script using only the language's standard library, with four commands:
  `launch` (make a run folder outside the repository and print its id), `doctor` (check the
  preconditions), `drive <feature>` (one user journey, ending in a `PASS` or `FAIL` line and exit
  code 0 or 1), `cleanup` (remove scratch, keep evidence).
- `features/<name>.md`, at most five: what the feature is, how a user reaches it, how the helper
  drives it, and the gotchas.

## How to build it

1. List the journeys the owner cares about, in their words. Pick three to five. Ask the owner
   only if the repository and its notes do not tell you.
2. For each journey find the real entry point: a command, a URL, an API call. Drive that, not an
   internal function. Drive it against a local, scratch or test target only. A journey that
   would touch production, deploy, send a message, move money, or change or delete real data is
   never driven: list it as "not verified by this skill" and name who can verify it.
3. Write the helper one journey at a time and run it. Do not write a journey you have not run.
4. Give every journey a negative control: a bad input that must produce `FAIL`.
5. Run every journey, then cleanup, and confirm the evidence survives.
6. Have a different model review the helper for checks that can never fail before it merges.

## Rules learned the hard way

- No command that runs arbitrary text. The helper drives named journeys only.
- Scratch and evidence live outside the repository, under one fixed folder in the system temp
  directory that the helper itself creates, in a subfolder named by the run id. Cleanup takes a
  run id, never a path. It deletes only the scratch subfolder of that run, only when that
  subfolder sits directly under the helper's fixed folder, and only when it carries the marker
  the helper wrote naming that run.
- Before and after each journey compare `git status` and list new ignored files; `git status`
  alone cannot see them.
- If the project has live state on some machines (a database, a control folder), the helper must
  refuse to run beside state it did not create, and must not accept a marker anyone could make by
  hand.
- Read the thing being checked and the checker from the same saved version, so an unsaved edit
  cannot sway the verdict.
- Strip credentials from the environment of every child process. Where a tool insists on one,
  pass an obviously made-up value and point any proxy at a closed local port.
- Anything that needs the network, a sign-in or a real account is listed as "not verified by
  this skill", with who can verify it.
- State measured facts with the date and the machine. Mark guesses as guesses.

## Websites and sign-ins

For a journey on a website the agent uses the browser tools, not the helper. Write the journey
as numbered steps with the expected text after each one. The owner signs in themselves, once;
the skill never stores or types a password. A website journey only reads: it opens pages and
compares what they show. It never submits, changes or deletes anything on a real site. A journey
that needs a write is listed as "not verified by this skill".

## Done means

Every journey was run and its result recorded honestly, a bad input failed, cleanup kept the
evidence, the checkout was unchanged, and the notes say what is not verified.
