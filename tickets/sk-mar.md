---
id: sk-mar
title: "publish reuses a gate pass from before its base merge, so a red merge can be published"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-uzq
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #241"
stage: "end"
---

## For you
A pull request is only published when its gates passed on the exact code it contains, after merging main. A change that merges cleanly but breaks tests can't reach main.

## Why now
PR 233 (sk-v2t) broke main's dispatch suite (sk-uzq). Its gates.json says tip 88831b4 (the merge with main, which included sk-oc9's prompt change) but 'tested': 196ee6d, the build's head before the merge. publish reused the builder's closeout.py gate pass across the base merge. The three failing tests fail at 88831b4 itself, so the gates never ran on the published code.

## Touches
closeout.py publish/gates: when the merge brings in base commits that touch any file (or any file the gates read), run the gates at the merged head; reuse a pass only when the published head's tree equals the tested tree. gate_record/require_gates if they accept a 'tested' that differs from 'tip'. verify-merge-approval if it models gate records.

## Leaves alone
docket, the Approve rule.

## How to check
A test: build gate pass at H; main moves with a commit that makes a test fail after a clean merge; publish reruns the gates and stops on the failure. A merge that brings nothing (already level) still reuses. The dispatch suites pass on both Pythons; verify-merge-approval check and mutants pass.

## Risk or cost
Publish takes longer when main has moved (full gates). That's the point.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Coordinator decision on the build's question: B. Tree equality at the merge step; require_gates allows tip and tested trees to differ only in the exact paths the documents commit wrote.
