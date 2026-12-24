---
id: sk-b48
title: "Retire removes the scratch sessions a build started"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 137 merged: retire sweeps finished scratch sessions for all covered tickets after the build, names and keeps live independent ones, and no longer fails on an unreadable listing. The base already removed finished children; the ticket premise was mostly wrong. 386 tests pass."
---

## For you
After a build that ran test sessions, I no longer remove its leftover terminals by hand. Four builds on 2026-12-16 (sk-4wr.8, sk-w2t, sk-hgk, sk-vlh) each left 5 to 15 finished scratch sessions and listed their addresses in the report for me to remove one by one; sk-4wr.3 left three.

`closeout.py retire` removes finished terminals labelled both `scratch=1` and `ticket=<id>` for the tickets it retires, after the build terminal itself. A live one is reported and left alone. The brief template already tells builds to use those two labels.

## How to check
A scratch retire with two finished terminals labelled `scratch=1` and `ticket=x-1`, one live one with the same labels and one finished terminal labelled only `ticket=x-2`: the two are removed, the live one is named and kept, the other is untouched.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
