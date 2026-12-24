## Summary

`publish` warns that later commits in the build worktree are not in the pull request. `retire` now checks local merges against the merged PR’s `headRefOid` before removing the branch.

```text
published head → local merges only → name each merge and retire
                 other local work → refuse; inspect without moving the branch
```

Each merge must have all other parents in the base and match the tree of the base tip or the PR merge commit.

## Evidence

- **Before:** `test_retire_local_base_merge` published to a scratch bare remote, merged the PR, advanced main and merged it locally. Retire failed at `verify_merged`: `feat/demo tip not merged into main`.
- **After:** One and two local merges retire and print each SHA once. File changes, a buried empty commit, new merge content and unpublished or unrelated parents preserve the branch, worktree and open ticket. `test_quiet_steps` checks the warning immediately after push success.
- `python3 scripts/check.py`: 68 skills, ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 396 tests in 204.363s, OK.
- No app preview: this is a CLI cleanup change exercised in scratch repositories only.

## Merge Danger

**Door:** two-way

The code reverts cleanly; as before, a retired worktree and branch are not restored. Reverting the code cannot restore a retired worktree or branch. The local-merge path checks for other checkouts and deletes the ref only if it still points to the verified SHA.

**Blast Radius:** small

The exception applies only to merged builds with qualifying local merges.

Reported by the docket coordinator on 2026-12-17 for docket-pp0, docket-lqi.5 and docket-lqi.14, which it recovered by hand.

**Not verified:** a real retire with a local merge; the next one in docket is the first. The check is deliberately narrow: a merge whose result matches neither the current base nor the pull request's merge commit is still refused.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
