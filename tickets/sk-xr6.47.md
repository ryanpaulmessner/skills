---
id: sk-xr6.47
title: "Runner has no durable record that a relayed answer was sent or delivered"
type: feature
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 296 at 12cfb58: runner records relay_attempt and relay_delivered with fsync and replay rules; decision 23 in the runner spec; seven gates passed at the published head."
stage: "end"
---

## For you
After a restart the factory runner knows whether it already relayed an answer to a build. It never sends the same answer twice, and it stops when it cannot tell.

## Why now
2026-12-21, foreman coordinator, from the fm-0v5.8 build report (~/dev/utils/foreman/builds/fm-0v5.8/report.md, 'What blocks the build' item 3). loop_record.py runner accepts only watch, agent and result lines with exact decision-23 fields. Neither the factory stage nor an answerer result proves an earlier hc send was delivered, and hc send has no idempotency key. A lost send reply must not be read as permission to send again.

## Touches
skills/dispatch/scripts/loop_record.py runner: a relay line that records the attempt and a delivery line that records confirmed delivery, or a stated rule that an attempt without a delivery holds on restart. Pick one and justify it. docs/specs/factory-runner.md decision 23 and the rows that relay an answer. Tests. No new factory stage.

## Leaves alone
The watch, agent and result line fields. hc send itself.

## How to check
A CLI test: loop_record.py runner accepts the new line or lines and still rejects extra fields on the old ones. A replay test: an attempt with no delivery reads as ambiguous, not as unsent. check_factory and the stage-log check pass.

## Risk or cost
Small.

## Visual change
No
