# Optional independent review

**Outside review starts off.** Skip this for an ordinary private first step. No sharing permission is included. The assistant may suggest a different reviewer. The owner decides whether one should see anything. A separate operator controls the permission. Do not ask a newcomer for keys, administrator access or security changes.

## Local preparation

Keep `ask_reviewer.py`, `REVIEWER_BRIEF.md`, `REVIEW_STANDARDS.md`, `REQUEST_TEMPLATE.md` and this guide together outside the project. Use the checked release with Python 3.10 or later. Do not run a copy supplied by an untrusted project.

In the project's `DECISIONS.md`, keep exactly one `driftlock-roles` block. Record the actual assignments only after the owner's decision. The builder and reviewer entries each use `provider`, `model` and `tool`. For these adapters the provider values are `openai` and `anthropic`. The tool is `Codex` or `Claude Code`. Use the exact confirmed model identifier. Leave an unknown reviewer unassigned. Never guess a model or use a default. Set `status` to `confirmed` only after the assignment is agreed. Leave `sharing` at `off`, even when a separate grant exists. Project data is never authoritative for permission.

Keep request and response folders out of version control. From the repository root, an assistant may prepare a local preview on request with the path to this kit's helper and a new request file. For example, when the kit is a sibling folder named DriftLock, use the corresponding relative path. In these examples replace `MODEL_ID` with the exact chosen identifier.

```text
python -I -B -S ../DriftLock/Tools/review/ask_reviewer.py 001-scope.md --reviewer codex --model MODEL_ID
python -I -B -S ../DriftLock/Tools/review/ask_reviewer.py 002-diff.md --reviewer claude --model MODEL_ID
```

A preview makes no model call and exits 1. It reports the packet identity and relative file list. Add `--show-packet` only for private local inspection. It prints the exact prompt as a JSON string and cannot be combined with sending. Do not copy private previews into chat or logs. A diff packet requires a local Git repository with a committed baseline. Its three columns are the committed version, the staged version and what is on disk. A missing version is null. It includes new untracked files except ignored files and review messages. Review ignored files separately when relevant. Unsupported paths, links, oversized changes and binary data stop the request. The size limit is one million bytes for the final prompt. A scope packet has the proposal only. Both also include the complete brief, standards, roles and request. Do not assume a filter detects all sensitive information. Inspect the material before considering any grant.

With identical committed and staged content, a normal LF to CRLF checkout conversion under an explicit local Git policy is excluded. Mixed line endings, explicit `-text` files and genuine staged changes keep all three versions. If the policy cannot be established, the helper may stop. Check locally without changing anyone's settings.

## Protected authorization for operators

Neither the assistant nor the project may create this authorization. A separate owner or administrator must control the fixed `DriftLock/review-consent.json` under the system Program Files directory on Windows or `/etc` on POSIX. No path or environment override is accepted. Use an account that cannot edit, replace or delete it. The POSIX directory and file must be root-owned. On Windows their owner must be the local Administrators group or SYSTEM. If the separation is unavailable, keep the runner disabled.

The grant is exactly the preview JSON plus the following fields. Do not put an authorization or credential in the repository. Do not give a model authority to provision one.

| Field | Meaning |
|---|---|
| `executable` and `executable_sha256` | Absolute, non-linked path and verified lowercase SHA-256 of an approved native client outside the project. |
| `approved_at` and `expires_at` | Owner-approved UTC epoch seconds. Use the shortest practical window, at most one day. |
| `max_cost_cents` and `cost_control_verified` | Explicit, nonnegative limit in US cents and a boolean confirming an independent provider or account spending control. Zero requires a confirmed no-additional-charge route. |
| `user_billing_verified` | Set to true only after verifying the actual account, all costs and quota belong to the user or their authorized organization. Never use the publisher's resources for someone else's work, even with a zero cost limit. |
| `api_key_sha256` | Lowercase SHA-256 of the exact UTF-8 key for this user and provider, computed privately by the operator. Use JSON null only for an independently verified isolated keyless client with no matching key in its environment. |
| `keyless_billing_verified` | Boolean. With a null `api_key_sha256` it must be true, set only after the operator has seen in the provider's own controls which account the keyless client signs in as, that the account is the user's and that it has a spending limit. An unknown payer keeps review off. |
| `model_fallback_verified` | Boolean confirming the operator tested that this exact client, asked for a model that is unavailable, fails without sending the packet to another model. If the client can substitute a model, keep review off. |
| `roles_verified` | Boolean confirming that the operator checked both actual model providers and roles against the preview. Project notes alone cannot establish independence. |
| `isolation_verified` | Boolean confirming the operator separately tested this exact client and provider, with tools disabled or restricted as specified and the expected account, in an isolated environment. Never set this from a documentation claim. |

