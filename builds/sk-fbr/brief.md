# Brief: sk-fbr

## This build
- Ticket: sk-fbr
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/fbr-index-lock on fix/sk-fbr-index-lock
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): fbr-index-lock
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-fbr/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Builds commit on the first try. Find what holds a build worktree's git index lock right after `git add`, and stop it taking the lock.


## Read first
- `docket show sk-fbr` in the main checkout. The case is the sk-ujc build: `git commit` failed right after `git add`, once with "no changes added" and once with "index.lock: File exists". A plain retry worked.
- `pi/house-guard/`: what git commands its hooks run on each bash call, and when.
- `~/.claude/hooks/` (read-only; dotfiles owns them): hook scripts that run git on pre- or post-command.
- `hc --skill`: does Herdr poll git status in a terminal's cwd?


## Tickets
sk-fbr

## Skills
`diagnosing-bugs` first: reproduce in a scratch build worktree with the guard on. Run `git add` and `git commit` in quick succession in a loop, and trace which process holds `index.lock`, for example with `inotifywait` or `lsof` on `.git/worktrees/<name>/index.lock`. Then fix:
- If house-guard (skills) runs a git read, make it read with `GIT_OPTIONAL_LOCKS=0`. Add a test in `pi/house-guard/test.ts` that asserts the env var is set on its git calls.
- If a dotfiles hook does it, don't edit dotfiles. Report the hook and the exact fix for dotfiles' coordinator.
- If it's Herdr or another tool, report it, and document a one-line retry rule in the builder worker file as the fallback.

Paste the reproduction before and after.


## Decisions already made
- A git read in a guard must never take the index lock: use `GIT_OPTIONAL_LOCKS=0`.
- A retry rule in the worker file is a fallback only if the cause is outside skills.


## Scope and boundaries
Allowed: `pi/house-guard/` and its test, `factory/workers/builder/worker.md` (only the fallback retry line), a scratch worktree for the reproduction.

Off limits: dotfiles hooks (report instead), and Herdr.

Running siblings: sk-cez, sk-e7g, sk-1fi, sk-0kq.9 and sk-qpu. None of them touch house-guard.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The reproduction is gone, or the cause is outside skills and reported with its fix.
- Gates:
  - `python3 scripts/check.py`
  - `node pi/house-guard/test.ts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-fbr --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/fbr-index-lock. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
