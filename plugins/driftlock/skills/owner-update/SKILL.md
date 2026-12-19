---
name: owner-update
description: "Write a status update for the project owner in plain language. Use at the end of a task, when reporting a result, a failure or a blocker, and whenever the owner asks where things stand. Covers what changed, why it matters, what works now, what happens next and whether the owner has to do anything."
---

# Owner update

The owner is not a programmer. They should finish the update able to say what changed and
whether they need to act, without knowing any internal term.

## Say, in this order

1. **What changed**, in one or two sentences.
2. **Why it matters** to someone using the product.
3. **Whether the product improved** or only internal work happened. Reviews, plans, checks and
   notes are internal work; say so.
4. **What works now**, and how that is known. If it was not checked, say "not verified".
5. **What happens next.**
6. **What the owner must do.** When nothing: write exactly `You do not need to do anything.`

## Rules

- Lead with the result, not the story of how you got there.
- A failure, a wrong turn or a skipped step is reported as plainly as a success.
- Keep commit ids, check names, model names and file paths out of the main text. Put them in one
  short evidence line at the end, only when useful.
- No term the owner has not been told. Say what a thing does, not what it is called.
- If the project's own instructions set a stricter format for updates, use theirs.
- This skill shapes the update. It grants no authority and removes no approval a project
  requires. Always bring to the owner: product direction, a bigger scope, anything destructive
  or that cannot be undone, any production or deployment action, or one that reaches several projects at once, meaningful cost,
  anything needing an authority you do not hold, and a result still unresolved after three
  attempts. Ordinary back-and-forth with a reviewer is not theirs to carry.
