# DriftLock plugin for Claude Code

DriftLock is a way of building real projects with an AI assistant without losing the plot: the
project keeps its own memory in plain files, finished work is proven before it is called done, and
the person who owns the project gets told what happened in plain language.

Install this plugin once on a machine and its skills are available in every project you open with
Claude Code, without copying anything into those projects.

## What it adds

- `/driftlock:start-project` turns a plain-language idea into a new project folder with the
  15 starter files: a roadmap, a decisions log, open questions and the rest.
- `/driftlock:prove-it` proves a piece of work is done before it is reported as done. It uses
  the project's own `verify-*` skill when there is one.
- `/driftlock:new-verify-skill` builds that verification skill for a project that has none.
- `/driftlock:owner-update` writes a plain-language status update for the owner.
- `/driftlock:operating-framework` is the rulebook for how a project is built, reviewed and
  shipped.
- `/driftlock:engineering-loop` is how one session runs that loop without the owner relaying
  messages between a builder and a reviewer.
- `/driftlock:reviewer-brief` is the standard a read-only reviewer works to.

Claude may also pick these up on its own when the task matches.

## First 10 minutes

You need Claude Code with its `claude` command, and Git, on the machine.

1. In a terminal run `claude plugin marketplace add top8bigh/driftlock-plugin` (inside a terminal
   Claude Code session, `/plugin marketplace add top8bigh/driftlock-plugin` is the same thing).
   Expected: a line saying the marketplace `driftlock` was added.
2. Run `claude plugin install driftlock@driftlock` (or `/plugin install driftlock@driftlock`).
   Expected: a line saying the plugin was installed. Choose user scope if you are asked.
3. Start a new session in any project and type `/driftlock:owner-update`.
   Expected: Claude answers with a short status update in plain language. That is the pass.

If step 3 says the command is unknown, run `claude plugin list` and check that `driftlock` is
listed and enabled, then start a new session.

To set it up for someone who does not code, follow `FRIENDS_AND_FAMILY_SETUP.md` in the
`plugins/driftlock` folder.

## Updating

Updates do not arrive on their own. Run `claude plugin marketplace update driftlock` and then
`claude plugin update driftlock@driftlock` (or the same two as `/plugin` commands), then start a
new session.

## What it does not do

It adds skills only. It does not switch on a merge gate, install any service, or change a
project's rules: a project's own `CLAUDE.md` and `AGENTS.md` still win where they are stricter.

The three rulebooks were written for one person's projects and then generalised. They show Claude
as the builder and the Codex CLI as the reviewer; the roles matter, not the brands. Their
`[[double-bracket links]]` name each other and the files `/driftlock:start-project` creates.
A reviewer that cannot load a Claude Code plugin reads the same files directly from
`plugins/driftlock/skills/`.

## Status

A personal project, shared as it is. The skills are in daily use by their author; the install
steps above have been run on Windows. No license has been chosen yet.
