# sk-f6d report: dispatch suite runs in parallel

Status: complete. Commits `81b9e0b` and `e375aef` on `perf/sk-f6d-gate-time` (worktree `~/dev/utils/f6d-gate-time`). Not pushed, no PR, no merge. Not user-facing: no `## Try it`.

## What changed

- `skills/dispatch/scripts/run_tests.py` (new, stdlib, Python 3.9 compatible): runs each `test*.py` in the folder as its own `python -m unittest <module>` process, up to `cores // 4` at a time (4 here), largest modules first. Prints the total `Ran N tests`, prints full output of failing modules, exits 1 on any failure.
- `skills/dispatch/scripts/test_run_tests.py` (new, 7 tests): counts and failure propagation, import errors, no-module error, the jobs default, module order, `-j`.
- `AGENTS.md` (the 3.9 check line in Rules; `CLAUDE.md` is a symlink to it) names the new command.
- `skills/dispatch/brief-template.md`: one Done-when line naming the house suite command.

No test was deleted, skipped or weakened. The 682 existing tests are unchanged; 7 new ones were added (689 total).

## Evidence

### Before and after, same commit (`e375aef`)

Each run is the four Done-when gates in order: `verify-factory-stage-log/check.py`, `scripts/check.py`, the system suite under `nice -n 19`, and the 3.9 suite under `uv run --python 3.9 --no-project`. Before uses `unittest discover`; after uses `run_tests.py`. Runs alternate before/after. Load is the 1-minute average at start (16 cores).

| Run | Before (discover), wall | Load at start | After (run_tests), wall | Load at start |
|---|---|---|---|---|
| 1 | 889.7 s | 6.54 | 402.8 s | 4.09 |
| 2 | 911.9 s | 5.33 | 420.2 s | 7.80 |
| 3 | 853.8 s | 5.41 | 388.1 s | 4.06 |
| **Median** | **889.7 s (14.8 min)** | | **402.8 s (6.7 min)** | |

Median is 55% lower. All six runs exit 0, each suite run reports `Ran 689 tests`. Recorded gate (below) at the same commit: system suite 204 s, 3.9 suite 193 s.

Single-run side measurements, same method (`/tmp` timing runner, not committed):

- Serial system suite at `5bf0c99` (before my change): 478 s wall, 682 tests OK. Per-module: `test_closeout` 226 s, `test_launch` 182 s, `test_coordinator_start` 37 s, `test_go_state` 11 s, the rest under 6 s each.
- Serial 3.9 suite at `5bf0c99`: 413 s, 682 tests OK.
- Parallel system suite (`nice -n 19`) at `81b9e0b`: 207 s, 689 OK. Without nice: 209 s. Parallel 3.9: 202 s, 689 OK.

Top 20 slowest tests (system Python, serial, `5bf0c99`):

```
14.15 test_closeout.CloseoutTest.test_design_publish
11.59 test_closeout.CloseoutTest.test_approved_failed_lookup
10.43 test_launch.LaunchTest.test_main_checkout_busy_before_prepare_and_start
 9.04 test_coordinator_start.CoordinatorStartTest.test_issue_deadline_includes_lock
 9.03 test_coordinator_start.CoordinatorStartTest.test_issue_deadline_after_run_reports_address
 6.97 test_closeout.CloseoutTest.test_approved_refusals
 5.39 test_closeout.CloseoutTest.test_second_change
 5.37 test_closeout.CloseoutTest.test_closeouts_serialize_and_sync_times_out
 4.45 test_launch.LaunchTest.test_round_rechecks_claim_and_capacity
 4.07 test_closeout.CloseoutTest.test_corrected_body
 3.95 test_launch.LaunchTest.test_design_approval
 3.53 test_closeout.CloseoutTest.test_round_to_publish
 3.40 test_closeout.CloseoutTest.test_publish_waits_for_brief_ask_lock_at_pull_request
 3.30 test_closeout.CloseoutTest.test_fix_round
 3.29 test_closeout.CloseoutTest.test_named_design_publish
 3.03 test_closeout.CloseoutTest.test_launch_to_closeout
 2.84 test_closeout.CloseoutTest.test_review_survives_failed_push_until_next_round
 2.70 test_closeout.CloseoutTest.test_gate_timeout_sigkills_stubborn_group
 2.57 test_closeout.CloseoutTest.test_design_publish_asks_docket_to_check_the_posted_body
 2.52 test_launch.LaunchTest.test_fallback_refuses_quotes_stale_evidence_holds_and_missing_current_model
```

