---
id: sk-8me
title: "A running build whose ticket turns out to need a design can have its launch record updated with the approved pick"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 96 at head 9ef4a60: 'launch.py design' records an approved pick against a running build after the launch check; cannot drop a design or serve a round. 231 tests. Not yet run for real: docket publishes by hand until sk-h7n."
---

## For you
When a build was launched as 'nothing a user sees changes' and the ticket later turns out to change what you see, the coordinator can record your approved design pick against that build with one command, and publish then works. Today publish refuses and the only way through is editing the launch record by hand.

## Why now
First real design publish, 2026-12-15 (docket coordinator t1fx, found during the proof sk-2ig): 'closeout.py publish docket-4bo.15' refused with 'design label and TICKET QUESTION PROPOSAL OPTION must agree'. The build was launched with 'Design: None'; mid-build the change proved visible, a mockup round was run, you picked 'In the machine strip' on docket-q-f65c49d697ae97a3, the build implemented it and the ticket got the design label. The label and your pick agree; the launch record (builds/docket-4bo.15/loop.md, '- Design:' line) still says None, and publish reads that line first. docket-4bo.15 is waiting on this, and docket-4bo.16 behind it.

## Touches
- skills/dispatch/scripts/launch.py: a new command, proposal 'launch.py design <ticket> --design "TICKET QUESTION PROPOSAL OPTION"' (repeatable, one per design ticket of the build): allowed only for a launched, unretired build that is not a design round; runs the same live check as launch (label design, question kind design, answered, your pick, approved, proposal id matches) and only then replaces the loop record's Design lines, noting the old value and the time. Never accepts 'none' (a build cannot drop a design this way) and never 'round'.
- skills/dispatch/scripts/test_launch.py, test_closeout.py (publish succeeds after the command; still refuses without it)
- skills/dispatch/launch.md: one line under the Design rule saying when to use it, and that the build is told the pick by message as before

## Leaves alone
The publish check itself: it keeps refusing any disagreement between label, record and your live pick. Design rounds. The rule that nobody edits loop.md by hand.

## How to check
- Tests, failing first: after a None launch, labelling the ticket and running the command with an approved pick, publish's design check passes; the command refuses an unapproved or mismatched pick, a ticket without the label, a retired build, a design round, and 'none'.
- Then the real one: t1fx runs it for docket-4bo.15 and reruns publish; result recorded on sk-2ig.

## Risk or cost
The command writes the record the publish gate reads, so it must run the full live check itself; a version that only rewrote the line would let any pick through until publish.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
