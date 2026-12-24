---
id: sk-o52
title: "Hold stopped builds with --waits-on instruction:<id> once docket-b34 ships"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-y87"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "Merged in PR 157: stop holds with --waits-on instruction:<id> (docket-b34); resume releases by target; go-state trusts docket's board"
---

## For you
docket-b34 (Backlog in docket) adds a hold target instruction:<id>: held with no time limit and no step card, no reason-text matching. When it is merged and installed, instruct.py stop should hold with that target instead of sk-y87's re-scope hold and reason match, and go-state's reason matching can go. The docket coordinator will say when it merges.

## How to check
instruct.py stop places docket hold <ticket> --waits-on instruction:<stop id>; the resume's done releases it; go-state no longer matches reason text; docket stalled does not flag it after an hour.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 user: When docket-b34 ships: tell t16s (dotfiles) whether the instruction:<id> target changes the JSON the dotfiles guards read (docket stalled --json, docket hold --list --json). dot-z82 was closed in favour of docket-b34 + sk-o52.
