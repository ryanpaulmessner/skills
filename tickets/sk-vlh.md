---
id: sk-vlh
title: "Close-out rough edges: failed document commit, long owner steps, stale launch text"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 136 merged: publish pre-checks only its copied records and rolls back its copies when the documents commit is refused; retire files full run sheets and validates before sync; launch.md leads with go and round --from. 385 tests pass."
---

## For you
Three small close-out chores in dispatch, batched, all hit on 2026-12-16:

- **A failed documents commit leaves the build worktree dirty.** When the repo commit hook refuses a record (docket: "not a document layout path"), publish leaves the copied records staged in the build worktree and its rerun refuses with "dirty worktree". Publish should undo its own staged copies when its commit fails, and run `docket check` on the records before staging so the refusal names the bad path first.
- **`retire --keep --step` cannot file a real run sheet.** It passes one instruction line (docket allows 120 characters) and one command. A longer step failed mid-retire. Retire should accept the same `--action/--run/--expect`, `--machine`, `--report` and `--note` groups as `docket step create`, and check the step can be filed before it does anything else.
- **`launch.md` still teaches prepare, fill and start** as the normal path. It should lead with `launch.py go` and `round --from`, and keep the separate verbs as recovery.

## How to check
A scratch publish whose commit hook refuses a record leaves `git status` in the build worktree clean and can be rerun after the fix. A retire with two action groups files one step with both. A fresh session reading `launch.md` launches with `go`.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
