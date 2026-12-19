---
name: start-project
description: "Start a new DriftLock project from a plain-language idea: create a new project folder with the 15 starter files, eight of them written for this project. Use when the owner asks to start, set up or bootstrap a new project the DriftLock way. Never use it on a folder that already holds a project."
---

# Start a project

The starter files are in the `template/` folder next to this page: 15 Markdown files. The
contract for turning them into a project is `template/START_WITH_AI.md`. Read that file in full
before writing anything; it outranks this page on what each file must contain.

`START_WITH_AI.md` was written for a ZIP attached to a chat. Here there is no ZIP: wherever it
says "the archive" or "the starter ZIP", read "the `template/` folder next to this page".

## Steps

1. **Get the idea.** Use what the owner has already said in this conversation. Do not send a
   questionnaire. If there is no idea at all yet, ask for it in one sentence and stop.
2. **Choose where the folder goes.** Use the place the owner named. If they named none, and the
   current folder is a vault or workspace with a `Projects/` folder, use `Projects/<name>/`.
   Otherwise ask where, once. Derive `<name>` as `START_WITH_AI.md` says, and label a name you
   chose as your recommendation.
3. **Refuse to overwrite.** If the folder exists, pick a suffixed name and say so. Never write
   into an existing project, and never edit the `template/` folder.
4. **Copy all 15 files** to the root of the new folder, then replace the eight core files and
   personalise `AGENT_SESSION_PROMPTS.md` exactly as `START_WITH_AI.md` instructs.
5. **Validate before reporting**, as the contract requires: 15 files at the root; no `{{...}}`
   placeholder or template-only comment left in the eight core files; relative links resolve;
   nothing else was added.
6. **Report** the folder's path, what was initialised, the open owner decisions, and one next
   step. Do not begin that step until the owner approves it.

## Where the starter files' wording does not fit

The starter files were written for the ZIP route. When you personalise
`AGENT_SESSION_PROMPTS.md` and write the core files:

- A path written `Projects/{{PROJECT_NAME}}/` means the new folder. Write the real path of the
  folder you created, relative to where the owner works.
- `{{REPO_PATH}}` is the code repository. When there is none yet, write
  `no code repository yet` so the sentence still reads correctly; do not invent a path.
- A description placeholder is filled from the owner's own words.
- A date field is `Not dated` unless the owner gave a date.
- Where a prompt or a reusable file tells the reader to attach or upload the starter ZIP, leave
  the reusable files unchanged, and in `AGENT_SESSION_PROMPTS.md` reword that one instruction to
  point at the new folder instead.

Mention in your report anything else in the starter files that still speaks of a ZIP.

## Rules

- A choice becomes a `DECISIONS.md` entry only when the owner stated it as fixed. Everything
  else is context or goes to `OPEN_QUESTIONS.md`. Never record your own guess as their decision.
- No secrets, customer content or personal data in any file. Use made-up examples.
- This skill creates notes only. It does not create a code repository, register anything, spend
  money, publish or deploy. `REPO_SPINE_STARTER.md` in the new folder describes the code
  repository's files for when the owner asks for that.
- The new project's `PROJECT_OPERATING_FRAMEWORK.md`, `AGENTIC_ENGINEERING_LOOP.md` and
  `CODEX_REVIEWER_BRIEF.md` are short starter versions. The full rulebooks are the skills
  `/driftlock:operating-framework`, `/driftlock:engineering-loop` and `/driftlock:reviewer-brief`.
