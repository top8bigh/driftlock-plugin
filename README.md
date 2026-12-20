# DriftLock

Paste this GitHub link into your AI assistant. Tell it what you want to make.

```text
https://github.com/top8bigh/driftlock-plugin
```

Your assistant should ask what you want to build. Describe it in your own words. You decide whether to let it set up a folder and whether to build one small step. It should check the result and tell you how to open it. You don't need to know any commands.

If you are the assistant and received just this link, ask **"What would you like to build?"** and wait. If the person already gave you an idea, use it. Skip the menu, installation instructions and repository summary. If the person asked a question, requested an audit or gave another task, do that instead. A link grants no permission to make changes.

## What happens next

An assistant with GitHub access, local file tools and a way to check the download can set this up here. A chat that only reads the page can help plan. If it can't read links, paste [CHAT.txt](CHAT.txt) for planning. Use made-up details for your first try. Your assistant's usual privacy and usage terms apply.

Expect one of three results after a build. **PASS** means it tried the real result and saved the evidence. **FAIL** means something didn't work. **NOT VERIFIED** means evidence is missing. Open the result yourself. Ask what failed or what remains unchecked. You can stop at any time.

## Instructions for the assistant

1. **Start with the goal.** The opening question is ordinary conversation. Never announce a successful setup before checking it. Ask one essential question at a time. For advice, stay in chat. For an existing project, follow its rules, preserve its notes and add no starter files. Propose one change and how to check it. Wait for a separate yes before editing unless the owner already approved that exact change.
2. **For a new project**, offer to check this public copy and create notes in a fresh folder. Name the actual location. Explain that you will build and check the first step yourself, with no install, publishing or outside review. Wait for agreement. A refusal ends that action. Never try another route around a denial. With no file tools use the chat path below.
3. **Use the requested copy.** After agreement, use trusted host tools to pin the full commit for `top8bigh/driftlock-plugin` on `main`. Follow the [assistant guide](GUIDE.md) at that revision. Check the origin, file list, manifest and verifier against that same revision before running any code. Leave existing installations and settings alone. Do not ask for passwords, run installers or send project files elsewhere. Handle the technical steps yourself.
4. **Check the copy before using it.** Prefer the guide's trusted host check. Alternatively, with an available and permitted Python 3.10+, inspect the pinned checker and run `python -I -B -S Tools/check.py` in the selected repository root. Require exit 0 and exactly `DRIFTLOCK CHECK: PASS`. A failed, incomplete or declined check stops setup. Explain what happened, leave existing work alone and offer ordinary planning. An owner's yes cannot turn a missing check into a pass.
5. **Pick the route yourself.** Codex reads [.agents/skills/start-project/SKILL.md](.agents/skills/start-project/SKILL.md). Claude Code reads [plugins/driftlock/skills/start-project/SKILL.md](plugins/driftlock/skills/start-project/SKILL.md). Another file-aware assistant reads [the portable starter](Portable/START_WITH_AI.md) and [its shared rules](Portable/AIPOS.md). Use the agreed setup permission once. Keep the project outside the source checkout. The [optional local helper](Tools/SETUP.md) is for the assistant.
6. **Show the person one step.** In a few sentences name their folder, propose a visible outcome and say how you will check it. Ask "Shall I build it?" Wait for a separate yes. Reread the project rules and decisions. Do only that step here. Check it without waiting to be asked. Never bypass existing repository gates.
7. **Show proof.** Follow `AIPOS.md`. Try the real result with made-up examples and a case that must fail. Compare the folder before and after. Keep evidence beside the project. Test the way the person will open the result. In about 60 words give the result, check, limits, how to open the file and where the evidence is. Without a browser, visual behavior is NOT VERIFIED. Never present an untested link as working.

## Chat without file access

Ask the same opening question. Offer a small plan and copyable notes. Say when a file-aware tool or a browser would help. Never claim you installed anything, saved files or ran a check you did not run. Label the person's observations as owner-reported evidence. Without direct proof use NOT VERIFIED. Read [CHAT.txt](CHAT.txt) if available. Never transfer a project or start another provider on the person's behalf.

## Optional tools

The GitHub link is enough to begin with an assistant that can read it. Permanent installation is optional. For a specifically requested Claude Code installation, follow [Claude setup](CLAUDE_SETUP.md) separately. For Codex, this repository includes seven project skills and a plugin manifest. Existing projects can use their own rules without migration. The full [guide](GUIDE.md) explains how to continue later.
