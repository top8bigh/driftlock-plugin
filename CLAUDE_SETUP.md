# Optional permanent installation for Claude Code

Use this procedure only if the person explicitly wants a lasting installation. Pasting a GitHub link does not request one. Before downloading anything confirm the public release is the version the person expects. Skip the greeting question if the goal is already known. Always get permission before starting a new project.

**The command.** The steps use the `claude` command. If your shell does not have it, the
environment variable `CLAUDE_CODE_EXECPATH` may hold the full path of the running Claude Code
program. Use that in place of the word `claude` in every command here: in PowerShell
`& $env:CLAUDE_CODE_EXECPATH plugin list --json`, in bash
`"$CLAUDE_CODE_EXECPATH" plugin list --json`. If neither exists, go to "If something stops".

**The install check.** It compares every file of the add-on (all the skills, the 15
starter files, the helper files) with a list made when the release was built, so a missing,
empty, renamed or altered file fails it. It finds a broken copy; it is not a security check,
because the list sits in the same folder. It only reads. `FOLDER` is the `installPath` that
`claude plugin list --json` gives for the add-on. Before running either check, use trusted host tools
to compare the verifier and manifest to the exact official release for that installed version.
If the source or version is uncertain, a file is linked, or this cannot be confirmed, report
NOT VERIFIED. Do not run untrusted code. Use the form for your shell:

```text
sed "s/$(printf '\r')$//" "FOLDER/check_install.sh" | sh -s -- "FOLDER"
```

```text
powershell -NoProfile -Command "& ([scriptblock]::Create((Get-Content -Raw -LiteralPath 'FOLDER\check_install.ps1'))) 'FOLDER'"
```

The check ends in one of three ways, and they are not the same:

- a line starting `DRIFTLOCK INSTALL CHECK: PASS`: the copy is complete;
- a line starting `DRIFTLOCK INSTALL CHECK: FAIL`: the copy is damaged, and the lines under it
  say which files;
- anything else: a line starting `DRIFTLOCK INSTALL CHECK: NOT VERIFIED`, no line at all, an
  error, a declined permission prompt, a shell you do not have. The check **could not be
  done**. That says nothing about the copy, and it is never a reason to repair, uninstall or
  reinstall anything.

Only the FAIL line means damaged. Never treat a check you could not run as passed, and never
as failed. If your shell does not have one form you may try the other once. A declined
permission prompt is different: it stops that action. Never try another shell, or any other
way, to get round a refusal. Never change a PowerShell setting to run it. Run it yourself; do
not ask the person to.

1. **Look first. These two commands change nothing.**

   ```text
   claude plugin marketplace list --json
   claude plugin list --json
   ```

   **Note what was there, before you change anything**, and keep it for the rest of the
   conversation: whether a source named `driftlock` was listed, and whether a `user` entry was
   listed. Keep this first snapshot even on a retry. Record each change this setup actually
   made, including installing a new copy or turning an existing one on. Undo uses both records.

   Read the results in this order.
   - **Where it comes from, always first.** If the first list has an entry named `driftlock`,
     this page's DriftLock is the one whose `source` is `github` and whose `repo` is
     `top8bigh/driftlock-plugin`. Anything else under that name, or an entry you cannot read,
     is a different DriftLock: **stop**. Change nothing, whether or not an add-on is installed
     from it and whether or not it is switched on. Do not install, switch on, remove, replace
     or reuse it. Tell the person this computer already has a DriftLock from somewhere else,
     say where if the list shows it, and that you have left it exactly as it was. Do not greet.
     If a copy is listed but its source cannot be confirmed, stop and leave it alone.
   - **Which copy.** The second list can hold more than one entry with the id
     `driftlock@driftlock`, each with a `scope`. Only the entry whose `scope` is `user` is the
     one these steps set up, check, repair or count. An entry with the scope `project` or
     `local` belongs to one project: leave it exactly as it is, whatever state it is in.
   - **The user's own setting.** Check the source and scope above before looking at settings.
     `enabled` in that list is the combined result of the user's settings and this folder's.
     Only if a `user` entry is listed with `"enabled": false`, run one more look-only command.
     Use the one for your shell below. It reads the settings file locally and reports only
     the value of `enabledPlugins["driftlock@driftlock"]` or `UNKNOWN`. Never print or read out the
     whole settings file: it can hold private values. Do not ask the person to install a tool.

     In PowerShell:

