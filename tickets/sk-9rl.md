---
id: sk-9rl
title: "Global hook refuses agent commits that edit docket's lint configuration"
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
close_reason: "Merged in pull request 35. 70 lint-approval cases through the real house-guard entry point, each failing when inverted; the rule itself is dotfiles dot-v8o (lint-approval.py, called from block-sensitive-commit.sh)."
stage: "Waiting on dotfiles: hook pull request open"
---

## What to build
docket spec decision 4 and acceptance check 10 (docs/specs/docket.md in the docket repo). The global commit hook, and the pi house-guard path, refuse an agent commit in docket that changes the lint configuration, while dependency-only manifest edits pass. The full proposed rule and its test list are in the docket repo at builds/docket-dnc.1/report.md, section 'Proposed global commit-hook rule': decide from the staged tree, not the working tree; protect the lint tool files, guard/, scripts/ and the lint tables and overflow checks in every Cargo.toml; allow a new crate manifest only with exact workspace lint inheritance.

Ask first: how Ryan approves a protected change (the approval path must not be something an agent can forge).

## Acceptance
- [ ] Every case in the report's 'Required hook tests' list has a test through the real hook entry point, in isolated fixture repos
- [ ] An agent commit in docket that edits a lint entry is refused; a commit that only adds a dependency passes
- [ ] The rule runs for both Claude Code and pi
- [ ] docket-dnc.1's open acceptance line is then checked and that ticket closed

## Notes
- 2026-12-13 user: Owner (sk-q-07b27f3d8ee41fc5): approval goes through docket, like merges: the hook allows the commit only when an answered confirm question from him names that change. The hook itself lives in dotfiles (agents/claude-hooks); asked the dotfiles coordinator (t1) to file it there. This ticket keeps the pi house-guard cases and waits on that.
- 2026-12-13 user: Dotfiles side filed as dot-v8o (open, waiting for the owner's Go there). sk-9rl waits on it.
- 2026-12-13 user: Same as sk-8d0.1: dot-v8o will be a new hook file that house-guard must call.
- 2026-12-13 user: Dotfiles coordinator 2026-12-13: dot-v8o is dotfiles pull request 40 (not merged): agents/claude-hooks/lint-approval.py, called from block-sensitive-commit.sh, so house-guard gets it unchanged; same stdin JSON and exit rule as docket-owner.py. Left here: pi-side test cases. Launch with sk-8d0.1 when both merge.
