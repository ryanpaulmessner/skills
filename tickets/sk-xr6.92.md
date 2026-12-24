---
id: sk-xr6.92
title: "Run builds in Claude Code as a dispatch harness"
type: feature
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-23
closed: 2026-12-23
close_reason: "Merged in PR 350 at 4b67e32; regated and approved at 4b4e85a"
stage: "end"
---

## For you
When the API models run out, builds can run in Claude Code instead, each in its own Herdr space and worktree with the same guards. You choose it the same way as any other model.

## Why now
On 2026-12-23 every Pi model ran out: Anthropic API credit was exhausted, ChatGPT Sol hit its usage limit again after a top-up, and Gemini and agy were at quota. sk-xki and sk-xr6.91 stopped mid-round. You answered the model question (sk-q-15a3623c9eb4293b): "use claude code porper for builds". Claude Code runs on the subscription, not on API credit. Today dispatch can start builds only in Pi or agy (`model_fallback.HARNESSES = ('pi', 'agy')`).

## Touches
- A `claude:<model>` harness in `model_fallback.py` and `launch.py`: start, restart, round send, startup check, native status, fallback, resume.
- Install or verify the house hooks for the build's Claude Code session.
- The factory fallback list (`x-house.models.fallback`) and `models.md`.
- Tests.

## Leaves alone
- Pi and agy builds.
- The coordinator's own Claude Code session.
- Docket.

## How to check
- `python3 skills/dispatch/scripts/launch.py model show` lists a `claude:` entry.
- `launch.py go <ticket> --model claude:<model> …` starts an interactive `claude` in the build worktree and the build's own Herdr space, with the brief as its first message. It is labelled like a Pi build (`ticket=`, `docket.launch=`) and its status is read natively.
- In that session the house hooks in `~/.claude/hooks/` apply: guard, worktree and docket-owner checks. A build can't push or edit the main checkout.
- `cd skills/dispatch/scripts && python3 -m unittest test_launch -k claude` covers launch, startup confirmation, a fix round sent with `hc send`, a usage-limit stop recorded by `fallback`, and `restart`.

## Risk or cost
Medium. A new harness touches launch, rounds and recovery. Build sessions use your Claude subscription's limits, shared with your own sessions.

## Visual change
No

## Notes
- 2026-12-23 user: [instruction f4dc85aa5241] From docket owner chat, 2026-12-23. The owner answered sk-q-d6a22a43db04dc9d: "Auto mode". Target: the launch.py part of sk-xr6.92. Change: start and resume Claude Code builds with --permission-mode auto, not --dangerously-skip-permissions and not bypassPermissions. The owner did not approve the edit that was blocked: do not retry it or reach the same result another way. If the auto-mode version is blocked too, stop and file a docket question that says what was blocked. Builds may stop on a blocked action, so report such a stop to the coordinator like any other build question. Priority: six stopped builds wait on this (docket-1ph.4, docket-1ph.10, docket-c9s.6, docket-c9s.7, sk-xki, sk-xr6.91), so please put it ahead of other new skills work; gates, review and the owner Approve stay as they are. Tell the docket and foreman coordinators when it merges.
- 2026-12-23 user: [instruction f4dc85aa5241 acting] Rewriting launch.py claude harness with --permission-mode auto
- 2026-12-23 user: [instruction f4dc85aa5241 done] PR 350 merged at 4b67e32; claude: harness with --permission-mode auto