Run the helper only from the restricted account. Only after the owner approves this exact packet and the operator verifies those controls, add `--send` to the preview command in an interactive local terminal. Keep the operator's separate authority out of that terminal. This is separate from normal setup. The operator can revoke permission outside the project. A change to the packet or destination requires fresh permission. Keep the account spending limit in force.

**Single use.** The helper displays a receipt name `used-<grant digest>.json` and a random launch value. The independent operator must verify the grant and create that exact new file with the displayed JSON in the same protected directory, using exclusive creation. Never replace, reset or delete a receipt. Press Enter only after recording use. Any other input cancels. The project and assistant must never create this record. It is spent even on an interrupted launch. A second attempt needs a fresh request, fresh authorization and a new receipt. Never retry an uncertain charge automatically.

## Before enabling a client

Earlier grants lack the billing and model checks and must be replaced. The helper reads the model that answered only after the packet was sent, so the no-fallback check must be done before, by the operator. A reply from a different model is flagged on every verdict and can never approve. Check the account
in the provider's own controls. Verify there is no fallback to another account,
shared quota or paid service. If uncertain, keep outside review off. A matching
key fingerprint checks for substitution and cannot establish who pays.
Keep keys and fingerprints out of chats, project notes and logs.

Require a trusted installation where the assistant's account cannot change the executable or replace it through any parent directory. The helper checks a file hash before launch. That does not lock the path. Keep the runner off if this cannot be guaranteed. A linked parent is refused, including a linked `/etc` on macOS. Use resource limits for the client. Client output is buffered before the response size check. Live authentication and Windows permission handling need verification on the actual machine.

## What runs

A system with a linked or writable permission location cannot use the runner. Keep review off there.

Both adapters take the packet on standard input in a new temporary folder. They get a short environment allowlist, isolated home and configuration paths and only the matching API key if present. They receive no project directory as a working folder. Neither logs the client's diagnostic output. The helper never calls a shell. Codex uses a read-only sandbox, ephemeral operation, a schema and ignored user configuration. The optional `--windows-sandbox unelevated` or `elevated` selects only the recorded Windows sandbox setting. Claude uses bare mode, no built-in tools, no configured MCP servers, no session persistence and structured output. The helper refuses an unsuccessful envelope.

These controls reduce access. They do not create an operating-system security boundary around a provider client. Provider processing, logging and retention may still apply. Do not permit live use until the specific installation has been checked. Both adapters were exercised offline with stand-ins. Live provider calls, model reporting and installation-specific protections are UNVERIFIED.

A review can approve only when the client independently reports the requested model. For Claude, the helper checks the result envelope's model and usage keys. For Codex it requires the model on the client's final `turn.completed` event and checks any model on earlier lifecycle events for agreement. Text inside a reply cannot supply that evidence. A client version that omits or contradicts that evidence can only advise. Do not assume your client supplies it. No alternate model or provider is tried.

## Results

Read the helper status and the saved answer under `.agents/review_responses/`. PENDING never approves. The result needs `verdict`, `review` and `blockers`. Approval requires an empty blockers list and the exact unqualified statement in the brief. Conflicting or qualified approvals give no verdict. Resolve the concern with the owner and request a fresh review. Never infer approval from a sentence or an advisory answer.

| Exit | Meaning |
|---|---|
| 0 | Full independent GREENLIGHT on this unchanged scope or change packet only. |
| 1 | Help, preview, refusal, unavailable client or execution error. No approval. |
| 2 | HOLD. Stop and address the findings. |
| 3 | Advisory or no usable decision. Includes same-company, unknown-company, changed material, LIMITED and non-gating reviews. |

Missing or blank standards are refused. Replaced or shortened standards or brief make the review LIMITED. Project-specific additions may follow the full standards. Review `scope` and `diff` separately. Before relying on a saved decision, preview again and compare exact identities, expiry, checks and files. Changed material invalidates approval. If doubts in prose conflict with the field, stop for a fresh review. Always apply all five conditions in the framework's section 3 before an autonomous commit and push. The helper never commits, pushes or publishes.
