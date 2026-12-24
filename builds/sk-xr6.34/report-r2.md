# sk-xr6.34 — Merge round

Merged cached main `db165e140dea7e5c70ac310bcccfe84dcb186aaa` into the feature branch at `6c6812bd72d32ae4ad403bc7c9cfc6ea69262581`. The worktree is clean. No fetch, push, or PR.

## What changed

Resolved the four conflict blocks in `skills/dispatch/scripts/launch.py`. Main's `<ticket id>-<slug>` guard, granted-pickup claim, and design fix-round handling remain in place. `prepare --from` still checks the ranked `after_pick` grant before writing, including main's retirement advice, but does not redeem or start a turn. `start` redeems that grant once; `go` can redeem before creating a worktree at the returned tip. Checked self starts continue to redeem as self. Existing tests were retained; the interrupted-self fixture now uses a valid build name. A new split-path test checks no redemption or spawn at prepare, one redemption at start, and the granted-pickup claim.

## Evidence and review

- **Standards:** The merge keeps `LaunchPermit` as the only redemption path. The split prepare check and the actual start remain separate. The three-dot diff against the brief's original base imports whitespace in main's `builds/sk-xr6.49/model-update.patch` (unified-diff context lines); `git diff --check db165e1...HEAD` passes. `docket check` was valid with existing ticket warnings.
- **Spec:** 44 focused tests passed during conflict resolution and eight reran after the final preparation adjustment. Both full Dispatch suites passed on the merged head with no conflicting test expectations. `closeout.py` still routes tip-merge send-backs through `launch.py round`. No change to which paths redeem; factory helper children remain outside ranked ticket starts.
- **Risk:** Re-read shipped `docket slot --help`, `slot redeem --help`, `slot launch-failed --help`, and `capacity --help`. The installed Docket (`0.1.0`) matched in a real scratch Git repo with fake Herdr and forge: `capacity --json` returned a numeric `admission.id`; `slot redeem <ticket> <job> <id> --json` returned `launch.admission.tip` and the same ID under `capacity.launching`; proved no-start returned `waiting`; `--self` returned `running`, `job=self`, and top-level `admission`. No real grants were read or redeemed, and enforcement was not enabled. No live production launch was attempted.

## Final gate

`t5w8` exited 0 at `6c6812bd72d32ae4ad403bc7c9cfc6ea69262581`. `builds/sk-xr6.34/gates.json` records all seven commands, in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

```text
check_gate sk-xr6.34: ok
gates feat/sk-xr6.34-grant-redeem: ok
```

No interactive test sessions or previews were started. Coordinator review and publication remain.
