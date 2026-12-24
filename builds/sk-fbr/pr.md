## Summary

Builders run git one call at a time, and commit only after `git add` succeeds. The sk-ujc build's failed commits came from its own parallel tool calls: `git add` and `git commit` ran at the same moment. No guard or poller was involved.

```diff
 factory/workers/builder/worker.md
+- Run Git calls in the build worktree one at a time, including `git status`. Wait for `git add` to succeed before issuing the standalone `git commit` call.
```

Tickets: sk-fbr

## Evidence

- The sk-ujc Pi transcript shows the git calls that started together:

| Time (UTC) | Calls started together | Result |
| --- | --- | --- |
| 18:20:50 | `git add`, `git commit` | `index.lock: File exists` |
| 18:21:29 | `git add … && git status`, `git commit` | the commit says `no changes added` |
| 18:21:35 | `git status`, `git commit` | `index.lock: File exists` |
| 18:21:40 | `git commit` alone | succeeds |

- Reproduced in a scratch worktree with the real house-guard check running before each call:
  - add holding the lock: 5/5 lock failures, and `lsof` names the add's PID
  - commit starting before add: 5/5 `no changes added`
  - following the new rule: 0/5 failures of either kind, and a further 20/20 pass first time
- A retry rule was rejected because it hides a lost staged change.
- Gates at df4258c: `scripts/check.py` and `node pi/house-guard/test.ts` pass.

A separate hardening was found and passed to dotfiles as dot-23l: `block-sensitive-commit.sh` writes the index on `commit --all`.

## Merge Danger

**Door:** two-way

**Blast Radius:** builder instructions

One line.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
