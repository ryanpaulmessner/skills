---
id: sk-nz8
title: "Wake the coordinator on unpark and act on gate_stalled builds"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-4j8"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 178: gate_stalled rule and [docket] unparked wake row; go-state passes gate_stalled through. The live unpark wake depends on docket-1i9."
kind: break_fix
---

## For you
When you unpark a repo, its coordinator wakes up and checks for stuck work. A build that has been stuck behind the gate lock for a long time is raised to the coordinator to act on, not left showing as "building".

## Why now
docket-8o4 (docket, 2026-12-18): you parked and unparked docket expecting stuck work to move, and nothing happened. One docket-window test held the shared gate lock for 11 hours while four builds queued behind it. docket's half is docket PR 357: `docket stalled --json` now lists a build waiting on the gate lock for more than 45 minutes under `needs_attention` with kind `gate_stalled` (holder pid, command and worktree; board `work`). The docket coordinator (t2j6) asked skills to own the other half: the wake on unpark and what the coordinator does with `gate_stalled`.

## Touches
- Unpark wake: find how docket delivers coordinator notices today (the `[docket] ready: …` lines) and whether unpark emits one. Then wake the repo's coordinator on unpark, either through a docket notice the skills already handle or a small skills hook, so it runs `go-state.py` straight away. If docket has to emit something new, file that as a docket ticket instead of building it here.
- `skills/dispatch/scripts/go-state.py`: it already passes `docket stalled`'s `needs_attention` rows through. Confirm a `gate_stalled` row (with holder fields) reaches the output intact and puts the board at `work`, and add a test for it.
- `skills/dispatch/SKILL.md` **Wake-ups** / `go-queue.md`: one rule for `gate_stalled`:
  - Read the holder's command and worktree.
  - If the holder is this coordinator's own build or gate, inspect it and stop the hung gate process.
  - Otherwise tell the owning coordinator, or raise it to Ryan.
  - Never kill another repo's process blind.
- Related: sk-4j8 (PR 176) adds a 30-minute limit to `closeout.py` gates, which stops most of these hangs at the source. This ticket covers gates run outside `closeout.py` and the unpark wake.

## Leaves alone
docket's source (its half is docket PR 357), and the park and unpark commands themselves.

## How to check
- With fakes: a `docket stalled` board containing a `gate_stalled` row makes go-state report it under `needs_attention` with board `work`.
- Live, after docket PR 357 merges: park and unpark a repo that has a build waiting on a held gate lock. Its coordinator wakes, runs go-state and raises the stalled gate.

## Risk or cost
Low. The wake is one extra go-state read per unpark. The `gate_stalled` rule only directs a coordinator to look.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
