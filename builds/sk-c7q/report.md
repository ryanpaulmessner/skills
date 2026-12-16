# sk-c7q — live fix rounds

Commit `3b92d6bb4f9dabaa761cb29c9cfe9dc0b737b051` on `fix/sk-c7q-live-round`. Only `skills/dispatch/scripts/launch.py` and `test_launch.py` changed. No push, PR, real test terminals or child agents.

`round` checks the recorded build's address, name, worktree, ticket label and native status. `start` rechecks ownership and sends the filled brief once to an idle/done build without reserving another slot or repeating sibling holds. A working build refuses as mid-turn. A finished build still launches in the same worktree. No command syntax or loop schema change.

## Evidence

Red: the new idle CLI test exited 2 at `round` with `launch: inspect recorded terminal: hc get t9`. Green: 19 focused round tests passed. The fake CLI verifies one exact send, no run, the r2 report path, Fix rounds: 1, same terminal, refusal at both mid-turn checks, retry after exit 9, and finished-terminal relaunch.

## Standards

Ready. No open findings. The state-machine-skeleton principle guided the live/gone effects in the existing lifecycle table (`launch.py:360–362`); no second launcher. Reviewed against `408db5840077fcb735f4d3eabf02a51c5c7def43`.

## Spec

Ready. Fixed the original refusal and the subsequent `turn_ended` pickup refusal for the verified continuation. The CLI tests exercise `round`, `fill` and `start` with fake hc/docket. No outstanding requirements.

## Risk

Ready. An earlier completed turn could falsely confirm startup: `launch.py:403` now compares against the pre-send counter. `test_launch.py:198` proves unchanged done/4 waits for done/5. A refused send leaves the launch marker unwritten; successful delivery records the attempt before confirmation, preventing a second start (`test_launch.py:174`). As with manual sends, delivery and file writes are not atomic: inspect the terminal before retrying an ambiguous transport failure. Real session behavior was not exercised per brief. No open Critical or Important findings.

## Final gates

- `nice -n 19 python3 scripts/check.py` and Python 3.9 equivalent: `68 skills, always-on ~2469/2500 tokens, 0 errors` each.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 288 tests in 153.493s`, `OK`.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 288 tests in 119.501s`, `OK`.
- `git diff --check` clean. Main checkout `docket check`: valid, no errors, 28 legacy skipped; warnings for sk-cj7 and sk-f20 (claimed, nothing running).

Remaining: coordinator review, publication and ticket close. No test terminals to retire.
