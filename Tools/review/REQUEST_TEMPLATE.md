# Local request

Copy just one box into a new Markdown file under `.agents/review_requests/` in the approved repository. Give it a fresh, simple name such as `001-scope.md`. Replace the instructions with actual, non-sensitive details. The first line is the only request type.

```text
Kind: scope
Give the intended outcome, limits, interface, likely files, owner decisions, failure example and checks. Identify anything off limits.
```

```text
Kind: diff
Give the approved scope, actual changes, exclusions, test results, failure evidence, remaining limits, privacy implications and known risks. Include what the reviewer will need to judge the work.
```

The diff route includes the actual versions of changed files. Use only fictional inputs. A scope approval cannot approve the diff.
