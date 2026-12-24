---
id: sk-h18
title: "A hold that waits for a provider usage limit to reset"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: ["sk-81o"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-18
close_reason: "Merged in PR 170: launch.py hold-limit holds a ticket until a limited model resets."
kind: internal
---

## For you
When you decide that work should wait until a model provider's usage limit resets, docket records exactly that. The coordinator rechecks the limit and resumes on its own, and the hold is neither flagged as stale nor shown as unreviewed.

## Why now
2026-12-18, sk-81o: you chose (sk-q-2a860a5fd298f16d) to hold its skill-text work until a Pi model resets. docket hold has no target for that. Without --waits-on it recorded 'rescope', which go-state does not count as waiting, so the stop hook reported the reviewed build as 'Unreported'. The coordinator re-held it --waits-on owner, which is not accurate either and will later surface as a stale owner hold.

## Touches
docket's hold targets (a new kind, such as limit:<provider/model>, would be docket work through docket's coordinator), or dispatch: go-state.py treats a hold whose model is in launch.py's limited.json as waiting and releases it when the mark clears. models.md and launch.py reset-limit, so a reset resumes held work.

## Leaves alone
Fallback switching and limit detection.

## How to check
Hold a ticket on a limited model: go-state shows it as waiting, not unreported or stale. Clear the mark with launch.py reset-limit: the hold shows as resumable.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
