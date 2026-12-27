# Optional setup helper

The assistant performs setup. Do not ask a person to type these commands. The manual route in `START_WITH_AI.md` uses the same templates when a suitable Python is unavailable. Never try another route around a refusal.

Wait for the owner's setup agreement and require a verified source. Recheck all templates immediately before copying. The helper uses the existing `Projects` directory if present. Confirm that exact parent with the person first. Choose an ordinary working folder outside the release and any existing project. Stop if the location becomes unsuitable or changes. Do not use a system folder.

After checking the helper, run the repository's `Tools/create_project.py` with `python -I -B -S` and its full script path with one JSON object as UTF-8 standard input. A standalone native skill carries the same program as `create_project.py` beside its `SKILL.md`. Use the copy that belongs to the route you are following. Use a trusted interpreter and pass the data as input, never as shell code. No installation is required. Here is an example for a fictional idea.

```json
{"consent":"setup","name":"Club tickets","goal":"Add two ticket counts offline.","step":"Make one page that adds two nonnegative whole numbers.","check":"Confirm 2 and 3 give 5 and a negative number is rejected.","tool":"current assistant","provider":"unknown","model":"unknown","decisions":"Keep it offline.","questions":"Should totals be saved?"}
```

Replace the example with the person's own intended goal. Use short, single-line, non-sensitive descriptions. The fields `model`, `date` (YYYY-MM-DD), `preference`, `decisions` and `questions` are optional. Record only facts the owner supplied. Use `unknown` for unknown identity. A model's provider may differ from the tool vendor. The consent field is a record of an actual agreement, never a substitute for it.

Require exit 0, 15 files and the state `awaiting build consent`. The count is for setup; the build adds its own files later. The helper may change the name, for example a hyphen for each space. Verify the actual folder and all 15 notes. Treat the returned name as relative to the selected parent. Tell the person the chosen name, the first step and how it will be checked. Wait for their separate yes. If the helper stops, inspect what happened, avoid overwrites, and do not report a partial project as complete. Never launch external review as part of setup.

An optional `later` field lists one to five further steps the goal needs after the first, in order, as a JSON list of short single-line strings, for example `"later":["Show a family total.","Add a reset button."]`. They are recorded as proposals, never as approved work. Leave it out when the first step completes the goal.
