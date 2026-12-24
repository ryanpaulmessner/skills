## Summary

`launch.py restart <ticket> [--model <provider/model>]` retries the same brief without advancing the round. It requires a gone or finished terminal, no current report and a clean worktree at base, allowing untracked `.pi/` state. It preserves the failed attempt and confirms startup like `start`.

`go`, `start` and `restart` check the provider before creating a worktree or terminal. If Pi cannot run, the launcher warns and continues.

## Evidence

- **Before:** Fake `t9` stayed idle at turn 0 and disappeared. `start` refused “already attempted”; `round --from` refused “mismatched round paths”; `restart` was unknown. `go` created a worktree for an unavailable provider.
- **After:** `test_restart_after_idle_start` confirmed `t10` working on `second/model` with the original brief and the entire first attempt intact. Guard tests cover live and finished terminals, reports, dirt, commits, stale claims, missing providers and an unavailable Pi. The installed Pi listed `openai-codex` and the launcher refused `anthropic`.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 413 tests, OK. `docket check`: valid, 0 errors, 28 legacy skipped. `git diff --check` clean.
- Commit `f03e1587e7a557dee525648ebc15df0174629cf2`. No real test terminals or browser work. The coordinator owns the post-merge `restart sk-e21`; the real loop was not changed.

## Merge Danger

**Door:** two-way

Finish active restarts before reverting: old readers see the first terminal.

**Blast Radius:** medium

Every coordinator launches through `launch.py`, and `go` and `start` now run `pi --list-models` first. Docket rejects duplicate `Model`, `Launch` and `Terminal` fields. The launcher appends `Restart`, optional `Restart model` and `Restart terminal` instead. Docket retains these in `unknown`; dispatch resolves the active values. Consumers of raw docket JSON alone still see the original top-level model and terminal.

The case behind it: sk-e21 launched on a model pi has no login for here and could not be restarted (2026-12-17). Its record is left as it is; the coordinator runs `launch.py restart sk-e21` after this merges, as the first real use.

**Not verified:** a real restart; sk-e21 is the first. The provider check looks at providers, not individual model names.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
