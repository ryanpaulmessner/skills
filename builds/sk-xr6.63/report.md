# sk-xr6.63 build report

## What changed

- `skills/dispatch/scripts/launch.py`: `go` and `prepare` reject names Herdr would refuse on syntax, before any slot action or worktree, branch, or loop creation. For a 33-character name, both exit 2 and report the 32-character limit and actual length. The existing `<ticket id>-<slug>` rule remains in place.
- `skills/dispatch/SKILL.md`, `skills/dispatch/launch.md`, and both commands’ `--help` state that the limit applies to the full name.
- No rename command. Up-front validation prevents new bad records. Legacy recovery would need synchronized changes to `loop.md` and the active brief, coordination with `start`, collision checks, and handling for records already marked `Launch: attempted`. A few lines changing the name cannot safely cover those cases. No existing records were changed; any legacy bad name still requires coordinator recovery.

## Evidence

- Live `hc run` refused the 33-character example and accepted the corresponding 32-character example. It also refused an empty name, uppercase, a leading dot, and the ID-shaped `t7`; a digit-led name with an underscore and dot worked. The existing ticket and slug checks already require an alphanumeric start and a hyphen, so no separate ID parser was needed.
- RED: `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_prepare_refuses_build_name_over_32_characters_without_preparing` (original test name) failed `0 != 2`, with `Preparing worktree (new branch 'feat/too-long')` and stage changes. The uppercase and non-ASCII ticket-prefix cases also reproduced `0 != 2` before the character check.
- GREEN after merging main: seven focused `test_launch.py` tests passed, covering 32 characters accepted, 33 refused by `prepare` and both `go` modes without side effects, invalid ticket-prefix characters, name forwarding to `hc run` and `herdr.space`, and main’s grant redemption paths. Five lookups confirmed the help and documentation wording.

## Review

- **Standards:** Ready; no findings. The guard is shared at the CLI boundary, uses a single length constant for validation and help, and adds no lifecycle state.
- **Spec:** Ready; no findings. Boundary and no-side-effect tests cover the ticket; legacy rename was omitted under the brief’s size condition. No product UI or out-of-scope file changes relative to the merged base.
- **Risk:** Ready; no findings. The safety fact (level 4) is that the new checks run before preparation or admission, and a valid name still passes through unchanged. The CLI tests proved both. The existing live name collision check and persisted record format are unchanged. No legacy rename was run or verified.

## Final gate

Patch `b7bd8080ce907c115431520fa6d61ea374de798f`; tested HEAD `4b589371e53b14b93cd1b1ec4462ff580241d4a9` merges coordinator-directed main `bc7d9a408676549efa7047d61cb4af31eeca9c5f`. The worktree is clean. The first gate on the old base failed only `test_gate_timeout_sigkills_stubborn_group` (see `gate-fail-1.log`). The coordinator identified the old inner timeout runner / new outer subreaper mismatch. Merging main brought in its fix and preserved main’s grant behavior; no ticket-specific edits to `closeout.py`.

Ran `closeout.py gate sk-xr6.63` from the main checkout in Herdr `t61c`, with the gate process niced and these exact `--gate` commands in order:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
3. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
4. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
5. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

Terminal exited 0: `check_gate sk-xr6.63: ok`, `gates fix/sk-xr6.63-name-limit: ok`. `builds/sk-xr6.63/gates.json` records all five exits at the tested HEAD. Per coordinator direction, publication will absorb the later main tip and re-gate.

No agent test sessions or previews. Finished scratch terminals for retirement: `t607`, `t608`, `t609`, `t60b`, `t60c`, `t60d`, `t60f`, `t60g`, `t60m`, `t61c`.
