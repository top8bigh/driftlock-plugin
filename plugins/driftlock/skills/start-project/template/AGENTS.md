# DriftLock Project Agent Instructions

This is the tool-neutral agent entrypoint for the project folder.

## Bootstrap state

If the project files still contain `{{PLACEHOLDERS}}`, do not treat them as established project
facts. Read [START_WITH_AI.md](START_WITH_AI.md) and use the owner's current plain-English project
description to create a separate working folder, initialize the eight core project files named
there, and personalize `AGENT_SESSION_PROMPTS.md`. Never overwrite the uploaded clean master.

## Normal state

After initialization, [CLAUDE.md](CLAUDE.md) is the canonical project-specific operating contract
for every AI assistant, regardless of vendor. Read it first, then follow its inheritance order.
Read [AIPOS.md](AIPOS.md) for the portable operating loop and file-update contract.

Keep `AGENTS.md` as a concise compatibility entrypoint. Put project detail in `CLAUDE.md` and the
durable memory files instead of duplicating it here.
