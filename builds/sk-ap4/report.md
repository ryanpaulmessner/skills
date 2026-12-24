## Summary

`launch.py restart <ticket> [--model <provider/model>]` retries the same brief without advancing the round. It requires a gone or finished terminal, no current report and a clean worktree at base, allowing untracked `.pi/` state. It preserves the failed attempt and confirms startup like `start`.

`go`, `start` and `restart` check the provider before creating a worktree or terminal. If Pi cannot run, the launcher warns and continues.

## Evidence

- **Before:** Fake `t9` stayed idle at turn 0 and disappeared. `start` refused “already attempted”; `round --from` refused “mismatched round paths”; `restart` was unknown. `go` created a worktree for an unavailable provider.
- **After:** `test_restart_after_idle_start` confirmed `t10` working on `second/model` with the original brief and the entire first attempt intact. Guard tests cover live and finished terminals, reports, dirt, commits, stale claims, missing providers and an unavailable Pi. The installed Pi listed `openai-codex` and the launcher refused `anthropic`.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 413 tests, OK. `docket check`: valid, 0 errors, 28 legacy skipped. `git diff --check` clean.
- Commit `f03e1587e7a557dee525648ebc15df0174629cf2`. No real test terminals or browser work. The coordinator owns the post-merge `restart sk-e21`; the real loop was not changed.

## Merge Danger

**Door:** Two-way for code. Finish active restarts before reverting: old readers see the first terminal.

**Blast Radius:** Dispatch. Docket rejects duplicate `Model`, `Launch` and `Terminal` fields. The launcher appends `Restart`, optional `Restart model` and `Restart terminal` instead. Docket retains these in `unknown`; dispatch resolves the active values. Consumers of raw docket JSON alone still see the original top-level model and terminal.

## Review notes

Reviewed `50a7cec6f1d122e27d854a25e92faa89d94ea905...f03e1587e7a557dee525648ebc15df0174629cf2` in-session.

- **Standards:** Restart uses the lifecycle table, loop lock and existing startup confirmation. Fixed test isolation: 23 closeout tests exercised the installed Pi under a temporary home; their launcher fixture now fakes `--list-models`.
- **Spec:** No open findings. A separate restart command leaves `round` semantics intact and avoids allocating a second brief without a first report. The check covers providers, not individual model IDs.
- **Risk:** Level 4. In a scratch Git repo with temporary HOME and XDG config/data, `docket doc show loop sk-e21 --json` accepted a copy with the restart lines and returned `launched`. Dispatch read `launched t11 test/other`. Tests verify that an incomplete retry does not reuse a stale terminal and that a subsequent round keeps the model but owns its own terminal. Live Herdr launch deliberately not exercised.