The slow tests are subprocess-heavy: each call runs fake `git`, `docket`, `hc` and `gh` stubs, so cost scales with call count rather than sleep time. 144 tests take over 1 s and together account for 286 s of 478 s.

## Options measured and decisions

- **Parallel test processes: kept.** 478 → 207 s (system), 413 → 202 s (3.9). The gain is about 2.3x per suite. Module-level parallelism needs no test changes.
- **Gate niceness: kept `nice -n 19`.** Dropping it made no difference when the machine was not saturated (209 s vs 207 s, one run each). I did not measure under heavy contention, where niceness matters most for other builds, so I kept the house rule.
- **3.9 once at publish instead of every build gate: not done.** The 3.9 check is in this brief's Done-when, and parallelism already brings it to about 200 s. Moving it would weaken the per-build check for a smaller gain.
- **Split slow tests: not done.** The top 20 are spread across the two big modules, and parallelism already halves the wall time. Splitting would be churn for a smaller gain than the runner gave.
- **uv 3.9 env caching: not done, not measured.** `uv run --python 3.9 --no-project` adds little overhead on top of the suite itself; I did not isolate it.

## Review notes

Diff reviewed against `5bf0c99`: Standards, Spec, and Risk (shared config, concurrency, public commands). Run in this session, no subagents.

- **Standards:** Clean. Stdlib only, 3.9-compatible (ran under `uv run --python 3.9`), repo style. No fixes needed.
- **Spec:** Met. Median gate time 55% lower on the same commit; both interpreters pass; no test removed or weakened; Done-when gates pass at HEAD.
- **Risk, fixed or checked:**
  - Parallel modules sharing state: each module sets its own temp `HOME` (`test_ask`, `test_closeout`, `test_launch`, `test_go_state` use temp dirs or `HOME=` in the subprocess env); no test binds a socket or fixed port (grep: none). Verified by three green parallel runs.
  - Non-identifier module names like `test-foo.py`: fail under both `discover` and `run_tests.py` (import error), so behavior matches. Not changed.
  - Open, same as before: no per-module timeout. A hung test hangs the gate, as it did under `discover`.
  - Open: speedup measured on load averages 4–8 (16 cores). Under heavy contention with 8 other builds, the gain may differ. I did not test that.
- **Process:** The `tdd` red step was skipped: I wrote the runner and its tests together and saw them pass, rather than watching them fail first.

## Commits

- `81b9e0b` dispatch: run suite modules in parallel with run_tests.py
- `e375aef` docs: name run_tests.py as the house suite command

## Gates

Recorded with `closeout.py gate sk-f6d`, from `~/dev/utils/skills`, at HEAD `e375aef1ef2158bc8283fd484cb6cf9093019fdb` (base `2369424`). Written to `builds/sk-f6d/gates.json`:

```
python3 .claude/skills/verify-factory-stage-log/check.py
python3 scripts/check.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
```

Output: `check_gate sk-f6d: ok` and `gates perf/sk-f6d-gate-time: ok`, exit 0. Suite runs: `Ran 689 tests ... OK` on both interpreters.

Also run: `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`: 20 tests, OK.

## Remaining work

None in scope. Ticket `sk-f6d` stays `in_progress`; the coordinator closes it. No new tickets are needed (the open items above are notes, not follow-up work).

## Cleanup

No Herdr terminals or child sessions were started. Nothing to `hc kill`. Timing scripts are in `/tmp/sk-f6d/`, outside the worktree.
