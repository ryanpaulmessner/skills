## Summary

```text
docket branch --json
  ticket checkout → tickets, briefs, loop, reports, gate receipts and PR source
  code_repo       → build worktree, branch, origin, PR and merge checks
  no code_repo    → existing single-checkout workflow
```

## Evidence

- **Before:** Launch looked for `origin/work` in the ticket repo. Sync tried that repo’s missing origin. **After:** CLI tests with fake docket and real local Git repos create the build beside the code checkout, push only to its bare remote, regate and verify approval, then retire without deleting the ticket repo’s same-named branch.
- `python3 scripts/check.py`: 68 skills, ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 470 tests in 281.299s, OK. `git diff --check` clean. `docket check` valid; unrelated sk-rsv warning.
- No visual change or preview. Real linked output needs a scratch run after docket-uh3 merges. No live GitHub operations or child terminals.

## Merge Danger

**Door:** Two-way for the scripts. Reverting does not undo pushes or restore retired branches.

**Blast Radius:** Dispatch

Merge only after docket-uh3 (docket repo) merges. A wrong checkout could publish or delete the wrong branch. Dispatch validates the checkout and checks worktree ownership before publish and removal.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
