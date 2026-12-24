---
id: sk-j54
title: "Publish fails after its gates when the owner ask lock is briefly busy"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 183: owner ask lock waits 60s; publish reruns already skip gates recorded at an unchanged head."
kind: break_fix
---

## For you
Publishing a build no longer fails at its last step because another coordinator command briefly held the lock for asking you. Today publish can run ten minutes of checks, push, and then fail to open the pull request.

## Why now
2026-12-18: `closeout.py publish sk-nz8` passed check_publish, merge, documents, gates and push. It then failed at `pull_request` with "owner ask lock busy after 2s; retry", because `launch.py start sk-flt` was holding the same lock in the main checkout. Rerunning publish repeats the gates. `ask.py`'s `ask_lock()` waits only 2 seconds (`repo_lock('dispatch-ask.lock', 'owner ask', 2)`), while the main checkout lock waits 5.

## Touches
- `skills/dispatch/scripts/ask.py` `ask_lock()`: wait long enough for another coordinator command's ask section (for example 60 seconds), and keep printing "waiting for owner ask lock".
- `closeout.py publish`: if the lock still can't be had, leave the pushed head as it is, and make a rerun skip the gates already recorded at that head.
- Tests in `test_ask.py` / `test_closeout.py`: a lock held briefly by another process is waited for, not failed.

## Leaves alone
What the lock protects. Docket's own locks.

## How to check
With fakes: hold `dispatch-ask.lock` for 3 seconds in another process while publish reaches `pull_request`. Publish waits and opens the PR.

## Risk or cost
Low. A longer wait only delays a command that would otherwise fail.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
