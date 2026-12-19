# DriftLock

Skills for Claude Code that keep an AI-built project honest: the project remembers its own plan,
finished work is proven before it is called done, and you are told what happened in plain
language. Install once; it works in every project on the machine.

## Install

```text
claude plugin marketplace add top8bigh/driftlock-plugin
claude plugin install driftlock@driftlock
```

Run those in a terminal, then start a new Claude Code session. You need Claude Code and Git;
no GitHub account. Or paste this page's link into Claude Code and ask it to install the plugin.

## Get started

1. Type `/driftlock:start-project` and describe your idea in a few plain sentences. You get a
   project folder with a roadmap and first steps.
2. When Claude says something is done, say "prove it". That runs `/driftlock:prove-it`.

That is all you need. To check the install worked, type `/driftlock:owner-update`: Claude should
answer with a short status in plain language. If the command is unknown, run `claude plugin list`,
check `driftlock` is listed and enabled, and start a new session.

A step-by-step first project, from idea to proven work, is in `GUIDE.md` in the
`plugins/driftlock` folder. Helping someone who does not code? Follow
`FRIENDS_AND_FAMILY_SETUP.md` in the same folder.

## Skills

| Skill | What it does |
|---|---|
| `/driftlock:start-project` | Turns an idea into a project folder with 15 starter files. |
| `/driftlock:prove-it` | Proves work is done before it is reported as done. |
| `/driftlock:owner-update` | Writes a plain-language status update. |
| `/driftlock:new-verify-skill` | Builds a project's own verification skill, which `prove-it` then uses. |
| `/driftlock:operating-framework` | The rulebook for how a project is built, reviewed and shipped. |
| `/driftlock:engineering-loop` | How one session builds and gets reviewed without you relaying messages, with the helper files to set it up. |
| `/driftlock:reviewer-brief` | The standard a read-only reviewer works to. |

Claude may also pick these up on its own when the task matches.

## Update

```text
claude plugin marketplace update driftlock
claude plugin update driftlock@driftlock
```

Updates do not arrive on their own. Start a new session afterwards.

## Good to know

- It adds skills only. It does not switch on a merge gate, install a service, or change a
  project's rules: a project's own `CLAUDE.md` and `AGENTS.md` still win where they are stricter.
- The three rulebooks show Claude as the builder and the Codex CLI as the reviewer; the roles
  matter, not the brands. A reviewer that cannot load a plugin reads the same files from
  `plugins/driftlock/skills/`.
- A personal project, shared as it is, under the MIT license: see [LICENSE](LICENSE). The
  install steps have been run on Windows.
