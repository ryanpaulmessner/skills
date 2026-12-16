## Summary

When another round or a retire is refused over an untracked ticket file in a build's worktree, the refusal now says what the file probably is and what the coordinator may do.

```diff
 dirty-worktree refusal (shared by publish, round and retire)
-  dirty worktree: ?? tickets/sk-123.md
+  dirty worktree: ?? tickets/sk-123.md. Possible stray copy: the ticket lives in the main
+  checkout; the coordinator may delete this copy only if the files match.
```

Nothing is deleted automatically and the refusal is not relaxed.

The ticket proposed a line in the brief first. The baseline did not fail: five of five fresh sessions given today's brief ran every docket command in the main checkout and copied nothing, so by the house rule no brief wording was added. In a scratch repo, `docket show` and `docket update` run in a worktree that lacks the ticket fail with "ticket not found" and write nothing, so docket is not the writer. What wrote the two real copies on 2026-12-15 is not known.

## Evidence

- **Before:** the new test failed: the message ended at `?? tickets/demo-1.md`.
  **After:** it passes: exit 2, record unchanged, file contents kept, and no hint once the file is staged. Other untracked files (`tickets/sub/x.md`, `tickets/test.txt`, `other.md`) keep the plain refusal.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → OK (rerun at publish) and 259 tests OK under Python 3.9 (build's run); `scripts/check.py` 0 errors.

**Not verified:** the cause of the original copies. This makes the recovery clear; it does not prevent a copy.

## Merge Danger

**Door:** two-way

**Blast Radius:** message

🤖 Generated with [Claude Code](https://claude.com/claude-code)
