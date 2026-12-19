# Review Notes

> Recurring reviewer findings + standing risks to re-check on every relevant change. This is the
> "we keep almost tripping on this" list. When a one-off stops being a one-off, promote it into a
> test or a [DECISIONS.md](DECISIONS.md) entry.

## Standing risks (check these on every relevant change)
<!-- House defaults. Keep the ones that apply; add project-specific rows. -->
- Scoping derives the tenant/user id from the SESSION, never a request arg (a forged id can't widen scope).
- Fail closed: a missing/unreadable value denies or floors, never grants or goes unlimited.
- Auth/permission/limit guards each carry a MUTATION proof (delete the line -> a test goes red); no false-greens.
- User-facing claims (output confidence, trust/legal copy) are reconciled against the code before shipping.
- Error/refusal messages don't leak existence or internals (one generic message across distinct failures).
- No secrets/PII in fixtures, logs, commits, or notes; output never overclaims confidence.
- An output/report surface change runs the non-regression golden guard + an owner live-smoke.
- External-service enablement checks exact final values, not intent: env vars, base URLs, custom
  domains, DNS/provider records, sender identity, and provider logs. A screenshot can contain the
  bug; read it like evidence, not decoration.
- Public/externally reachable entrypoints need explicit abuse guardrails before they are widened:
  verification, dedupe/canonicalization, rate/resource limits, auditability, and a rollback path.

## Recurring findings
<!-- When a one-off stops being a one-off, promote it to a test or a DECISIONS entry. -->
- {{date}} - {{finding}} -> {{how it is now prevented (test / rule / decision).}}
