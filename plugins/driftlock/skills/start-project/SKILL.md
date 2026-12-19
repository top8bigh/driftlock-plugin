---
name: start-project
description: "Start a new DriftLock project from a plain-language idea: create a new project folder with the 15 starter files, eight written for this project and one personalised. Use when the owner asks to start, set up or bootstrap a new project the DriftLock way. Never use it on a folder that already holds a project."
---

# Start a project

The starter files are in the `template/` folder next to this page: 15 Markdown files. The
contract for turning them into a project is `template/START_WITH_AI.md`. Read that file in full
before writing anything; it outranks this page on what the eight core files must contain. For
copying, `AGENT_SESSION_PROMPTS.md`, paths and dates, this page wins. Here the starter files are
the `template/` folder and you can write folders, so its "Capability fallback" does not apply;
its "Rules for every route" do.

## Steps

1. **Get the idea.** Use what the owner has already said in this conversation. Do not send a
   questionnaire. If there is no idea at all yet, ask for it in one sentence and stop.
2. **Choose where the folder goes.** Use the place the owner named. Otherwise create it inside
   the folder the owner has open: in its `Projects/` folder if it has one, or directly inside it.
   Ask first only when the open folder is a code repository, a system folder or a temporary
   folder (one that cleanup tools empty), and say why. Derive the name as `START_WITH_AI.md` says,
   and label a name you chose as your recommendation.
3. **Refuse to overwrite.** If the folder exists, pick a suffixed name and say so. Never write
   into an existing project, and never edit the `template/` folder.
4. **Write the files.** Copy the seven files that are not core files to the root of the new
   folder. Then create each of the eight core files from its fenced template in
   `START_WITH_AI.md` (section "Generate These Eight Core Files"), filled in. Do not open or copy
   the same-named files in `template/`; those are older drafts. Personalise
   `AGENT_SESSION_PROMPTS.md` as described below.
5. **Validate before reporting**, with a tool, not by reading:
   - 15 files at the root and nothing else;
   - the literal strings `{{`, `}}` and `<!--` appear in none of the eight core files or
     `AGENT_SESSION_PROMPTS.md` (only `START_WITH_AI.md` and `REPO_SPINE_STARTER.md` keep theirs);
   - the six reusable files are byte-identical to `template/`;
   - no drive letter, home folder or the computer's user name in any of the 15 files;
   - each proposed roadmap step ends, on one line, with the exact label the contract requires,
     and every open question has `Status: OPEN - awaiting owner.`;
   - relative links resolve.
6. **Report** in plain words for someone who does not code: the folder's full path, what was
   written, the questions only the owner can answer, and one next step, phrased to start in the
   new folder: "When you're ready, open <folder> in Claude Code and say go on <step>." Do not
   begin that step in this session.

## Filling in the placeholders

When you personalise `AGENT_SESSION_PROMPTS.md` and write the core files:

- `{{PROJECT_NAME}}` is a readable title, such as "Running Club Routes". The folder name is
  made from it, such as `Running-Club-Routes`; use the folder name only in paths.
- If you chose the project name, say so in one sentence in the `CLAUDE.md` purpose and add a
  "Project name" question to `OPEN_QUESTIONS.md`.
- The project location in `CLAUDE.md` and `ROADMAP.md` is written `This folder
  (Running-Club-Routes)`, with the real folder name. Never write an absolute path into a file: it
  contains the computer's user name. The chat report gives the full path.
- Prompt 0 in `AGENT_SESSION_PROMPTS.md` has now been used. Replace its whole section with
  `## 0. Start the project - done` and one line: `This folder was set up from the owner's
  description; see AGENTS.md.` Replace the intro bullet about prompt 0 with
  `- Prompt 0 set up this folder; it is done.`
- A date field is `Not dated` unless the owner gave a date.

## Rules

- A choice becomes a `DECISIONS.md` entry only when the owner stated it as fixed. A firm
  statement of what must or must not happen ("No logins", "I don't want to pay for anything") is
  fixed; a wish or a description ("I want a simple page") is context. Everything else goes to
  `OPEN_QUESTIONS.md`. Never record your own guess as their decision. A fixed rule lives in
  `DECISIONS.md` only; do not repeat it in `SOUL.md` or `REVIEW_NOTES.md`.
- No secrets, customer content or personal data in any file. Use made-up examples.
- This skill creates notes only. It does not create a code repository, register anything, spend
  money, publish or deploy. `REPO_SPINE_STARTER.md` in the new folder describes the code
  repository's files for when the owner asks for that.
- The new project's `PROJECT_OPERATING_FRAMEWORK.md`, `AGENTIC_ENGINEERING_LOOP.md` and
  `CODEX_REVIEWER_BRIEF.md` are short starter versions. The full rulebooks are the skills
  `/driftlock:operating-framework`, `/driftlock:engineering-loop` and `/driftlock:reviewer-brief`.
