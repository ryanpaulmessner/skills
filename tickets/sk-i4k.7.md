---
id: sk-i4k.7
title: "SkillOpt runs: confine Codex rollouts (no user MCP servers, pinned reasoning effort)"
type: task
status: closed
priority: 2
parent: sk-i4k
blocked_by: []
related: []
supersedes: []
discovered_from: sk-i4k.6
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 235: Codex rollouts run with --ignore-user-config (no user MCP servers) and a pinned medium reasoning effort; proven with a stub MCP server against the mock model."
stage: "end"
---

## For you
SkillOpt's seed and candidate runs start Codex without your own MCP servers or reasoning-effort setting, so a review episode can't reach a real tracker and every episode runs on the same settings.

## Why now
Found by sk-i4k.6 (Phase 0b): rollouts inherit ~/.codex/config.toml. Your MCP servers start inside every episode (a tracker server with a write tool set to auto-approve, signed out that time), and reasoning effort comes from your config. The spec's guardrail says no real tracker. This is a precondition for the seed run.

## Touches
- evals/code-review/runner.py exec_argv: per-invocation overrides that disable user MCP servers and pin reasoning effort; no change to ~/.codex.
- test_runner.py: the argv carries the overrides, and a mock-model run starts no MCP server.
- evals/code-review/README.md.

## Leaves alone
~/.codex, the house hooks, SkillOpt itself.

## How to check
A mock-model `codex exec` from the runner logs no MCP server start; the tests pass with `python3 -m unittest discover -s evals/code-review`.

## Risk or cost
Low; no quota spent.

## Visual change
No

## Notes
