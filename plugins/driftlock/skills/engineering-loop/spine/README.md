# The `.agents/` reviewer handoff: starter copies

These files let a builder agent ask a read-only reviewer for a verdict without the owner copying
messages between two chats. Section 3b of `AGENTIC_ENGINEERING_LOOP.md` explains the idea.

## Set it up in a repository

1. Copy `ask_codex.py`, `CODEX_BRIEF.md` and `REQUEST_TEMPLATE.md` into a folder named `.agents/`
   at the repository root. Copy this README too if you like.
2. Add these two lines to the repository's `.gitignore`:

   ```text
   .agents/codex_requests/
   .agents/codex_responses/
   ```

3. Install the Codex CLI and sign in to it once, so that `codex --version` works in a terminal.
4. Commit the copied files.

Edit `CODEX_BRIEF.md` for the project if it needs more, for example the gate command or files the
reviewer must always read. Keep its absolute boundary.

## Use it

1. Write `.agents/codex_requests/001-diff-first-change.md` from `REQUEST_TEMPLATE.md`.
2. Run `python .agents/ask_codex.py 001-diff-first-change.md`.
3. Read `.agents/codex_responses/001-diff-first-change.md`.

The script exits 0 when the answer's last line is exactly `VERDICT: GREENLIGHT`, 2 when it is
exactly `VERDICT: HOLD`, 3 when an answer was saved without one such final line (or with a
conditional one, such as "GREENLIGHT if the tests pass"), and 1 when nothing was saved. It never overwrites a saved answer, and it stops the reviewer if it runs longer
than `--minutes` (default 30).

The reviewer runs in Codex's read-only sandbox, so it cannot change the repository. The Codex CLI
writes its answer to a temporary file in `.agents/codex_responses/`, and the script saves it under
the request's name. Before it starts, the script checks that `.agents/` and
`.agents/codex_responses/` are plain folders, not links to somewhere else. It does not guard
against another program replacing them while it runs: a program that can do that can already
change anything in the repository.

## What it does not do

It does not decide what a GREENLIGHT allows. Whether a clean diff review lets the builder commit
or push is the project's own rule, written in its `AGENTS.md` or `CLAUDE.md`.

Python 3.9 or newer is enough; the script uses nothing outside the standard library. It runs on
Windows, macOS and Linux.
