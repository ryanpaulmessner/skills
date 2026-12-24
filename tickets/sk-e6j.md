---
id: sk-e6j
title: "Pin the build's model on the brief's read-only test sessions"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR #164 merged at 4b36835; brief test-session command pins pi --model {model} (launch model in prepare, current model in rounds)."
---

## For you
Builds start read-only Pi test sessions (the brief template allows up to five) without --model, so they open on Pi's own default model, not the build's. On 2026-12-17 both the sk-aic and sk-xt9 builds lost their first batch of five sessions to a Codex usage limit before switching to Neon by hand.

## Why now
Builds now run on Neon while Pi's global default is still Codex, so every build that runs a lookup check hits this.

## Touches
skills/dispatch/brief-template.md Standing rules line that authorizes test sessions (add `--model {model}` and fill it from the loop record at launch); launch.py fill/start if the brief template needs a new placeholder; test_launch.py.

## Leaves alone
Pi global settings. The build's own launch model. Number and tools of test sessions.

## How to check
A newly launched brief's test-session command names the same provider/model as loop.md's Model line; test_launch covers it; the next build's lookup sessions start on that model.

## Risk or cost
Small. A wrong placeholder would leave a literal {model} in briefs; the test catches it.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
