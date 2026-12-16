---
id: sk-u5m
title: "go-state.py lists a reported build as unreported while its ticket waits on the owner's answer, and retire refuses a build that ends without a pull request"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 71: unreported skips tickets with an open question, open step or a hold on the owner or an open ticket; retire handles a clean branch at its base SHA without a pull request. 185 tests pass on the merge with main."
---

2026-12-14, sk-oa3: a research build reported with no code change. The coordinator filed the owner's choice (sk-q-29d2348ae9b0e020) and held the ticket --waits-on owner. Two gaps:

- go-state.py keeps listing sk-oa3 under unreported (report exists, no open pull request) on every wake-up, though the report was read and the ticket is held on the owner. Fix: unreported skips a ticket that has a hold waiting on the owner or on an open ticket.
- closeout.py retire sk-oa3 --keep … refused at check_retire: 'no pull requests found for branch'. A build that ends with no diff cannot be retired, so its idle terminal and worktree stay. Fix: when the branch has no commits beyond its base, retire skips the merged-pull-request checks (still removes terminal, worktree and branch, and applies --close or --keep).

Acceptance: tests for both with the fake docket and a scratch repo; real go-state.py run no longer lists a held, reported ticket.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
