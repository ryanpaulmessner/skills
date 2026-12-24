---
id: sk-xr6.42
title: "approved --pull on a recorded build's PR logs no approval stage row"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-21
close_reason: "Merged in PR 290 at ccb44ff: approved --pull on a recorded build PR logs the pinned merge-approval -> integrate row and typed receipt; all nine gates passed at the published head."
stage: "end"
---

## For you
Whichever form of approved the coordinator runs for a build's PR, the loop records the approval at the PR head. Foreman's watcher can then check it, and typed merges keep their receipt for the retire notice.

## Why now
2026-12-20, sk-dok, foreman's first disagreement. The coordinator merged six builds' PRs with 'closeout.py approved --pull <url>'. That form checks docket's Approve and prints the pinned merge, but writes no merge-approval -> integrate stage row and no typed-verdict receipt; only 'approved <ticket>' does (closeout.py approved, around lines 1276-1300). retire then wrote a catch-up row with no head, and the watcher, with no approved head, disagreed. closeout.md says solo builds run 'approved <ticket>'; the coordinator, me, used --pull out of habit, and nothing stopped it.

## Touches
skills/dispatch/scripts/closeout.py approved --pull: when the URL is the open PR of a recorded build in this checkout (its branch matches a loop record), either log the same stage row and receipt as the ticket form, or refuse with the exact 'approved <ticket>' command. Pick one and justify it. --pull stays for PRs with no build record (records-only PRs from queue skips). closeout.md: say which form to run when.

## Leaves alone
require_approval and the merge guard.

## How to check
A CLI test with real git and fake gh and docket: approved --pull on a recorded build's PR yields the approval stage row with 'URL at head' evidence, or the refusal naming the ticket command. --pull on a PR without a build is unchanged. verify-merge-approval check and mutants pass; so does the stage-log check.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: claimed by hand; launch.py start skipped the claim because the pickup read 'granted' (the gap sk-xr6.44 fixes).
