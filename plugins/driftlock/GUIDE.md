# Your first project with DriftLock

This walks through one first task, from an idea to work that is proven done. Most of the time is
Claude working; your part is about half an hour of reading and answering. Install the plugin
first: the README's first lines show how.

## 1. Start the project (5 minutes)

Make an empty folder for your projects (`Projects` in Documents is fine), open Claude Code on it,
and type `/driftlock:start-project` followed by your idea in plain words. For example:

```text
/driftlock:start-project I run a small Saturday running club, about 30 people. I want a simple web
page where members can see this month's routes and which ones are for beginners. No logins. I
don't want to pay for anything.
```

Mention anything already fixed: a budget, a deadline, something you will not do. There is no form
to fill in.

Claude makes a new folder for the project inside the one you opened, writes 15 files into it, and
tells you where it is, what it wrote, the questions only you can answer, and one suggested next
step. A name it chose for the project is only a suggestion; say if you want another.

## 2. Read three files (10 minutes)

- `ROADMAP.md` is the plan. A step marked "AI recommendation - proposed, not approved" is a
  suggestion, not something you agreed to.
- `OPEN_QUESTIONS.md` lists the decisions that are yours, each with options and a recommendation.
- `DECISIONS.md` holds only what you said was fixed. If a guess of Claude's ended up there, say so
  and it will move it.

Answer the open questions in chat, in your own words: "Free hosting is fine, and I'd like to update
the routes myself each month." Claude records each answer.

## 3. Open the project and approve one step

Open Claude Code on the new project folder (the one Claude made, not the one you started in), so
it reads the project's notes. Then say which step to do, for example "go on the first step". One
step at a time keeps each change small enough to check.

## 4. Ask for proof

When Claude says the step is done, say "prove it". That runs `/driftlock:prove-it`: Claude uses the
real thing the way you would (opens the page, runs the command), feeds it one input that must
fail so you know the check can fail, and reports four things: what it tried, PASS or FAIL, what it
did not check, and where the evidence is.

A FAIL is useful news. "Not verified" means exactly that; ask why if it matters to you.

## 5. Get a plain update

Type `/driftlock:owner-update` at the end of a session, or whenever you lose track. It ends with
what you need to do, or with "You do not need to do anything."

## 6. Every later session

Open Claude Code on the project folder and paste prompt 1 from `AGENT_SESSION_PROMPTS.md`. Claude
reads the project's notes, checks them against the real files, and briefs you before it does
anything. The chat is not the memory; the files are.

## 7. Make proof repeatable

Once the project does something you want checked every time (the page builds, the routes show
this month's dates), ask: "build a verification skill for this project". That runs
`/driftlock:new-verify-skill`, which writes a small helper that drives those checks. From then on,
"prove it" uses the helper, so the same checks run every time without you.

## 8. When there is code: a second reviewer (optional)

For a project with a code repository, ask Claude to set up the second reviewer that
`/driftlock:engineering-loop` describes: the Codex CLI, reading only. Claude builds, the reviewer
checks each change and answers GREENLIGHT or HOLD, and you are not the messenger between them. It
needs the Codex CLI installed and signed in.

## What stays with you

- Direction and taste: what to build next, and whether it is good enough.
- Anything that reaches outside the project or cannot be undone: publishing, deploying, spending
  money, deleting real data, sending messages. The project's notes tell Claude to leave these to
  you. If it starts one without asking, stop it and say so.
- Passwords. Sign in yourself; never type a password into the chat.
