# Request template

Save a copy as `.agents/codex_requests/<NNN-kind-slug>.md`, for example `004-diff-login-form.md`,
fill it in, then run `python .agents/ask_codex.py 004-diff-login-form.md`. Number requests in
order; never reuse a name.

```markdown
Kind: diff
(one of: scope, diff, risk, qa, audit, artifact, backlog)

## What was asked
The approved scope in one or two sentences, in the owner's words where possible.

## What changed
Files changed and why. For a scope request: the proposed design and the open technical decisions
you want answered.

## How to see it
For a diff: `git diff main...HEAD` (or the exact range). Name any file the reviewer should read
in full.

## Checks already run
Each command and its result, or "none".

## Must not be committed
Files or data that must stay out of the commit, or "none".

## Live check
If behaviour a person sees has changed: what a person must check before it ships, or "not needed".
```
