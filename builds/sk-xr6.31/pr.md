## Summary

A build whose terminal died mid-work can be restarted with one command, and its work is kept. Docket's case (docket-p9m.14) had moved past its base and left uncommitted files, and every route refused it.

```diff
 launch.py restart <ticket>            (no live build, no report)
-  HEAD != recorded Base SHA           → refused
+  HEAD descends from Base SHA         → fresh session in the same worktree; loop.md gains "Restart HEAD" (base unchanged)
+  HEAD diverged                       → still refused
-  dirty worktree                      → refused
+  dirty worktree                      → kept in place; brief gains a generated "Restart worktree" list of the files
-  grant for another job               → refused
+  grant for another job               → refused, naming: docket slot ask <ticket> <job>
 recovery.md
+  terminal gone, work in worktree → restart from the main checkout
```

The build keeps dirty work in place rather than stashing it, because a stash and restore could race a new builder that's already writing.

Tickets: sk-xr6.31

## Evidence

- **Before:** CLI tests (real git, fake docket and Herdr) hit three refusals:
  - `worktree HEAD differs from recorded base`
  - `dirty worktree`
  - a wrong-grant refusal with no ask command
- **After:** 21 restart tests pass. A second restart replaces the file list instead of adding to it.
- **Recovery docs:** 3 of 3 fresh Sol sessions found the command and saw that work is kept.
- **Gates:** all pass, run in their own terminal:
  - `scripts/check.py`
  - the stage-log check
  - the dispatch suite, on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** restart

Restart never changes the branch, index or files, and it proves ancestry before it launches.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
