---
id: sk-mav
title: "Run build sessions in agy on Neon until Neon runs out"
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
close_reason: "PR #169 merged: agy:<model> entries launch interactive agy with --dangerously-skip-permissions, a per-worktree .agents/hooks.json running pi/house-guard/agy-hook.py (deny by default, 10s deadline), Harness+Model in loop.md, agy Neon limit falls back new launches to Pi. Live scratch checks: brief delivery, hc status/wait, rm and push to main refused."
---

## For you
New build sessions start in agy (`/usr/sbin/agy`) on the Neon model with `--dangerously-skip-permissions`, not in Pi. That lasts until Neon's usage runs out, then builds go back to the usual Pi model. Running builds stay where they are.

## Why now
Owner chat, 2026-12-17. Neon is already the build model in Pi (google-ai-ultra/gemini-4-neon since sk-hsb); the owner wants the agy harness for it while the quota lasts.

## Touches
- Dispatch launch (`launch.py` and the brief/model setting from sk-hsb): a build harness choice, agy or pi. The agy command is `agy --model <neon id> --dangerously-skip-permissions`, interactive (never `-p`), with the brief as its first message.
- The ending condition: on a Neon usage-limit error, new launches use Pi with the current default; this should sit in sk-vce's fallback list as a harness and model pair, rather than a separate path.
- Everything that reads a build through hc: native status (working/done/blocked/error) for an agy terminal, `hc wait`, first-message delivery, `go-state.py`, `stalled-go.py` and orient. Check each one with a real agy terminal.
- Guards: Pi builds run `pi/house-guard` (the `~/.claude/hooks/` checks for bare rm, destructive git, pushes, secrets, docket owner records). agy has no house-guard today, and `--dangerously-skip-permissions` removes its prompts, so the same checks need a way into agy before builds use it, or this ticket says plainly that agy builds run without them.
- The Neon model id agy accepts (unverified; Pi's is google-ai-ultra/gemini-4-neon).

## Leaves alone
Coordinators and owner chats (Claude Code). The Opus and Fable rules for complex slices and stuck reviews.

## How to check
Launch one real build in agy in a scratch repo: hc reports its status through a full turn, the brief arrives, the loop records harness and model, and a guarded command (bare `rm`, push to main) is refused. With fakes: a Neon limit error makes the next launch use Pi.

## Risk or cost
Medium to high. Without house-guard, a build with every permission auto-approved can run destructive commands unchecked. hc status detection for agy is unproven.

## Visual change
No

## Notes
- 2026-12-17 user: sk-mav build findings so far (coordinator): agy first run in a new worktree stops on a folder-trust prompt (hc status blocked/permission) even with --dangerously-skip-permissions; hc reports agy native status (app antigravity, working/blocked); loop_record --model accepts only pi --list-models ids, so an agy harness+model cannot be recorded.
