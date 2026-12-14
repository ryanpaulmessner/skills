---
id: sk-8d0.1
title: "pi house-guard: agents cannot act as the docket owner"
type: task
status: closed
priority: 2
parent: sk-8d0
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 35. pi edit and write are checked against ~/.claude/hooks/docket-owner.py (no path list in pi), including through symlinks; fails closed. On main: node pi/house-guard/test.ts all ok (211 cases) and python3 pi/house-guard/live.py shows a real pi write refused on a Go mark and allowed on notes.md. Not a sandbox: programs an agent runs are judged by the shell hooks only."
stage: "Waiting on dotfiles: hook pull request open"
---

## Context
Owner decision 2026-12-13 (docket question docket-q-05daa6d7841d9180, option A; research in docket pull request 76): guard Claude Code and pi against agents acting as the docket owner: the owner flag on any docket verb, direct writes to the go, build-limit and question-answer records, and driving the owner window. The Claude-hook side is dotfiles ticket dot-s3c. This ticket is the pi side.

pi/house-guard/index.ts runs exactly two hooks from ~/.claude/hooks on each pi bash call (block-dangerous-shell.sh, block-sensitive-commit.sh). If dot-s3c adds its rule inside one of those, pi gets it for free and this ticket is tests only; if it adds a new hook file, house-guard must run it too. pi can also write files without bash (its edit and write tools): check whether a direct write to <git common dir>/docket/go/, the build-limit file or a question record is reachable that way, and guard it if so.

Waits on dot-s3c merging (external; no local blocker to record).

## Acceptance
- [ ] Through the real house-guard entry point, in fixture repos: a docket verb with the owner flag is refused; a write to a go mark, the build limit or a question's answer is refused; a command that drives the owner window (docket ui send go/ungo and the like) is refused; ordinary docket verbs (ready, show, note, close, question new) pass
- [ ] The pi edit/write path to those records is covered or shown unreachable, with evidence
- [ ] node pi/house-guard/test.ts prints all ok, and each new case fails when its expectation is inverted
- [ ] Fails closed: if the hook that carries the rule cannot run, the call is blocked

## Notes
- 2026-12-13 user: Dotfiles coordinator: the dot-s3c rule (and dot-v8o's lint rule) will each be a new hook file written as a single decision script callable from pi, so house-guard must run them; file names to follow when those builds report.
- 2026-12-13 user: Owner set Go 2026-12-13. Plan: launch the build the moment the dotfiles coordinator sends the hook file name and call convention for dot-s3c; one build can take sk-9rl with it, since both add a new hook file to house-guard's list.
- 2026-12-13 user: Dotfiles coordinator 2026-12-13: dot-s3c is dotfiles pull request 41 (not merged): agents/claude-hooks/docket-owner.py, called from block-dangerous-shell.sh, so house-guard's bash path gets it unchanged. Direct call: python3 -I <hooks>/docket-owner.py with stdin JSON {"cwd":"/abs","tool_input":{"command":"..."}}; exit 0 allows. Left for this ticket: pi-side tests, and pi's edit and write tools, which neither hook covers. Launch when pull request 41 merges.
- 2026-12-13 user: Owner chose (sk-q-bee41073b2f81199): the build commits the live pi check as a script in pi/house-guard and runs that. Relayed to the build.