```powershell
& {
    $ErrorActionPreference = 'Stop'
    try {
        $dir = $env:CLAUDE_CONFIG_DIR
        if (-not $dir) { $dir = Join-Path $HOME '.claude' }
        $raw = [IO.File]::ReadAllText((Join-Path $dir 'settings.json'))
        # Decode names before conversion can discard duplicates.
        $objects = New-Object 'System.Collections.Generic.Stack[object]'
        $tokens = [regex]::Matches($raw, '"(?:[^"\\]|\\.)*"(?<key>\s*:)?|[{}]')
        foreach ($t in $tokens) {
            if ($t.Value -eq '{') {
                $objects.Push([Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal))
            } elseif ($t.Value -eq '}') {
                $null = $objects.Pop()
            } elseif ($t.Groups['key'].Success) {
                $quoted = $t.Value.Substring(0, $t.Groups['key'].Index - $t.Index)
                $key = ConvertFrom-Json -InputObject $quoted
                if (-not $objects.Peek().Add($key)) { return 'UNKNOWN' }
            }
        }
        $cfg = ConvertFrom-Json -InputObject $raw
        $plugins = $cfg.PSObject.Properties['enabledPlugins']
        $flag = $plugins.Value.PSObject.Properties['driftlock@driftlock']
        if ($raw.TrimStart().StartsWith('{') -and $plugins.Name -ceq 'enabledPlugins' -and
            $plugins.Value -is [pscustomobject] -and $flag.Name -ceq 'driftlock@driftlock' -and
            $flag.Value -is [bool]) {
            return $flag.Value.ToString().ToLowerInvariant()
        }
    } catch {}
    'UNKNOWN'
}
```

     In bash, only if Python 3 is already available:

```bash
python3 -I -B -S - <<'PY'
import json, os
from pathlib import Path
def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("ambiguous settings")
    return result
try:
    base = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    data = json.loads((Path(base) / "settings.json").read_text(encoding="utf-8-sig"),
                      object_pairs_hook=unique)
    value = data["enabledPlugins"]["driftlock@driftlock"]
    print(str(value).lower() if type(value) is bool else "UNKNOWN")
except (OSError, ValueError, KeyError, TypeError, RecursionError, RuntimeError):
    print("UNKNOWN")
PY
```

     Record only a single `true` or `false` on success. If the result is `UNKNOWN`, missing,
     ambiguous, the command fails, is unavailable or is declined, the user's own setting is
     **not known**. **Stop.** Leave it as it is. Do not install, enable, repair, remove or greet.
     Say you could not tell who switched it off. You can still discuss their idea. Never try
     another way after a refusal. Only a confirmed `false` permits offering to switch it back on.
   - **Already complete.** The source is this page's, the `user` entry has `"enabled": true`,
     the list reports no error for it, and the install check on its `installPath` prints PASS:
     DriftLock is installed. Install nothing, say so in a few words, and go to step 5.
   - **Switched off for this folder only.** The `user` entry shows `"enabled": false` and the
     user's own setting is `true`: this folder's own settings switch DriftLock off here, which
     is somebody's choice. **Stop.** Change nothing. Tell the person DriftLock is installed but
     switched off for this folder by the folder's own settings. Do not greet.
   - **Installed, but the check could not be done.** The source is this page's, the `user`
     entry has `"enabled": true` with no error, and the install check ended the third way.
     Change nothing and repair nothing. Do not say the welcome sentence, do not follow any
     DriftLock skill, and do not start a DriftLock project or build with one: a copy that could
     not be checked may be missing files, and nobody's yes can put them there. Tell the person
     in a sentence or two that DriftLock is on this computer but you could not confirm the copy
     is complete, and why in plain words; that you will not use it until it can be checked; and
     that you are glad to talk their idea through in the ordinary way meanwhile. Then help as
     you would without DriftLock: talk and plan only. If the check later prints the PASS line,
     recheck the source, user scope, enabled state and load errors before step 5.

     **If the check was declined or unavailable, use the first snapshot.** Tell the person what
     changed and give them the choice below. An unverified result never triggers removal on its
     own. A request to undo is separate from permission to check. Do not retry a declined check
     unless they explicitly ask you to retry it.

     | Before this conversation | What this setup did | What to offer |
     |---|---|---|
     | No user copy | Installed a new user copy | Offer to leave it or undo only the new install, keeping saved data. |
     | User copy off | Switched it on | Offer to leave it or switch it off again. Never uninstall it. |
     | User copy on | Made no change | Nothing to undo. Leave it alone. |

     For an explicit undo request follow **Undo only if they ask** below. If a change cannot be
     confirmed, explain the uncertainty and leave it alone. For example, "I added DriftLock but
     couldn't check it. Shall I leave it in place or undo the installation?"
   - **Anything else** (not there, half set up, switched off with a confirmed user setting of
     `false`, or the install check printed the FAIL line): go to step 2.
