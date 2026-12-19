---
name: operating-framework
description: "The DriftLock operating framework: roles, batches, the build loop, the review gate, the commit workflow, security, audit and operations rules for a software project. Use when a project's CLAUDE.md or AGENTS.md points to PROJECT_OPERATING_FRAMEWORK, when setting up how a new project is built and reviewed, or when the owner asks what the framework says about something."
---

# Operating framework

The full rulebook is `PROJECT_OPERATING_FRAMEWORK.md` in this skill's folder. It is the one
canonical copy. It is long: read the section you need, not the whole file.

## Order of authority

1. The project's own `CLAUDE.md` and `AGENTS.md`, and its dated owner decisions, win wherever
   they are more specific or newer than the rulebook. A project may assign who builds
   and who reviews differently from the rulebook; follow the project.
2. Then this rulebook.
3. A stale plan or an archived note is never an instruction.

## Where to look

| You need | Section |
|---|---|
| Who does what: owner, builder, reviewer | 0 |
| What one unit of work is and how big | 1 |
| The steps of every batch | 2 |
| The review gate before a commit | 3 |
| What to show before committing | 4 |
| Branches, commits and pushes | 5 |
| The local test gate | 6 |
| How fast to go | 7 |
| Rules that always apply | 8 |
| Keeping state between sessions | 9 |
| First-time setup of a project | 10 |
| Continuous checks and hooks | 11 |
| Ready-made prompts | 12 |
| Checking the real output | 13 |
| Checks for paid model stages | 14 |
| Security | 15 |
| Audit and compliance | 16 |
| After deploy: operations | 17 |
| Keeping the code healthy | 18 |

## Related skills

- `/driftlock:engineering-loop` runs this framework's loop without the owner relaying messages.
- `/driftlock:reviewer-brief` is the standard the read-only reviewer works to.
- `/driftlock:prove-it` and `/driftlock:owner-update` apply at the end of every batch.

The rulebook's `[[double-bracket links]]` name the other rulebooks and a project's own notes
(`ROADMAP`, `DECISIONS` and so on); the name tells you which file is meant.
