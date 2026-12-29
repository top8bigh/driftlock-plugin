---
name: operating-framework
description: "Consult the project's rules for scope, permissions, architecture and commit gates. Use for questions about what is allowed, how reviews can be protected or automated, or before governed engineering. Reading this grants no authority to act."
---

# Operating framework

Read `PROJECT_OPERATING_FRAMEWORK.md` beside this page and the project's own `AGENTS.md` and
`DECISIONS.md` if present. Identify what governs the current request. Distinguish a first
local example, a governed repository and a production system. Report only the applicable
steps. Preserve all user stops and existing stronger rules. A request about policy authorizes
no file changes, external review, new project, Git action or settings change. If the framework
or owner authorization is missing, stop before a gated action and explain why.

For protection that GitHub itself enforces, follow `Protection GitHub enforces` in the
project's `AIPOS.md`. The `gate.py` in this skill's own folder prepares the one file it needs:
`python -I -B -S gate.py <project folder>` says what is there and only reads. Add
`--check "<command>"` to show the file and the owner's steps, which writes nothing, and
`--write` to create it after the owner has seen it and said yes. It never replaces a file,
sends nothing and cannot see or change GitHub's settings. Its last line is `DRIFTLOCK GATE:`
and then PREVIEW, WRITTEN, FILE READY, FILE ALTERED, FILE EARLIER, NO GATE FILE, REFUSED or NOT VERIFIED.
Switching the rule on is the owner's own action. `--review` shows the file for the automatic
review in the same way, and `--review --write` creates it. That file sends each pull
request's changes to a reviewer on the owner's own account, so it needs their yes first.
