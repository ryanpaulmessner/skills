---
id: sk-gu6
title: "pi house-guard: no agent may create or edit pull request approval records (docket approvals folders)"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 81 at head b9eb5d0: pi house-guard refuses edit/write and shell writes into <git common dir>/docket/approvals and $XDG_DATA_HOME/docket/approvals; reads allowed; Python 3.9+. 332 guard checks; real pi probe refused the write. Claude Code half handed to dotfiles."
---

Owner decision docket-q-eb159f21be0f3571 (accept), via docket coordinator t1fx, 2026-12-14. Spec: ~/dev/utils/docket/docs/specs/pull-approval.md. The folders that will hold the single approval record must be protected in the file guards so no agent can create or edit an approval there:
1. <git common dir>/docket/approvals/ in every repo (shared by worktrees, never committed)
2. $XDG_DATA_HOME/docket/approvals/ (default ~/.local/share/docket/approvals/) for watch-only repos
Both recursive, covering Bash writes and the edit/write tools. Only the docket window writes there. Docket's cutover slice (after docket-uj3) waits on both guards (this repo's pi guard and dotfiles' Claude Code hooks).

Build (this repo's half): pi/house-guard refuses edit and write tool calls whose resolved path is inside either folder (symlinks and .. resolved; a worktree's git common dir found with git rev-parse --git-common-dir), and Bash commands that write, move, copy, delete or redirect into them. Reuse the shared hook in ~/.claude/hooks where one covers it (the hooks are dotfiles'; say in the report exactly what dotfiles must add and what the pi wrapper adds on its own). Fails closed if the check cannot run. Reads are allowed.

Acceptance: node pi/house-guard/test.ts cases for write, edit, Bash redirect, mv, cp, rm, tee, a symlinked path and a worktree path for both folders, plus a normal write that still passes; python3 pi/house-guard/live.py in a scratch repo shows a real pi write refused.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
