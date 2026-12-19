# Setting up DriftLock for a friend or family member

This page is for the person helping. Sit with them (or share a screen) and work through it top
to bottom. It takes about 20 minutes the first time. Nothing here needs coding knowledge.

Honest status: the two `claude plugin` commands in Part 3 have been run on Windows. The rest of
this page has not yet been followed start to finish with a second person, and nothing here has
been tried on macOS. If a step does not behave as written, stop and note what you saw; do not
guess.

## What they will end up with

Claude Code with the DriftLock plugin switched on. In any folder they open, Claude can then:

- turn a plain-language idea into a project folder with a roadmap and first steps
  (`/driftlock:start-project`);
- prove a piece of work is finished before saying so (`/driftlock:prove-it`);
- report where things stand in plain language (`/driftlock:owner-update`).

It adds skills only. It does not give them anyone else's projects, and it installs no service.

## Before you start: cost

Claude Code needs a paid Claude plan on their own account. Check the current plans with them at
claude.com before you begin, so the price is not a surprise.

## What they need

- A computer running Windows or macOS.
- Their own Claude account on a plan that includes Claude Code.

They do not need a GitHub account: the plugin is public.

Never share your own Claude sign-in with them, and never type their password for them. Each
person signs in to their own account.

## Part 1: install Claude Code (5 minutes, on their computer)

1. Download the Claude desktop app from `https://claude.ai/download` and install it.
2. Open it and sign in with their Claude account.
3. Open the **Code** tab and choose any folder to work in. A new empty folder named
   `My First Project` in Documents is fine.
   Expected: a message box where they can type to Claude.
4. Install the `claude` command, which Part 3 uses. Follow the install instructions at
   `https://code.claude.com/docs` for their computer, then open a new terminal and run
   `claude --version`.
   Expected: a version number.

## Part 2: make sure Git is there (2 minutes)

Claude Code fetches the plugin with Git.

1. In a terminal run `git --version`.
   Expected: a version number. If the command is not found, ask Claude in the message box:
   `Tell me how to install Git on this computer.` Follow what it says, open a new terminal and
   try again.

## Part 3: install the plugin (2 minutes)

In a terminal:

1. Run `claude plugin marketplace add top8bigh/driftlock-plugin`
   Expected: a line saying the marketplace `driftlock` was added.
2. Run `claude plugin install driftlock@driftlock`
   Expected: a line saying the plugin was installed, at user scope, so it works in every folder.
3. Back in the desktop app's Code tab, start a new session and type `/driftlock:owner-update`
   Expected: Claude replies with a short status update in plain language. That is the pass.

## Part 4: their first project (10 minutes)

1. Type `/driftlock:start-project` and describe the idea in two or three plain sentences, for
   example: "A simple page where our running club can see this month's routes."
2. Claude makes a new project folder and lists the questions only they can answer.
   Expected: a folder with 15 files, including `ROADMAP.md` with the first few steps written
   for their idea.
3. Open `ROADMAP.md` together and read the first step aloud. If it does not match what they
   meant, tell Claude so in plain words and let it correct the file.

Tell them the one habit that matters: when Claude says something is done, ask it to
"prove it". That runs `/driftlock:prove-it`. For the steps after that, `GUIDE.md` in this folder
walks through a whole first project.

## If something goes wrong

| What you see | What to do |
|---|---|
| Part 3 step 1 fails | Check the spelling of `top8bigh/driftlock-plugin`, that the computer is online, and that Part 2 gave a Git version. |
| `/driftlock:owner-update` is "unknown" | Run `claude plugin list` in a terminal and check that `driftlock` is listed and enabled. Then start a new session. |
| `claude` is "not recognized" | Part 1 step 4 did not finish, or the terminal was opened before it did. Open a new terminal. |
| Claude asks for a password | Stop. Nobody types a password into Claude. They sign in on the website or in the app themselves. |

## Keeping it up to date

Updates do not arrive on their own. When there is a new version, they run
`claude plugin marketplace update driftlock` in a terminal, then `claude plugin update
driftlock@driftlock`, and start a new session.

## Removing it

Run `claude plugin uninstall driftlock@driftlock`, then `claude plugin marketplace remove
driftlock`. Project folders it helped create are ordinary files and stay as they are.

## Not covered here

- Linux, and Claude Code in a terminal without the desktop app: the plugin commands are the
  same, but this page was not tried there.
