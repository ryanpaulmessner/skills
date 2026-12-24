---
id: sk-xr6.93
title: "Run builds in the Codex CLI as a dispatch harness, alongside Claude Code and agy"
type: feature
status: in_progress
priority: 2
parent: sk-xr6
blocked_by: ["sk-xr6.92"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-23
closed: null
close_reason: null
stage: "review"
---

## For you
Builds can also run in the Codex CLI, picked with a `codex:<model>` model like any other, so you're not stuck when Pi, agy and Claude Code all run out.

## Why now
You're adding Claude Code as a build harness (sk-xr6.92) because every Pi model ran out on 2026-12-23. You asked that agy and Codex be able to run builds too if needed. agy already runs builds (`model_fallback.HARNESSES = ('pi', 'agy')`, sk-mav, with agy-hook.py guarding it). The Codex CLI has no build harness. Pi reaches OpenAI models through its openai-codex provider, but that shares Pi's setup and not the Codex CLI's own quota and sign-in.

## Touches
- A `codex:<model>` harness in `model_fallback.py` and `launch.py`: start, restart, round send, startup check, native status, usage-limit fallback and resume. Follow the shape sk-xr6.92 sets for Claude Code.
- House guards in the build's Codex session: a PreToolUse Bash hook running the unchanged house shell hooks, plus the docket-owner write check, installed per build worktree. sk-i4k.6 showed this works for `codex exec` in scratch runs. Refuse to launch unguarded, as agy does.
- The factory fallback list (`x-house.models.fallback`) and `models.md`.
- A check that agy is still a full peer after sk-xr6.92 lands: it stays selectable, works for fallback, and works for restart.
- Tests.

## Leaves alone
- Pi, agy and Claude Code harness behaviour, apart from the shared code sk-xr6.92 adds.
- `~/.codex` user config outside the build worktree.
- Which harness is the default for each session type, which is decided in sk-0kq.4.
- Docket.

## How to check
- `python3 skills/dispatch/scripts/launch.py model show` lists `codex:` entries next to `pi:`, `agy:` and `claude:`.
- `launch.py go <ticket> --model codex:<model> …` starts an interactive `codex` session in the build worktree and its own Herdr space, with the brief as the first message. It carries the same labels as other builds.
- In that session, a planted bare `rm` and an edit to a docket owner record are both blocked. A push is blocked too.
- `cd skills/dispatch/scripts && python3 -m unittest test_launch -k codex` covers launch, startup confirmation, a fix round, a usage-limit stop recorded by fallback, and restart.
- The same tests with `-k agy` still pass.

## Risk or cost
Medium. This adds a fourth harness to launch, rounds and recovery. Codex builds draw on your Codex quota.

## Visual change
No

## Details
Depends on sk-xr6.92 landing first so both harnesses share one shape. Codex CLI 0.179.0 is installed on this machine.

## Notes
- 2026-12-23 user: Owner answer sk-q-6e41da8b1bd81dc6 (2026-12-24): merge without the one-turn apply_patch probe; check the guard on the first real Codex build. The coordinator states this in the PR and checks that build's first file edit (blocked docket owner record, allowed ordinary edit).
