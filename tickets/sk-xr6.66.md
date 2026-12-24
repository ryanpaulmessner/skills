---
id: sk-xr6.66
title: "Publish says when GitHub's rate limit resets instead of failing raw at the pull request step"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: sk-xr6.55
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 313: rate-limit refusals print the wait and the command to rerun"
stage: "end"
---

## For you

When GitHub's rate limit is used up, `closeout.py publish` should say when it resets and what to rerun, instead of failing at its last step with a raw `gh` error. Today a coordinator retried straight away and spent another call for the same failure.

**What happened**

2026-12-21, sk-xr6.55. Publish merged main, wrote documents, passed gates and pushed, then failed at `pull_request`:

```
failed at pull_request fix/sk-xr6.55-reviewed-not-unreported: Command '('gh', 'pr', 'list', '--head', …)' returned non-zero exit status 1.
GraphQL: API rate limit already exceeded for user ID …
completed: check_publish, merge, documents, gates, push
remaining: pull_request
```

- The message does not say when the limit resets. `gh api rate_limit` at that moment reported 3,556 GraphQL calls remaining with a reset at 20:46Z, while `gh pr list` was still refused, so the reading a coordinator would check first was misleading.
- The limit is one 5,000 an hour budget shared by every coordinator, build and tool on the account. Several publishes, `approved` checks and `docket pull` reads ran in the same hour.
- The coordinator reran publish at once (second failure, same line), then waited for the reset by hand.

**Wanted**

- On a rate-limit refusal from any `gh` call in `publish`, `approved`, `retire` or `sync-main.py`, print one line: the limit is used up, the reset time (from the response or `gh api rate_limit`), and the exact command to rerun after it. Exit with the same failure code; do not retry in a loop.
- `closeout.md` says: on this line, wait for the reset; do not rerun before it.
- Out of scope: reducing how many calls dispatch makes, and any shared budget between coordinators (report what you find as a follow-up).

## How to check

- A test with a fake `gh` that fails with `API rate limit already exceeded` and a `rate_limit` reply: publish prints the reset time and the rerun command, and makes no second `pr list` call.
- A fake `gh` failing for another reason prints what it prints today.
- The five dispatch gates pass.

## Visual change

No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: second case at 21:06Z. docket pull show for PR 309 returned reason 'unavailable' and gh refused GraphQL ('API rate limit already exceeded') while gh api rate_limit reported graphql remaining 4250, reset 21:46Z. So the refusal is not the hourly primary budget the rate_limit reading shows (likely GitHub's secondary limit); the reset time to print must come from the refusal, not from rate_limit.
