# sk-xr6.57 build report

## What changed

- When `closeout.py retire --design-round --discard-design-branch` archives a design round still logged at `prepare`, it logs the existing `prepare → end` transition. The ticket stays open. Its next prepare starts a new build with `start → select → prepare`. A round already at `design` still waits at `design` after retirement. No factory edges or retirement proofs changed.
- Added a CLI regression and updated the stage-log model and generated tables. Removed only finding E's known entries; finding D remains untouched. A new mutant dropping the transition reproduces E.

## Evidence

- RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_preparing_again_after_retiring_an_unconfirmed_design_round_stays_on_graph` failed on `('prepare', 'select', 'off-graph')` after a failed startup with a recorded terminal, discard retirement and re-prepare. GREEN: the same command passed.
- On final HEAD, four focused CLI tests passed: the new regression, discard retirement at `design`, prepared-only retirement, and launch after a design pick. The test runs real `launch.py` and `closeout.py` in a temporary Git repo and fakes outside commands.
- TLC reported all four finding-E lines `GONE` before removing them from the known list. After the removal, `check.py` reported only finding D. All 18 mutants were caught; dropping `('retired design round', 'prepare')` produced `NoFaults | OnGraph | build is prepared | logs prepare -> select`.

## Review findings

- **Standards — Ready.** No Critical or Important findings. The existing stage table owns the transition; closeout invokes it only after archive succeeds. The regression locks the observable log rather than a private call. Declined to judge unrelated dispatch plans.
- **Spec — Ready.** No Critical or Important findings. The scope is the discarded round at `prepare`, using the existing end edge. Confirmed rounds retain `design`; design proof checks and finding D are unchanged. Declined to judge any change to finding D (sibling ticket).
- **Risk — Ready.** No Critical or Important findings. The persisted log uses the existing `end` format and the existing next-build boundary; no new schema. Level 4 proof: the focused CLI tests verified both the new end/reset path and preservation of `design`. Forced process termination between archive and stage logging remains outside the model; ordinary stage-write failure uses the existing recovery path and was included in the TLC one-fault run. No live Herdr startup failure was induced; CLI tests use the suite's fakes.

## Final gate

- Fix commit: `2ad4336c048c0fd16e9439a8b4ca575ff1919cd0`
- Passing HEAD: `23c13fb215e277797357ac9b8ac8894bd3ef281b` (includes local main `b2dfd46f6263d709dd4821e8eef1d1f0f6f1d40a`)
- Herdr gate `t5t8` exited 0: `check_gate sk-xr6.57: ok` and `gates fix/sk-xr6.57-unconfirmed-round-retire: ok`. Receipt: `builds/sk-xr6.57/gates.json` in the main checkout. All seven commands recorded exit 0, in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

`docket check` in the main checkout reported valid, with unrelated ticket warnings. The worktree is clean. No remaining work for this ticket; the skill-wide sync marker was not advanced because this build did not review the intervening changes outside its scope. No preview or browser evidence was required. Terminals started: model preflight `t5t2`, final gate `t5t8` (both exited); no interactive test sessions.
