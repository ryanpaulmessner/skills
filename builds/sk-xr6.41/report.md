# sk-xr6.41 — Scratch worker launches

## What changed

`launch.py worker --scratch` adds `--label scratch=1` to `hc run` before the child command. Omitting the flag preserves the existing argv and receipt. Build launches and ticket labels are unchanged. `skills/dispatch/launch.md` documents when to use the flag.

The hc contract table now distinguishes the three- and four-label explicit-parent runs. Its probe exercises both counts, and the static scan rejects an unprobed fifth label.

## Evidence

- RED: `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_scratch_worker_adds_the_scratch_label LaunchTest.test_worker_launches_reviewer_as_caller_child`. With the flag parsed but not forwarded, only the new test failed: `('--label', 'scratch=1') not found`. The unchanged-argv test passed.
- GREEN: the same command passed both tests after forwarding the flag, including after the local-main merge.
- Contract RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_hc_calls.py -k test_unprobed_label_count_on_worker_launch_is_rejected` failed with `Lists differ: [] != [...]` before the inventory tracked label count. GREEN: `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_hc*.py'` passed 18 tests, including the scan and the probe against fake hc. No live worker or standalone live contract probe was launched.
- `docket check` in the main checkout returned `valid: true`, with unrelated ticket warnings. `git diff --check` passed; the worktree is clean.

## Review notes

- **Standards — Ready.** No findings. The new boolean controls one argv option, not a lifecycle; no state machine is needed. The contract counts labels only on the explicit-parent form.
- **Spec — Ready.** No findings. The flag is opt-in and fixed to `scratch=1`. Both CLI cases are pinned at the subprocess seam. Build orchestration outside the worker was not changed or reviewed as part of this ticket.
- **Risk — Ready.** No findings. The compatibility fact is that a caller omitting `--scratch` sends the same argv and gets the same receipt. The fake-hc CLI test checks both (proof level 4). Existing scratch filters were not changed; no live Herdr verification was performed.

## Final gate

Feature commit: `4c0d9a472d961def530198792ac76f788fc17449`. Merged local main `6538341aac230397d1986f8af09e4bffe7465e00` as requested. Passing HEAD: `49d471a44d7f4fce9477074193b941a404611b1b`.

`closeout.py gate sk-xr6.41` ran from the main checkout in scratch terminal `t624`, with these `--gate` arguments in order:

```text
python3 scripts/check.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Terminal output (exit 0):

```text
check_gate sk-xr6.41: ok
gates feat/sk-xr6.41-worker-scratch: ok
```

`builds/sk-xr6.41/gates.json` records exit 0 for all five commands. Neither of the known old-base failures reproduced. No fresh agent test sessions were started. Nothing remains in the build scope; publication belongs to the coordinator.
