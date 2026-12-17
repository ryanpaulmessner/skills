---
id: sk-mt0
title: "go-state and dispatch understand docket's new pickup 'needs_design' (before docket-2jf is installed)"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 88 at head 52781b9: go-state accepts pickup needs_design (pending accounted; missing, incomplete, not_approved listed as work); dispatch Go queue bullet. 217 tests; fresh sessions 0 of 5 before, 5 of 5 after. A real needs_design row has not been seen yet (needs the owner's Go in a real repo)."
---

## For you
When a Go-marked ticket is labelled design and has no approved design yet, docket will say so in the Go queue. The coordinator's board check must understand that instead of failing, and the dispatch skill must say what a coordinator does for each case.

## Why now
Docket coordinator t1fx, 2026-12-14: docket-2jf (design dispatch, not merged yet) adds to 'docket ready --go --json' rows {"pickup":"needs_design","why":"missing"|"incomplete"|"pending"|"not_approved"}. Today go-state.py exits 1 with 'unknown pickup for <id>: needs_design', which makes every wake-up's board read fail (unknown state) in any repo with such a ticket. Plain 'docket ready' will omit such tickets. t1fx will warn before merging.

## Touches
- skills/dispatch/scripts/go-state.py: accept needs_design in PICKUPS; 'pending' (the owner has the design question) is accounted, no work; 'missing', 'incomplete' and 'not_approved' are work for the coordinator, reported with the ticket id and the why
- skills/dispatch/scripts/test_go_state.py
- skills/dispatch/SKILL.md Go queue (within the 9,800-byte cap) and launch.md: for missing or incomplete, run the design pass and file the kind-design question per to-tickets; for not_approved, read the owner's answer and re-propose with --supersedes; for pending, nothing (the question is the ask, no hold)
- ~/.claude/hooks/stalled-go.py belongs to dotfiles: check whether it lists pickups; if so tell t16s, do not edit it

## Leaves alone
launch.py (already refuses without an approved design). Docket. The meaning of every existing pickup value.

## How to check
- Tests, failing first: a queue row with needs_design/pending gives exit 4 or 0 with no error and no attention entry; missing, incomplete and not_approved appear in a new 'needs_design' list with their why and make the board 'work'; an unknown why is refused as unknown state.
- Against a docket build with docket-2jf in a scratch store (ask t1fx for the binary): go-state.py reads a real needs_design row.
- unittest discover, scripts/check.py; dispatch SKILL.md byte count stated.

## Risk or cost
Must merge before docket-2jf is installed. Merged early it is harmless: today's docket never emits the value.

## Visual change
No

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: t1fx 2026-12-14: docket-2jf's install is held until skills says sk-mt0 is merged; a binary of its build will be sent for the scratch check. 'docket stalled --json' gains NO new value: a design ticket with its question open is accounted by the existing question kind; 'missing', 'incomplete', 'not_approved' and a set-aside question read as stalled, as today. Only 'ready --go' gains pickup needs_design + why. So the stop hook needs no change, and go-state must not double-report a ticket that is both stalled and needs_design.
