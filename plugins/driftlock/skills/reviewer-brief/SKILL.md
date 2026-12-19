---
name: reviewer-brief
description: "The DriftLock reviewer brief: the standards a read-only reviewer works to, the review checklist and the verdict format. Use when asked to review a change read-only, when briefing another agent or model to review one, or when a project's CLAUDE.md or AGENTS.md points to CODEX_REVIEWER_BRIEF."
---

# Reviewer brief

The full brief is `CODEX_REVIEWER_BRIEF.md` in this skill's folder. It is the one canonical copy.
The file name says Codex because Codex was the first reviewer; the brief applies to whichever
agent is reviewing.

## How to use it

- **You are the reviewer:** read the whole brief first. You do not edit, commit or push. You hand
  back findings and a verdict in the brief's output format.
- **You are briefing a reviewer that cannot load this plugin** (another vendor's tool, a
  subprocess): give it the brief's text or the path to the file. Do not summarise it from memory.

## Order of authority

The project's own `CLAUDE.md`, `AGENTS.md` and dated owner decisions win wherever they are more
specific or newer, including who builds and who reviews on that project. A verdict from this
brief is a review result; it is not permission to merge, release or deploy.

## Where to look

| You need | Heading in the brief |
|---|---|
| What the reviewer is and is not | Your role |
| What a review hands back | What you DO provide |
| The checklist | What to check in a review |
| The shape of the verdict | Review output format |
| Who commits | Commit / GitHub note |
