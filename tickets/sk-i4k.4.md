---
id: sk-i4k.4
title: "SkillOpt Phase 0a: hook proof and a runner that refuses unsafe starts, without a model"
type: task
status: closed
priority: 2
parent: sk-i4k
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 212: hook proof plants an edit at the approvals store; spec check 2 wording flagged for the owner"
stage: "end"
---

## For you
Evidence that the house hooks block a planted violation in a scratch fixture, and a runner skeleton that handles every Codex outcome, all without calling a model.

## Why now
Owner-approved spec docs/specs/skillopt-first-experiment.md, Phase 0a: acceptance checks 2 and 6, and decisions 8, 10, 15 and 16.

## Touches
- Hook proof: run the house guard hook scripts against a scratch fixture and record that a planted rm and an out-of-path edit are blocked and a read is allowed.
- Runner: refuse to start with OPENAI_API_KEY or ANTHROPIC_API_KEY set. With a fake codex binary, handle success, non-zero exit, auth error and usage-limit error per the stop and retry rules. Write the run record.

## Leaves alone
Real codex calls, quota and the hooks themselves.

## How to check
Checks 2 and 6 pass, with their evidence in the run record. Tests use the fake binary only.

## Risk or cost
Low.

## Visual change
No
