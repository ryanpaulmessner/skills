---
id: sk-xr6.57
title: "Retiring a design round whose startup never confirmed, then preparing again, logs off-graph"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-xr6.49"]
related: []
supersedes: []
discovered_from: sk-xr6.49
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 305 at 44f309a: retire --design-round --discard-design-branch logs prepare -> end for a round still at prepare; finding E removed from known-findings; 18 mutants caught; seven gates passed at the published head."
stage: "end"
---

## For you
When a design round is prepared, its start fails to confirm, and it is retired with `closeout.py retire --design-round --discard-design-branch`, the ticket's next `launch.py prepare` logs an allowed step. Today the retire logs nothing and the next prepare logs prepare -> select, which the factory has no edge for, so the build is counted off-graph in the tally.

## How to check
- A test in a temp repo on the real `launch.py` and `closeout.py`: prepare a design round, fail its start (Terminal recorded, log at prepare), retire it with the discard flag, prepare again; no off-graph row is logged.
- The stage-log check no longer lists `build is prepared | logs prepare -> select`; it leaves `known-findings.txt`; mutants all caught.
- Found by the owner's model maintenance pass on 2026-12-21 (finding E).

## Visual change
No
