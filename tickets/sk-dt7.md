---
id: sk-dt7
title: "Start a missing chat beside a far coordinator without a window"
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
close_reason: "PR 144 merged: coordinator-start --pair --headless --json --expect ADDRESS starts only a missing chat beside the expected live repo coordinator, no focus, one JSON object; matches the docket-qe3 launcher contract. 416 tests pass. Not verified from a real far window."
---

## For you
From the docket window you can start a missing chat beside a coordinator on another machine. Requested by the docket coordinator on 2026-12-17 for docket-qe3; docket calls the start command on the far machine without a window.

- `coordinator-start <repo> --pair --headless --json --expect ADDRESS` starts only the missing chat in the expected coordinator's space, focuses nothing, and prints the same two-role JSON line as `--pair --headless --json` (sk-mdw). It refuses if ADDRESS is not that repo's live repo coordinator, and starts nothing if chat is already live.
- Today `--expect` requires `--focus`, so this combination is refused.
- The exact reply and refusal shapes follow the docket coordinator's contract, which it sends from docket-qe3's build report; build to that, not to this summary, where they differ.

## How to check
With fakes: only the coordinator live, the command starts chat in its space and prints both roles; with chat already live it starts nothing and prints the same; with a wrong or ended ADDRESS it refuses and starts nothing; the existing `--pair --focus --expect` behaves as today.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
