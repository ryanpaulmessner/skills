---
id: sk-e21
title: "Scoped launch, queue and stop checks"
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
closed: 2026-12-16
close_reason: "PR 145 merged: coordinator-start --scope <epic>; go-state.py and launch.py read the session scope and pass --scope to docket ready/stalled; scoped launches stay inside their initiative and label builds scope=<epic>; orient lists coordinators by scope. 427 tests pass. Not verified with a real initiative coordinator."
---

## For you
With one coordinator per initiative, each coordinator in skills launches, checks and stops only for its own initiative's work, and orient shows which coordinator covers what.

## Why now
You approved the spec for one coordinator per initiative. docket repo: docs/specs/epic-coordinators.md (approved: docket-q-627a332bc926d3c7; published to Backlog: docket-q-8f88f211a6391791), breakdown docket builds/docket-8i6/plan.md. Docket side: epic docket-8i6. This is part (5) of that breakdown. Blocked by docket-8i6.1 (scoped coordinators and queues), which gives `docket ready --go --scope` and the `scope` label.

## Touches
- `launch.py`: a `--scope <epic id>` launch labels the build with the scope and refuses a build whose tickets span two initiatives (decision 21); scope, pickup and capacity are rechecked at registration.
- `go-state.py`: reads the session's own `scope` label and holds a coordinator only to its own queue (decision 12).
- `orient`: reports each repo's coordinators by scope, and an initiative with approved work but no coordinator as covered by the repo coordinator (decision 16).
- Turn-end checks: the same scope rule for `stalled-go.py` and `recorded-asks.py`. Those two live in dotfiles (`~/.claude/hooks`), so that part is the dotfiles coordinator's ticket; skills supplies `go-state.py` and the shape they read.

## Leaves alone
The repo coordinator's behaviour with no scope (unscoped output is unchanged); merging (part 6); the window (docket-8i6.4).

## How to check
In a scratch repo with two initiatives: a coordinator labelled `scope=A` sees only A's approved tickets in `go-state.py`, is refused a build mixing A and B, and orient lists A's coordinator and B as covered by the repo coordinator. The repo coordinator sees B and unparented work.

## Risk or cost
Medium. `go-state.py` and the launcher are on every coordinator's path; with no `scope` label they must behave exactly as today.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
- 2026-12-16 user: Do not start a scoped coordinator in any repo on this machine before dotfiles dot-98a is live: today the guards treat a second live role=coordinator in one main checkout as a conflict and would lock out the repo coordinator (dotfiles coordinator, 2026-12-17). Testing sk-e21 uses scratch repos and fakes only.
- 2026-12-16 user: dot-98a is live (dotfiles pull request 100, 2026-12-17): scope is part of guard identity; the earlier warning against starting a scoped coordinator no longer applies as far as the guards go. Tell the dotfiles coordinator when the first scoped coordinator starts.
