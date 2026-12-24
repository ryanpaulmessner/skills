# Build report: sk-xr6.71

Commit: `3ad8370e97460f28d31abc7e42ecbbfad4ccc42d` on `fix/sk-xr6.71-closed-design-round`, reviewed against `6538341aac230397d1986f8af09e4bffe7465e00`. Worktree clean.

## Changed

- `skills/dispatch/scripts/closeout.py`: validate all design-round ticket statuses in `check_retire`, before sync or cleanup. A closed ticket requires `--discard-design-branch`. With it, retire skips changes to the closed ticket, reports it as kept closed, and runs the existing cleanup and archive steps. The factory graph and its stage logging are unchanged.
- `skills/dispatch/scripts/test_closeout.py`: added CLI coverage with real Git and fake docket and Herdr. `skills/dispatch/closeout.md` step 3 documents the flag requirement.

## Evidence

- RED: from `skills/dispatch/scripts`, `python3 -m unittest test_closeout.FactoryStageTest.test_discard_design_round_for_a_closed_ticket` reproduced exit 1: `failed at ticket x-1: unexpected status for x-1: closed`, after `check_retire` and `sync_main`. After the fix the same test returned 0, archived the exact prototype tip, removed the worktree, preserved the closed status without updates or notes, and kept the started round's stage at `design` on the graph.
- The no-discard test, `test_closeout.CloseoutTest.test_closed_ticket_requires_discard_before_retiring_a_design_round`, failed when the new flag guard was temporarily removed: the command succeeded and archived the branch. With the guard restored it refuses at `check_retire` with exit 2, names the flag, completes no steps, and leaves the worktree, refs, terminals, and loop untouched.
- Six focused CLI tests passed, including the three named existing tests and the existing `prepare → end` discard test. The full suites passed in both Python versions below. `docket check` returned `valid:true` with no errors and unrelated warnings about existing records and inactive claims.

## Review notes

- **Standards — Ready.** No findings. The status guard stays in the existing retire plan, no new workflow or graph rules are introduced, and the implementation is Python 3.9-compatible. Unrelated retire branches were outside this review.
- **Spec — Ready.** No findings. The CLI tests cover both closed-ticket paths, and the diff is limited to the two allowed Python files and close-out step 3. No change to docket or the factory model.
- **Risk — Ready.** No findings requiring a change. The safety condition is that refusal precedes destructive steps and discard still uses the existing branch/worktree checks. Both new tests exercised the real CLI and real Git (proof level 4). The existing dirty and live prototype protections passed the suite. Live retirement of `docket-xg4.41` was not attempted; docket and Herdr were faked in the CLI tests.

## Final gate

Herdr terminal `t6c7` exited 0. No interactive test sessions were started. The final gate printed:

```text
check_gate sk-xr6.71: ok
gates fix/sk-xr6.71-closed-design-round: ok
```

`builds/sk-xr6.71/gates.json` pins the commit above and records exit 0 for these commands, in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No remaining build work. Publication and live retirement remain with the coordinator.
