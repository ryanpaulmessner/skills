---
id: sk-e7g
title: "launch.py start ignores a model switch recorded on a prepared build"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-vk9
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #261: start honours a recorded model switch and skips limited models, with startup fallback in the stage-log model."
stage: "end"
---

## For you
When the coordinator changes a prepared build's model before it starts, the build starts on that model.

## Why now
sk-vk9 was prepared on Haiku. Before start, the coordinator ran 'loop_record.py update sk-vk9 --model anthropic/claude-opus-5-5', which added 'Switch model: anthropic/claude-opus-5-5' lines to loop.md. launch.py start still launched Haiku (the terminal footer showed claude-haiku-5-5). The build reported the mismatch. loop_record's apply_restarts reads Switch model lines, so start's model choice likely takes the first Model field or skips apply_restarts on a first start.

## Touches
launch.py start's model choice (recorded_spec), and loop_record.fields as start uses it. Possibly a 'launch.py start --model' option instead, if switching before start should be explicit.

## Leaves alone
Live in-place switches, fallback.

## How to check
A test: prepare on Haiku, record a Switch model to Opus, start → the pi command line carries the Opus model. The dispatch suites pass on both Pythons.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: 2026-12-19: same family. sk-rjs was prepared on anthropic/claude-sonnet-5-5 before the credits ran out. launch.py start used that model although every anthropic model was marked limited, and failed at startup. Then fallback continued it but left the stage at prepare, so the coordinator logged prepare → build by hand. start should skip a limited recorded model, as restart does, and a startup fallback should log the build stage.
