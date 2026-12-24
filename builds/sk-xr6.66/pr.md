## Summary

When GitHub refuses a request because a rate limit is used up, `closeout.py` now says so in one line: which limit, how long to wait if GitHub said, and the exact command to rerun. Before, publish failed at its last step with a raw `gh` traceback, and on 2026-12-21 the coordinator reran straight away into the same refusal three times.

```diff
 closeout.py   any gh call through output() or submit()
-  failed at pull_request …: Command '('gh', 'pr', 'list', …)' returned non-zero exit status 1.
-  GraphQL: API rate limit already exceeded for user ID N.
+  GitHub GraphQL API rate limit exceeded; wait a few minutes; GitHub did not say when.
+  Then rerun: python3 skills/dispatch/scripts/closeout.py publish sk-… --title … --gate …
 closeout.md
+  GitHub rate limit: wait until the time shown (or a few minutes), then run the printed command.
```

- A wait time is printed only when the refusal itself gives one (`Retry-After`, an exhausted `X-RateLimit-Reset`, or a reset time in the error text). The refusals seen today give none, so they print the "did not say when" form.
- It never reads `gh api rate_limit`, which reported thousands of calls left during today's refusals.
- No retry, sleep or extra API call. The exit code is unchanged, and every other `gh` error prints exactly what it did before.

## Evidence

Nothing to try by hand: it shows only when GitHub refuses.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_publish_reports_graphql_rate_limit_without_retrying` failed: publish printed the raw GraphQL error.

  **After:** that test and four more pass. They cover the exact refusal seen today with a single `gh pr list` call, the secondary and primary limits, a reset time stated in the error text, and an unrelated 403 printed as before. Pull request creation and `approved --pull` keep exit codes 1 and 2.

Not verified: a real refusal carrying headers; no limit was triggered on purpose.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Only the failure message changes, on every `gh` call in close-out.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
