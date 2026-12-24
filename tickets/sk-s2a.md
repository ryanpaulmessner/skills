---
id: sk-s2a
title: "Issue chat: a chat session about one ticket, started from the window"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-17
close_reason: "Merged in PR 151 (owner merged 2026-12-17T15:11:49Z at head 9910229, merge 5a0d6ba): issue chat via coordinator-start --issue"
---

## For you
"Chat about this" on a ticket in the docket window opens a chat session about that one ticket, in the right repo and machine. Pressing it again focuses the same chat. The chat can add notes and questions to its ticket and file follow-up tickets in your words. It never launches or steers builds. It ends when the ticket closes.

## Why now
Requested by the docket coordinator on 2026-12-17 for docket-tn7 ("Chat about this"). Input: docket's builds/docket-tn7/report.md, section "Skills ticket input and remaining work". Do not build before the owner picks the window placement (docket question docket-q-8ea5a646d4819f57); the far-machine route needs docket-qe3 (skills side is sk-dt7, merged).

## Touches
- `coordinator-start` (or a sibling launcher): a role `issue-chat` with labels `role=issue-chat` and `ticket=<id>`, distinct from `owner-chat` and `coordinator`; launched in the repo's space on the right machine; headless JSON reply like `--pair --headless --json`; one per repo and ticket (a second call focuses or returns the live one, also for repeated presses under the launcher lock).
- A first brief built from that ticket's records only: the ticket, its notes, linked questions, steps, pull requests and build documents.
- The chat's rules (a section in `chat.md` or its own file): may add notes and questions to its ticket and file new tickets with the owner's quote (`--owner-request`); no launches, build steering, interruptions, holds or coordinator writes.
- Retirement: `closeout.py retire` (or the sweep it already does for `scratch=1`) ends the ticket's issue chat when the ticket closes.
- Every reader that treats a live `ticket=<id>` terminal as a build (go-state.py, launch.py's `available`, retire's terminal sweep, orient, and docket's own "claimed, nothing running") must not count an issue chat as a build. Check each one.

## Leaves alone
Docket's window and button (docket-tn7); the dotfiles guards, except a report if the chat's write rules need enforcing there.

## How to check
With fakes: the window's call starts one issue chat labelled `role=issue-chat` and `ticket=<id>` in the repo's space and prints its address; a second call starts nothing and returns it; a live issue chat does not make go-state or launch treat the ticket as building; closing the ticket through retire ends the chat; the first brief names only that ticket's records.

## Risk or cost
Medium. The `ticket=` label is how dispatch recognises builds today, so the main risk is an issue chat being taken for a build (or removed as one).

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
- 2026-12-16 user: Docket side: docket-tn7 (building) makes Terminal::build exclude role=issue-chat like scratch=1 (capacity, stale claims, ready pickup, stalled board). Do not merge sk-s2a for use before docket-tn7 is merged and installed; the docket coordinator will tell us.
- 2026-12-17 user: [instruction da69f01e446e] Owner merged PR #151 manually: merged 2026-12-17T15:11:49Z at head 9910229, merge commit 5a0d6ba (GitHub REST). Cancel the 15:28 UTC merge attempt. Do the sk-s2a close-out (verify, retire t2dn, close) and tell t1fx that sk-s2a has merged, as docket-tn7 asked.
- 2026-12-17 user: [instruction da69f01e446e acting] 15:28 merge check stopped; merge verified by REST (merged, 5a0d6ba, head 9910229); t1fx told; retire queued after GitHub GraphQL reset 15:27 UTC
- 2026-12-17 user: [instruction da69f01e446e done] PR 151 merge verified (5a0d6ba); t1fx told 15:13Z; retired: ticket closed, t2dn and its scratch terminals, worktree and branch removed
