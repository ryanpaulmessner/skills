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

**Door:** one-way. Reverting the code cannot restore a retired worktree or branch. The local-merge path checks for other checkouts and deletes the ref only if it still points to the verified SHA.

**Blast Radius:** dispatch. The exception applies only to merged builds with qualifying local merges.

## Review notes

Reviewed 686134e and 02b05eb against 4ec5b6ca. Ready; no outstanding findings.

- Standards: kept the existing closeout steps and CLI test fixtures. Diff check passed.
- Spec: fixed the raw Git error for unrelated parents and updated the exact publish output test. Detached worktree guard unchanged.
- Risk: scratch Git tests exercised branch removal and refusal before cleanup. No live GitHub PR, concurrent ref race or Python 3.9 run. No scratch terminals started.
- Main checkout `docket check` valid; unrelated warning for sk-mdw (claimed, nothing running).
