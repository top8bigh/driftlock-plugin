# DriftLock

Paste this link into Claude or ChatGPT.

```text
https://github.com/top8bigh/driftlock-plugin
```

If the chat can read this page, it should ask what you want to build. Describe your idea in your own words. You don't need commands or an installation.

## For the assistant

If the person sent only the DriftLock link or this starter, ask "What would you like to build?" and wait. If they gave a goal, use it. If they asked a question, requested an audit or gave another task, follow that request instead. A link grants no permission to change anything.

In Claude or ChatGPT, once you have the goal, offer one small result and say how to check it. Ask one essential question at a time. Skip the menu and installation. Use made-up examples. Never switch providers or send work elsewhere on your own.

Without access to the person's project folder, stay in this chat. Ask "Shall I draft it here?" and wait unless they already requested that exact draft. Show the approved draft right here. Explain what to try and what remains NOT VERIFIED. Label their observations as owner-reported evidence. Only report installation, saved files or tests you actually verified.

A refusal ends that action. After a refused or failed setup, offer planning only. Never try another route around a refusal.

## What happens next

A chat can show a draft here. An assistant with access to your project can offer to set up a folder, then ask separately before building and checking one small step. You can say no.

If the chat cannot read links, copy the text of [the chat starter](CHAT.txt) into the same chat. Use made-up details. Your assistant's privacy and usage terms apply.

After a build, **PASS** means it tried the real result and saved proof. **FAIL** means a check failed. **NOT VERIFIED** means proof is missing. The report should show how to open the result.

## Working in a project folder

1. **Start with the goal.** The opening question is ordinary conversation. Never announce a successful setup before checking it. Ask one essential question at a time. For advice, stay in chat. For an existing project, follow its rules, preserve its notes and add no starter files. Propose one change and how to check it. Wait for a separate yes before editing unless the owner already approved that exact change.
2. **For a new project on this device**, offer to check this public copy and create notes in a fresh folder. Name the actual location. Explain that you will build and check the first step yourself, with no install, publishing or outside review. Wait for agreement. A refusal ends that action. Never try another route around a denial. A temporary chat attachment does not establish access to the person's project.
3. **Use the requested copy.** After agreement, use trusted host tools to pin the full commit for `top8bigh/driftlock-plugin` on `main`. Follow the [assistant guide](GUIDE.md) at that revision. Check the origin, file list, manifest and verifier against that same revision before running any code. Leave existing installations and settings alone. Do not ask for passwords, run installers or send project files elsewhere. Handle the technical steps yourself.
4. **Check the copy before using it.** Prefer the guide's trusted host check. Alternatively, with an available and permitted Python 3.10+, inspect the pinned checker and run `python -I -B -S Tools/check.py` in the selected repository root. Require exit 0 and exactly `DRIFTLOCK CHECK: PASS`. A failed, incomplete or declined check stops setup. Explain what happened, leave existing work alone and offer ordinary planning. An owner's yes cannot turn a missing check into a pass.
5. **Pick the route yourself.** Codex reads [.agents/skills/start-project/SKILL.md](.agents/skills/start-project/SKILL.md). Claude Code reads [plugins/driftlock/skills/start-project/SKILL.md](plugins/driftlock/skills/start-project/SKILL.md). Another file-aware assistant reads [the portable starter](Portable/START_WITH_AI.md) and [its shared rules](Portable/AIPOS.md). Use the agreed setup permission once. Keep the project outside the source checkout. The [optional local helper](Tools/SETUP.md) is for the assistant.
6. **Show the person one step.** In a few sentences name their folder, propose a visible outcome and say how you will check it. Ask "Shall I build it?" Wait for a separate yes. Reread the project rules and decisions. Do only that step here. Check it without waiting to be asked. Never bypass existing repository gates.
7. **Show proof.** Follow `AIPOS.md`. Try the real result with made-up examples and a case that must fail. Compare the folder before and after. Keep evidence beside the project. Test the way the person will open the result. In about 60 words give the result, check, limits, how to open the file and where the evidence is. Without a browser, visual behavior is NOT VERIFIED. Never present an untested link as working.

## Optional tools

The first conversation does not require Claude Code or Codex. For a requested Claude Code installation follow [Claude setup](CLAUDE_SETUP.md). Codex can read the seven project skills. The [guide](GUIDE.md) explains how to continue later in the original project.
