---
id: sk-xr6.60
title: "Stage-log model: no mutant proves the old no-commits Restart guard would be caught"
type: chore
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
close_reason: "Merged in PR 306 at 20a070d: RestartAfterWork rule and a mutant restoring ~commits on Restart, caught; five gates passed at the published head."
stage: "end"
---

## For you
The stage-log model check gains a test that fails if someone puts the old "restart only an untouched build" rule back into the model. Today the model allows a restart of a build that has commits, matching the code, but nothing in the mutants shows that the old rule would be noticed: the safety rules do not require an action to stay reachable.

## How to check
- A checked witness or required transition: restart after work has made commits, terminal gone, HEAD descending from the base, no report. It passes on the current model.
- The same check with `~commits` put back on Restart fails, as a mutant in `mutants.py`.
- `check.py` still exits 0 with only the known findings; all mutants caught. Reported by the sk-xr6.49 build on 2026-12-21.

## Visual change
No