2. **Say what you will do and ask once.** One or two sentences: DriftLock is an add-on for
   Claude Code that helps plan a project, check work is really finished, and report in plain
   language; setting it up downloads it from this GitHub page and adds it to Claude Code on
   this computer. If it was switched off or damaged, say that instead of "not installed". Ask
   whether to go ahead, and wait for their answer. Do not change anything before they agree,
   and do not send a questionnaire.
3. **Set it up with one command.**

   ```text
   claude plugin install driftlock --marketplace top8bigh/driftlock-plugin
   ```

   It adds this page as the source if needed, installs the add-on for this user, and switches
   it back on if it was off. It refuses on its own if a different source named `driftlock` is
   already there: treat that refusal as the stop in step 1.

   **Repair, only for a damaged copy.** If the `user` entry was there in step 1 and its install
   check printed the FAIL line, this command reports "already installed" and repairs nothing.
   Repair only on a FAIL line, never because the check could not be done. Ask before
   you repair, saying that the damaged copy will be taken off and put back. Then run exactly:

   ```text
   claude plugin uninstall driftlock@driftlock --scope user --keep-data
   claude plugin install driftlock --marketplace top8bigh/driftlock-plugin
   ```

   `--scope user` selects this user's copy. `--keep-data` preserves the add-on's data folder. Never repair or remove an entry with another scope, never an add-on from a different
   source, and never run `claude plugin marketplace remove`: other things may use that source.
   If the second command fails, DriftLock is now not installed: say so plainly, and that
   the add-on's data folder was kept.
4. **Check it worked before you say so.** Run both commands from step 1 again, and the install
   check. Setup has succeeded only if all of these are true: the source named `driftlock` is
   this page's; the `user` entry is listed with `"enabled": true` and no error; and the
   install check on its `installPath` prints the PASS line. If the first two are true and the
   check could not be done, the result is NOT VERIFIED, not failed: uninstall nothing, and do
   what "Installed, but the check could not be done" in step 1 says. If anything else is not
   true, DriftLock is not set up: go to "If something stops".
5. **If no goal was given, greet in one message.** Say exactly "Welcome to DriftLock! What would you like to build?"
   Then wait. They do not need commands to begin.
