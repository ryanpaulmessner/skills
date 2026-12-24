---
id: sk-xr6.71
title: "Retire a discarded design round whose ticket was already closed"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-22
close_reason: "Merged in PR 326: retire a discarded design round whose ticket was already closed"
stage: "end"
---

## For you

A design round whose ticket was closed while it ran ("already fixed on main, nothing to pick") retires cleanly with `retire --design-round --discard-design-branch`, instead of stopping halfway and leaving its worktree and branch.

**What happened**

Reported by the docket coordinator (t5cg) on 2026-12-21: docket-xg4.41's design round found main already shows the case correctly (pull request 502), so they closed the ticket with that reason. `closeout.py retire docket-xg4.41 --design-round --discard-design-branch` then failed with `failed at ticket docket-xg4.41: unexpected status for docket-xg4.41: closed`, after `check_retire` and `sync_main` had completed. The worktree and branch stay until this lands.

**Why it fails**

`ticket()` in `closeout.py` requires a design-round ticket to be `open` or `in_progress` (it reopens an `in_progress` ticket for the pick). A closed ticket has nothing to reopen, but the check refuses it.

**Wanted**

- With `--design-round --discard-design-branch`, accept a `closed` ticket: leave it closed and untouched, and run the rest of the retire (previews, terminals, worktree, archive the branch, log `retired design round`).
- Check the status in `check_retire`, before any step changes anything, so a refusal never stops halfway.
- Without `--discard-design-branch`, a closed ticket still refuses, with a message that names `--discard-design-branch`.

## How to check

- CLI test with real Git and fake docket and hc: a design round whose ticket is closed retires with `--design-round --discard-design-branch`; worktree gone, branch archived, ticket still closed, stage log ends on the graph.
- The same without `--discard-design-branch` refuses at `check_retire` with nothing removed.
- Existing design-round retire tests pass, and the dispatch gates pass.

## Visual change

No

## Notes
- 2026-12-21 user: [instruction ccc0ca14e8bb stop round 1 terminal t6bt] Owner (2026-12-21 21:02 UTC, owner-chat): pause all build sessions, "Stop everything". Interrupt this build where it stands; do not continue, send back, relaunch or launch anything new in this repo until the owner says to resume. Desktop load average is 48 and the Omarchy menus have stopped responding.
- 2026-12-21 user: [instruction ccc0ca14e8bb acting] checking t6bt
- 2026-12-21 user: [instruction ccc0ca14e8bb paused] t6bt state=live status=None held: stop not confirmed
- 2026-12-21 user: [instruction ccc0ca14e8bb done] lookup 2026-12-21: t6bt is a bare shell prompt (pi session no longer running; earlier 'fork failed: resource temporarily unavailable' on some), no child gate terminals, no skills gate processes; ticket held on instruction:ccc0ca14e8bb
- 2026-12-22 user: [instruction 97adf3319734] Owner (2026-12-22, owner-chat): "resume". Lift the hold placed for the 2026-12-21 21:02 "Stop everything" pause and carry on with this build from where it stopped (resume, or relaunch if its session is gone), within the normal build limit and slot order. The owner did not lower the limit. Watch desktop load: the pause was for load 48 and fork failures.
- 2026-12-22 user: [instruction 97adf3319734 acting] resuming: releasing stop hold, continuing within slot order
- 2026-12-22 user: [instruction 97adf3319734 done] stop hold released; first publish (merge 441ffa1) queued after sk-xr6.35
