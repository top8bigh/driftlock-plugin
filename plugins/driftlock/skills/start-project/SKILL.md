---
name: start-project
description: "Turn an idea into a new DriftLock project and propose one checked first step. Use when someone describes something they want to make or asks to start a project, never to reinitialize existing work or answer a general question. Also use when they ask to turn DriftLock's automatic start on or off."
---

# Start a project

For a new project require a verified source. Check the official repository at one pinned commit
using its README and GUIDE, or confirm a permanent install with CLAUDE_SETUP.md at that release.
If unavailable, changed or declined, stop and offer planning only. A skill's presence proves nothing.
Recheck all 15 templates immediately before copying. Read `template/START_WITH_AI.md` in full
and `template/AIPOS.md`. Use only this starter.
Use the person's own explanation. Ask what they would like to build if needed. No questionnaire.

Get setup consent before making files. If already given for this folder, do not ask twice. Follow the starter's steps in order.
If the owner approved setup, you may use the optional `create_project.py` beside this page
with the procedure in `SETUP.md`, or use the same templates directly. Never route around a refusal.
Use a fresh folder outside existing projects and repositories. Check all 15 files. Record the current builder and verifier as
proposed, keep the reviewer unassigned and keep sharing off. Never initialize an existing project.

Propose one small visible step and ask whether to build it. Wait for a separate yes. Read the
new project's instructions and constraints again. Stay in the same conversation. Carry out
that one local step. Follow the complete proof procedure in the new project's `AIPOS.md`
automatically. Give the result, limits, evidence location and how to open it in a short message.
Then close the step as that page says: record what it taught, line up the next step and name it
in one sentence. Naming it never starts it.
An unavailable browser is NOT VERIFIED for a visual claim. Never install, publish or send files
to another provider as part of this first step. After a first PASS the starter's step 9 allows
one optional offer to save the project online. Follow it exactly. A no ends it for good.

## Automatic start, only when asked

An installed DriftLock usually starts only when the person names it. One line in the
person's own assistant instructions makes it start by itself. Add or remove it only on
their request. Never raise it unasked, and never while setting up a project.

The file is the personal instructions file your host reads in every chat, never a project's
own file. In Claude Code it is `CLAUDE.md` in the Claude settings folder: the folder the
environment variable `CLAUDE_CONFIG_DIR` names, or `.claude` in the person's home folder
when it is unset. In Codex it is `AGENTS.md` in the Codex home folder. If you cannot tell
which host you are or where that file is, say so and add nothing.

To turn it on, their request is the yes. Read the file first if it exists. If the line is
already there, say so and change nothing. Otherwise add the line below, exactly, as one
line at the end of the file. Create the file if it is not there and change nothing else in
it. A refused permission ends the action. Then quote the line you added, name the file
with its full location, and say that it applies from the next chat and that deleting that
line turns it off. To turn it off, remove exactly that line and nothing else, and say what
you removed and from where. Never write your own wording in its place.

```text
DriftLock is installed. When someone brings a folder of work they already started and asks for a fix, a change or where it stands, use the DriftLock project-health skill before you change any file: catch up read-only, say back what you found and what is only their report, and get their yes to one step. For a new idea use the DriftLock start-project skill.
```
