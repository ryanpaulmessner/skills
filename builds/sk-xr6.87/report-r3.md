# Build report: sk-xr6.87, round 3

Merge and passing HEAD: `f6272a3fa47b1a9636c5119854c1a4e91aae6207` (`chore(sk-xr6.87): merge main into fix/sk-xr6.87-stuck-credit`). Parents: feature `308ab4b7d17f47f6b52e797c2c0e20ebbd8d2b5a` and cached `origin/main` `758a769be7065fbf3834a63e929ac429a64399a8`. Worktree clean; not pushed.

## What changed

- In `skills/dispatch/scripts/launch.py`, kept the early capacity read and passed main's `permit.identity`. Removed the duplicate at the old location. No changes to main's redemption implementation.
- In `skills/dispatch/scripts/test_launch.py`, gave the limited-Fable `fix_round` fixture a ranked slot ID and asserted ask then redeem. Updated the stranded-grant test to assert redemption before `hc run` with the same `docket.launch` ID. Recovery is a new terminal start and must redeem the existing `step_up` grant under PR 339, not bypass redemption or ask for another slot.

## Evidence and review

- After resolving the text conflict, `cd skills/dispatch/scripts && TMPDIR=/var/tmp nice -n 19 python3 -m unittest test_launch -k stuck -k step_up -k redeem` reproduced both reported failures: missing slot identity, and an obsolete expectation of no redemption. After reconciling the fixtures, the same command ran 27 tests, all passing. It includes the docket-1ph.4-shaped test, which redeems the original `step_up` grant, starts on Sol and logs recovery.
- **Standards — Ready:** no open findings. Fixture identity follows main's ranked grant shape; the conflict resolution touches only the two authorized files.
- **Spec — Ready:** resolved both reported integration failures. The limited-Fable round asks for and redeems `fix_round`; recovery redeems the outstanding `step_up` grant without a new ask.
- **Risk — Ready:** the CLI test verifies the plain recovery grant is redeemed exactly once before `hc run` and the terminal carries its ID; pinned and confirmed-startup recovery tests also pass. No change to receipt or label handling. Live Docket and Pi were not exercised; publication and recovery of the held real ticket remain with the coordinator.

## Final gate

Herdr `t7h9`, `TMPDIR=/var/tmp`, exited 0. No test-session terminals started.

```text
check_gate sk-xr6.87: ok
gates fix/sk-xr6.87-stuck-credit: ok
```

Main checkout `builds/sk-xr6.87/gates.json` records HEAD `f6272a3fa47b1a9636c5119854c1a4e91aae6207` and exit 0 for each command in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```
