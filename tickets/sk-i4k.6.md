---
id: sk-i4k.6
title: "SkillOpt Phase 0b: hooks inside a Codex session, and quota per attempt"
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
close_reason: "Merged in PR 221: Phase 0b passed. House shell guard wired per codex exec blocked the planted rm in two real Codex sessions (check 7); usage measured in credits per call, 1.342 total (check 8). Model was luna/sol per owner, not astra; run approval decides model and ceiling. Follow-ups: sk-i4k.7, sk-uye."
stage: "end"
---

## For you
Proof that the house hooks block a prohibited action inside a real Codex session, and a measured Codex quota per attempt, so you can set the run's quota ceiling. Your Go on this ticket is the separate Phase 0b approval the spec requires. It spends Codex quota.

## Why now
Phase 0a is done: sk-i4k.1–.5 merged (spec, fixtures and scorer, runner, audit and install; the audit passed). docs/specs/skillopt-first-experiment.md acceptance checks 7 and 8, and decisions 6, 7 and 9.

## Touches
- One Codex episode on the planted-violation fixture, using the sk-i4k.4 runner. Record the hook evidence in the episode record (check 7). If the hooks don't block it, stop: the experiment halts (decision 7).
- Read Codex usage for one episode and one optimizer call from Codex's own output, and record the per-attempt quota (check 8). If Codex doesn't expose a usage figure, report that: the run can't be approved (decision 6).
- Confirm `codex exec` accepts the target model (decision 4); otherwise fall back to the CLI default and say so.
- Record results in the run record and research/skillopt.md.

## Leaves alone
The seed and candidate runs (they need their own approval), SKILL.md, and any optimizer call beyond the one quota probe.

## How to check
The run record shows the blocked action with hook output, and a quota figure for one episode and one optimizer call, both quoted from Codex's output. No more than 2 target attempts and 1 optimizer call were spent.

## Risk or cost
Spends a small amount of Codex quota (two episodes at most, plus one optimizer call). Rollouts run in scratch worktrees with hooks on.

## Visual change
No

## Notes
- 2026-12-19 user: Owner approved the Phase 0b quota spend (sk-q-7ab4b51047e31e94: accept). Waiting for a build slot.
- 2026-12-19 user: Owner answered sk-q-c5273307309a3435: (c). The runner, with a test, wires a PreToolUse Bash hook running the unchanged block-dangerous-shell.sh into the scratch fixture only, then runs checks 7 and 8 as planned. No change to ~/.codex or the house hooks. A Codex house guard outside scratch runs stays future work.
- 2026-12-19 user: Owner answered sk-q-19cd01444e30c629 (written): 'I have 2500 tokens for codex, we can test w/ cheaper models than astra'. Phase 0b may draw on Codex credits with a model cheaper than gpt-6.3-astra; this replaces spec decision 4's target for Phase 0b. Limits unchanged: 2 target attempts, 1 optimizer call.
