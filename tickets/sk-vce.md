---
id: sk-vce
title: "Fall back to the next build model automatically on a usage limit"
type: feature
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
close_reason: "PR #166 merged; launch.py fallback moves a limited build to the next listed unlimited model in the same session, new launches skip limited models (host default from model set), reset-limit clears marks. Not yet exercised against a live provider 429."
---

## For you
When a build hits a usage limit, it moves to the next model on your fallback list by itself. You don't stop to pick a model. Each switch is written down: which build, which model it left, which it moved to, and the error that caused it. New builds start on the first model that isn't limited.

## Why now
Raised in owner chat on 2026-12-17, right after sk-hsb (switch the Pi build model in one place). Today models.md has one fixed automatic step: Astra moves to Opus 5.5 in the same session. Past that, the coordinator asks you.

## Touches
- An ordered fallback list kept with sk-hsb's model setting, for example gpt-6.3-astra, then anthropic/claude-opus-5-5.
- Usage-limit handling in dispatch: on limit evidence (models.md "Detect a usage limit"), the running build switches in the same session to the next listed model. It uses the existing /model and /bifrost pin steps and records the switch in the loop.
- New launches skip models currently marked limited, until a reset is reported or the reset time passes.
- models.md: the fixed Astra-to-Opus step becomes the list.

## Leaves alone
Your hold overrides automatic continuation. Picks for complex slices and stuck reviews stay as they are. No fresh build is started to get around a limit.

## How to check
With fakes: a build reports a 429 on the first model; it continues on the second in the same session, and the loop records the switch. A new launch during the limit starts on the second model. With every listed model limited, nothing switches and you get one question.

## Risk or cost
Medium. Switching on wrong evidence would move builds for nothing, so a switch needs a real provider limit error. Opus in Pi bills as API usage.

## Visual change
No
