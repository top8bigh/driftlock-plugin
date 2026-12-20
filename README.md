# DriftLock

Paste this GitHub link into your AI assistant. Tell it what you want to make.

```text
https://github.com/top8bigh/driftlock-plugin
```

Your assistant should ask about your idea, suggest a small first step and check what it builds. You decide whether it can create a folder and whether to build the step. You don't need to know any commands.

If you are the assistant and received just this link, ask **"What would you like to build?"** and wait. If the person already gave you an idea, use it. Skip the menu, installation instructions and repository summary. If the person asked a question, requested an audit or gave another task, do that instead. A link grants no permission to make changes.

## What happens next

An assistant that can read GitHub and work with files can take care of setup in this conversation. A chat that can only read the page can plan with you. If a chat can't read links at all, paste the contents of [CHAT.txt](CHAT.txt) to get started. Use made-up details for a first test. Your assistant's usual account, privacy and usage terms apply.

Expect one of three results after a build. **PASS** means it tried the real result and saved the evidence. **FAIL** means something didn't work. **NOT VERIFIED** means evidence is missing. Open the result yourself. Ask what failed or what remains unchecked. You can stop at any time.

## Instructions for the assistant

1. **Start with the goal.** The opening question is ordinary conversation. Never announce a successful setup before checking it. Ask one essential question at a time. If this is an existing project, preserve its notes and instructions. Do not initialize or replace it. If the person wants only advice, stay in chat.
2. **Check what you can actually do.** If you cannot work with files, use the chat guidance below. Otherwise offer to read this public project's files and make a fresh local folder with a plan. Mention where, that the current assistant will build and check it, and that no installation, publication or outside review is included. Wait for agreement. If the person declines, stop that action. Never try a different route around a denial.
3. **Use the requested copy.** A trusted host may already have this exact repository available as a checked, local source. Otherwise, after consent, read only `top8bigh/driftlock-plugin` on `main` at one fixed revision. Use the host's repository tools or an ordinary read-only checkout in a fresh directory, separate from the new project. Never change an existing install, reuse an unconfirmed copy, edit global settings, ask for a password, run a downloaded installer, or send project files to another provider. See [the assistant guide](GUIDE.md) for the exact checks. Never ask the person to handle commands.
4. **Check the copy before using it.** Inspect `Tools/check.py` before running it. If an existing Python 3.10+ is available and allowed, run `python -I -B -S Tools/check.py` at the repository root. Require exit 0 and exactly `DRIFTLOCK CHECK: PASS`. Otherwise use a trusted local hashing facility as described in the guide. A failed, incomplete or declined check stops setup. Say what happened, leave existing work alone and offer ordinary planning. An owner's yes cannot turn a missing check into a pass.
5. **Pick the route yourself.** Codex reads [.agents/skills/start-project/SKILL.md](.agents/skills/start-project/SKILL.md). Claude Code reads [plugins/driftlock/skills/start-project/SKILL.md](plugins/driftlock/skills/start-project/SKILL.md). Another file-aware assistant reads [the portable starter](Portable/START_WITH_AI.md) and [its shared rules](Portable/AIPOS.md). Use the agreed setup permission once. Keep the project outside the source checkout. The [optional local helper](Tools/SETUP.md) is for the assistant.
6. **Show the person one step.** In a few sentences name their folder, propose a visible outcome and say how you will check it. Ask "Shall I build it?" Wait for a separate yes. Reread the project rules and decisions. Do only that step here. Check it without waiting to be asked. Never bypass existing repository gates.
7. **Show proof.** Follow the complete procedure in `AIPOS.md`. Use synthetic examples. Test the real result and a case that must fail. Compare the folder before and after. Keep evidence beside the project. Give the result, limits, short file location, how to open it and where the evidence is. A web page you could not open in a browser is NOT VERIFIED for visual behavior. Never present an untested link as working.

## Chat without file access

Ask the same opening question. Offer a small plan and copyable notes. Say when a file-aware tool or a browser would help. Never claim you installed anything, saved files or ran a check you did not run. Label the person's observations as owner-reported evidence. Without direct proof use NOT VERIFIED. Read [CHAT.txt](CHAT.txt) if available. Never transfer a project or start another provider on the person's behalf.

## Optional tools

The GitHub link is enough to begin with an assistant that can read it. Permanent installation is optional. For a specifically requested Claude Code installation, follow [Claude setup](CLAUDE_SETUP.md) separately. For Codex, this repository includes seven project skills and a plugin manifest. Existing projects can use their own rules without migration. The full [guide](GUIDE.md) explains how to continue later.