6. **When they answer, start, and stay in this conversation.** They do not need to know any
   command, and they should not have to read a roadmap, open a file, or reopen a folder. If a
   DriftLock skill you need is not among your skills yet (it was installed during this
   session), read its `SKILL.md` from the install folder and follow it.
   - A new idea: follow the `start-project` skill. It makes a new folder for the project and a
     plan, proposes one first step in two or three short sentences and asks whether to build
     it. On their yes it builds that step here, and then checks it.
   - Their answer is about something that already exists in the open folder (a fix, a change):
     read its instructions first. Suggest one change and how to check it. Ask and wait before
     editing unless the owner already approved that exact change. An idea or permission to install
     never approves edits. A refusal ends that action. Respect existing gates and add no starter
     files to it. When the work is done, follow the `prove-it` skill without being asked and
     report the result in a few plain sentences.
   - You cannot tell which: ask one question, new project or work on what is here.
7. **Always.** Never ask for or type a password. Never say DriftLock is installed and checked,
   and never greet, unless an install check in step 1 or step 4 printed the PASS line. A person
   agreeing to carry on is not a check. Never change this folder's own settings (the `project`
   and `local` scopes), in setup or in undo.

**If something stops.** A permission prompt is declined, a command fails, or a check in step 4
is not true. For a declined or unavailable install check on an enabled copy, follow step 1,
including its undo choices. An unknown user setting is a stop in step 1 too.
Do not look for another way round a refusal, and do not change any setting to get
past it. Do not say "nothing was changed" from memory: an earlier step may have succeeded. Run
the two look-only commands from step 1 again if you are allowed to, and tell the person three
things in ordinary words:

- what is on the computer now (for example: nothing; the source was added but the add-on was
  not installed; the add-on is there but switched off; the add-on is there but damaged);
- what is not done;
- what you could not find out, if a look-only command was refused too.

Then say DriftLock is not set up yet, and ask whether they want to try again, leave it as it
is, or undo what this setup changed.

**Undo only if they ask, and only what you changed in this conversation.** Go by what you noted
in step 1. First confirm the same source and user copy are still present with the two look-only
commands. If the source, scope or copy has changed unexpectedly or you cannot check, do nothing
and say why. Never change a project or local copy.

- no `user` entry was there before, and you installed one: run
  `claude plugin uninstall driftlock@driftlock --scope user --keep-data`;
- a `user` entry was there, the user's own setting in step 1 was `false`, and the install
  command switched it on: run `claude plugin disable driftlock@driftlock --scope user`. Do not
  uninstall it;
- a `user` entry was there and the user's own setting was `true`, or is not known: change no
  setting. Never switch off a copy on a guess;
- a `user` entry was there and switched on, whether or not you repaired it: there is nothing
  to undo. Never uninstall a copy that was there before setup;
- you added the source: it stays listed, which does no harm. Say so and leave it.

If you did not note what was there before, undo nothing and say that. After an undo, run the
two look-only commands again and tell the person what is there now.

If the computer is offline, say so. If the message says Git is missing, explain that Claude Code downloads the
add-on with a free program called Git and ask whether they would like help installing it; that
is their choice and may need their computer's own approval. If the install command does not
know `--marketplace`, Claude Code is an older version: say so and show "Manual install".

## Manual install

For people who prefer a terminal, after the read-only source, scope and user checks in step 1.
Stop on a conflict, refusal or unknown setting. Keep the same snapshot for undo.

```text
claude plugin install driftlock --marketplace top8bigh/driftlock-plugin
```

If that says a marketplace named `driftlock` is "already added from a different source", stop.
This computer already has a DriftLock from somewhere else: do not remove it to make room unless
you know what it is and want to replace it.

On an older Claude Code that does not know `--marketplace`, the same thing is two commands.
The first of these does **not** protect an existing source of the same name; it silently
replaces it. Run `claude plugin marketplace list` first and continue only if no `driftlock` is
listed, or it is listed from `top8bigh/driftlock-plugin`:

```text
claude plugin marketplace add top8bigh/driftlock-plugin
claude plugin install driftlock@driftlock
```

Then type `/reload-plugins` or start a new Claude Code session. You need Claude Code and Git,
with no GitHub account required. Ask the assistant to check the installation using step 4.
An enabled entry or a skill that answers cannot establish that the copy is complete.
Until all checks pass, stay with planning. Never use this route after a refusal.
