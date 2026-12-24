---
id: sk-syi
title: "models.md allows Haiku and Sonnet 5.5 in Pi (Ryan, 2026-12-18)"
type: chore
status: closed
priority: 1
parent: null
blocked_by: []
related: ["sk-xr6.3"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 189: models.md allows Haiku 5.5 and Sonnet 5.5 as Pi builders (Haiku the current default), Ryan 2026-12-18."
---

## For you
models.md no longer says 'Never Sonnet or Haiku in Pi'. Haiku 5.5 (anthropic/claude-haiku-5-5) is an allowed Pi builder and this desktop's current default.

## Why now
Ryan's decision on 2026-12-18, relayed by docket-chat (t2hd): 'use pi/haiku 5.5, change the rules if necessary'. Earlier the same day he moved builds to 'pi w/ a lower priced anthropic model' (Sonnet 5.5), then to 'pi/haiku 5.5'.

## Touches
One sentence in skills/dispatch/models.md.

## Leaves alone
The Opus rule for complex slices, the Fable rule for stuck reviews, and launch.py.

## How to check
models.md names Haiku 5.5 as allowed in Pi, records Ryan's decision with its date, and no longer forbids Sonnet or Haiku.

## Risk or cost
Low. Haiku and Sonnet in Pi bill as API usage, like Opus.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
