# When a project needs a code repository

No repository, external reviewer or extra installation is required to make a local first example. Do not create a repository automatically.

When the owner chooses repository work, confirm the working folder, remote, protected branches, review process, tests and production status with them. Preserve existing instructions and hooks. Read `PROJECT_OPERATING_FRAMEWORK.md`, `AGENTIC_ENGINEERING_LOOP.md` and `REVIEWER_BRIEF.md`. Store the role record in `DECISIONS.md`. Any existing workflow page should point to it.

For gated work, first review the proposed scope. A different provider must review the actual changes again before commit. Record a baseline and the tests that must stay green. Keep one writer. Unexpected concurrent changes mean pause and reconcile. Stop on missing permissions, missing evidence or a conflicting review.

The full kit contains an optional `Tools/review` helper. It stays out of the starter's 15 files. The helper's guide describes the separate, owner-controlled permission and what a request contains. A copy of a permission inside the project cannot enable it. If no authorized reviewer is available, do not send anything or clear a gate.

An approval never authorizes publishing. Apply all five conditions in section 3 of the framework to the exact result before any autonomous commit or push. Production changes and owner-only actions need their own explicit clearance.
