# Optional independent review

**Outside review starts off.** Skip this for an ordinary private first step. No sharing permission is included. The assistant may suggest a different reviewer. The owner decides whether one should see anything. A separate operator controls the permission. Do not ask a newcomer for keys, administrator access or security changes.

## Local preparation

Keep `ask_reviewer.py`, `REVIEWER_BRIEF.md`, `REVIEW_STANDARDS.md`, `REQUEST_TEMPLATE.md` and this guide together outside the project. Use the checked release with Python 3.10 or later. Do not run a copy supplied by an untrusted project.

In the project's `DECISIONS.md`, keep exactly one `driftlock-roles` block. Record the actual assignments only after the owner's decision. The builder and reviewer entries each use `provider`, `model` and `tool`. For these adapters the provider values are `openai` and `anthropic`. The tool is `Codex` or `Claude Code`. Use `unknown` for an unknown model. Set `status` to `confirmed` only after the assignment is agreed. Leave `sharing` at `off`, even when a separate grant exists. Project data is never authoritative for permission.

Keep request and response folders out of version control. From the repository root, an assistant may prepare a local preview on request with the path to this kit's helper and a new request file. For example, when the kit is a sibling folder named DriftLock, use the corresponding relative path.

```text
python -I -B -S ../DriftLock/Tools/review/ask_reviewer.py 001-scope.md --reviewer codex
python -I -B -S ../DriftLock/Tools/review/ask_reviewer.py 002-diff.md --reviewer claude
```

A preview makes no model call and exits 1. It reports the packet identity and the relative file list. A diff packet requires a local Git repository with a committed baseline. Its three columns are the committed version, the staged version and what is on disk. A missing version is null. It includes new untracked files except ignored files and review messages. Review ignored files separately when relevant. Unsupported paths, links, oversized changes and binary data stop the request. The size limit is one million bytes for the final prompt. A scope packet has the proposal only. Both also include the complete brief, standards, roles and request. Do not assume a filter detects all sensitive information. Inspect the material before considering any grant.

## Protected authorization for operators

Neither the assistant nor the project may create this authorization. A separate owner or administrator must control the fixed `DriftLock/review-consent.json` under the system Program Files directory on Windows or `/etc` on POSIX. No path or environment override is accepted. Use an account that cannot edit, replace or delete it. The POSIX directory and file must be root-owned. On Windows their owner must be the local Administrators group or SYSTEM. If the separation is unavailable, keep the runner disabled.

The grant is exactly the preview JSON plus the following fields. Do not put an authorization or credential in the repository. Do not give a model authority to provision one.

| Field | Meaning |
|---|---|
| `executable` and `executable_sha256` | Absolute, non-linked path and verified lowercase SHA-256 of an approved native client outside the project. |
| `approved_at` and `expires_at` | Owner-approved UTC epoch seconds. Use the shortest practical window, at most one day. |
| `max_cost_cents` and `cost_control_verified` | Explicit, nonnegative limit in US cents and a boolean confirming an independent provider or account spending control. Zero requires a confirmed no-additional-charge route. |
| `roles_verified` | Boolean confirming that the operator checked both actual model providers and roles against the preview. Project notes alone cannot establish independence. |
| `isolation_verified` | Boolean confirming the operator separately tested this exact client and provider, with tools disabled or restricted as specified and the expected account, in an isolated environment. Never set this from a documentation claim. |

Only with those controls and explicit owner approval may the assistant add `--send` to that exact preview command. The operator can revoke permission outside the project. A change to the packet or destination requires a fresh authorization. A local file cannot enforce a provider's final bill or revoke bytes already sent. The account-side limit is essential. Never retry an uncertain charged call automatically.

## Before enabling a client

Require a trusted installation where the assistant's account cannot change the executable or replace it through any parent directory. The helper checks a file hash before launch. That does not lock the path. Keep the runner off if this cannot be guaranteed. A linked parent is refused, including a linked `/etc` on macOS. Use resource limits for the client. Claude output is buffered before the response size check. Live authentication and Windows permission handling need verification on the actual machine.

## What runs

A system with a linked or writable permission location cannot use the runner. Keep review off there.

Both adapters take the packet on standard input in a new temporary folder. They get a short environment allowlist, isolated home and configuration paths and only the matching API key if present. They receive no project directory as a working folder. Neither logs the client's diagnostic output. The helper never calls a shell. Codex uses a read-only sandbox, ephemeral operation, a schema and ignored user configuration. The optional `--windows-sandbox unelevated` or `elevated` selects only the recorded Windows sandbox setting. Claude uses bare mode, no built-in tools, no configured MCP servers, no session persistence and structured output. The helper refuses an unsuccessful envelope.

These controls reduce access. They do not create an operating-system security boundary around a provider client. Provider processing, logging and retention may still apply. Do not permit live use until the specific installation has been checked. This build exercises both adapters offline with stand-ins.

## Results

Read the helper's own status and the saved answer under `.agents/review_responses/`. A PENDING file is never an approval. Use a fresh name after a failed attempt. The reviewer's prose is for the owner. Only its exact structured decision field can clear the corresponding review.

| Exit | Meaning |
|---|---|
| 0 | Full independent GREENLIGHT on this unchanged scope or change packet only. |
| 1 | Help, preview, refusal, unavailable client or execution error. No approval. |
| 2 | HOLD. Stop and address the findings. |
| 3 | Advisory or no usable decision. Includes same-company, unknown-company, changed material, LIMITED and non-gating reviews. |

Missing or blank standards are refused. Replaced or shortened standards or brief make the review LIMITED. Project-specific additions may follow the full standards. Review `scope` and `diff` separately. Before relying on a saved decision, preview again and compare exact identities, expiry, checks and files. Changed material invalidates approval. If doubts in prose conflict with the field, stop for a fresh review. Always apply all five conditions in the framework's section 3 before an autonomous commit and push. The helper never commits, pushes or publishes.
