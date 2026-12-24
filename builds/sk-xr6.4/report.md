# Report: sk-xr6.4, dispatch follows the factory

Status: complete for this build. The ticket closes only after the first real skills build's loop record shows a full log (see "What the end-to-end log must show").

Branch `feat/sk-xr6.4-factory-dispatch`, passing HEAD `262fed717a2c138a5039ac3cbccd176ee182bc99` (base fd3b5d1).

## What changed

**Scripts log their own stage changes and events.** They go through `loop_record.record_stage` and `record_event`.
- `launch.py` has one table, `FACTORY_STEPS`, that maps a procedure and the last logged stage to the stages it logs. Whether a step is allowed still comes only from `factory/factory.yaml` (through loop_record).
- `factory_step` and `factory_event` write the log after the loop lock is released. If the log can't be written, they warn and print the exact `loop_record.py` command to run by hand. They never fail the procedure, because phase 1 refuses nothing.
- Builds with no stage log are skipped: builds launched before this change, and tickets that were never launched. The one exception is `prepare`, which starts the log.

| Command | Logs |
| --- | --- |
| `go` / `prepare` | `select`, `prepare` (nothing if the last stage is `design`: the real build or the next mockup round continues from it) |
| `start` (confirmed), `restart` | `build`, or `design` for a design round. After a design round it logs `design → build` or `design → design`. `restart` logs a `recovery` event first. |
| `go --self` | `select`, `prepare`, then `build` (or `design` for `--design round`) |
| `round` | from `build` or `correct`: `review → correct`. From `review`: `correct`. From `merge-approval` (sent back): `review → build`. From `try-it`: `build`. |
| `resume` | `recovery` event |
| `fallback` | `fallback` event. This covers Pi, and agy (agy only marks the model limited, then still refuses as before). |
| `hold-limit` | `hold` event, only when the build has a stage log |
| `closeout.py publish` | after the gates pass: `review → publish`, plus `try-it` for a visible (marked) build. When the PR is open: `merge-approval`. A failed gate logs nothing, so the fix round reads `review → correct`. |
| `approved <ticket>` | `merge-approval → integrate` |
| `retire` (merged) | `integrate → close-out` after the merge is verified (from `merge-approval` it logs `integrate`, `close-out`, which covers queue and hand-over merges). After cleanup it logs `close-out → end`. |
| `retire` (unchanged, no PR) | `→ end` (abandon) |
| `retire --design-round` | nothing: the build stays at `design` until the pick |

**Ryan's option A (records PR):**
- `publish` no longer copies `builds/<ticket>/loop.md` into the build's PR.
- `loop.md` stays in the main checkout. It is carried by the existing `closeout.py records` PR (closeout.md step 9).
- A later `prepare` of the same ticket rewrites the build fields but keeps every earlier `Stage log` line, so the log stays append-only.

**`loop_record.py`:**
- Open note from PR 191: docket's stage is set before the log append, so a failed append left docket one stage ahead. Retrying that same stage change now appends it without calling `docket stage` again. Any other call is still refused, and the error now names the retry command.
- A stage after `end` starts from `start`, so a ticket's next build logs `start → select` (approved as part of A). `tally` still counts one entry per ticket file; the docstring now says so.

**Prose:**
- `SKILL.md` has a new **Factory** section. The flow (stages, order, entry and exit, gates) lives in `factory/factory.yaml`, and the coordinator follows the current stage's `prompt`.
- Coordinators log by hand only what no script sees: a `needs-coordinator` event, a hand `docket hold`, a coordinator-switch `recovery`, an owner abandon (`--to end`), and steps taken without the scripts. These steps are logged as `off-graph` if the factory has no edge for them.
- They must never set `docket stage` themselves.
- The needs-coordinator rows of the build state table now say to log the event.
- `closeout.md` now opens by saying its steps are the procedures the factory's stages name.
- The design-round "skip steps 4–7 … Stop here" ordering is now a statement that the build waits at `design`.
- `launch.md`, `go-queue.md` (Hold), `recovery.md` and `models.md` each name the logging their commands do.
- "Launch this first, not the real change" is gone (that order is the factory's).

**How closeout.md step 9 now describes it:** "`publish` never carries `loop.md`: its stage log runs past the pull request's Approve, and a push would void it. Each `loop.md` stays local and rides this records pull request, the build's log ending at `end`; a later build of the same ticket appends to it." The rest of step 9 (`records --list`, `records --ticket … --title …`, approval and merge, `sync-main.py`) is unchanged. `--folder builds` carries the loops.

## Evidence

The tests below were written first, and each failed on its assertion before the code was added.

**`test_launch.py`:**
- `test_go_logs_select_prepare_build`
- `test_design_round_start_logs_design`
- `test_go_self_logs_select_prepare_build`
- `test_fix_round_logs_review_correct_then_correct_review`
- `test_restart_logs_recovery_then_build`
- `test_resume_logs_recovery_without_changing_stage`
- `test_fallback_logs_event_without_changing_stage`
- `test_hold_limit_logs_hold_on_a_launched_build_only`
- `test_stage_log_failure_warns_without_failing_the_launch`
- `test_prepare_after_a_finished_build_keeps_its_log_and_starts_from_start`
- `test_real_build_after_a_design_round_logs_design_to_build`

The fake `hc get <coordinator>` now reports `state: live`, and the fake docket now supports `stage` and `show … stage`.

**`test_closeout.py`, class `FactoryStageTest`:**
- `test_publish_logs_review_publish_and_merge_approval`
- `test_build_pull_request_never_carries_the_loop_record`
- `test_failed_gate_leaves_the_stage_for_the_fix`
- `test_approved_merge_logs_integrate`
- `test_retire_after_merge_logs_integrate_close_out_and_end`
- `test_records_pull_request_carries_the_loop_record_with_its_log` (the remote `chore/x-1-records:builds/x-1/loop.md` holds the `close-out → end` entry)
- `test_retiring_an_unchanged_build_logs_abandon_to_end`
- `test_design_round_retire_leaves_the_stage_at_design`

`FactoryStageTest` reuses CloseoutTest's fixtures, and a loop at the end of the file disables the inherited tests. Existing tests changed only where the behaviour changed on purpose:
- `test_publish`: `loop.md` is no longer in the PR.
- `test_records_ride_publish_and_sync`: sync now keeps the unpublished `loop.md`.
- `test_quiet_steps`: the stage lines are now in the output.
- `test_self_closeout`: ignores the foreman `hc get`.

**`test_loop_record.py`:**
- `test_retrying_a_half_written_change_finishes_it`
- `test_a_stage_after_end_starts_a_new_build_from_start`
- `test_tally_counts_a_ticket_file_with_two_builds_once`

The off-graph step by hand was already covered: `test_off_graph_change_is_still_recorded_with_reason`. The CLI path for the hand events (needs-coordinator and hold) was already covered: `test_every_event_is_logged_and_leaves_stage_unchanged`.

**Real-tool probe** in the scratch repo `/tmp/sk-xr64-probe`, with real docket and hc and foreman t2w3:
- `select → prepare → build → end → select` logged `start → select (allowed)` after `end`.
- I then set docket's stage to `review` by hand to simulate a half write. An event was refused with the retry hint. `stage --to review` finished it, and docket showed `review`.
- `tally` and `docket doc show loop` read the record. The log lines show as 6 `unknown`.

**rg for the old stage list:**

```
rg -n "select.{0,15}prepare|prepare.{0,15}(design|build).{0,15}(build|review)|review.{0,15}correct|publish.{0,20}merge-approval|merge-approval.{0,15}integrate|integrate.{0,15}close-out" --glob '!tickets/**' --glob '!builds/**' --glob '!**/test_*' --glob '!*.py' --glob '!docs/specs/**' --glob '!drafts/**' .
```

The only hit is `factory/workers/coordinator/worker.md`. Without the excludes, it also hits:
- the spec and design pack `docs/specs/factory*.md`, which define the list;
- `launch.py`'s `FACTORY_STEPS` table, which names the stages each script logs, not the order;
- an unrelated prose match in `drafts/`.

**Gates**, recorded with `closeout.py gate sk-xr6.4` at HEAD `262fed717a2c138a5039ac3cbccd176ee182bc99`. All exited 0 (`builds/sk-xr6.4/gates.json`):
1. `python3 scripts/check.py` (68 skills, 0 errors)
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` (670 OK)
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` (670 OK)

## What the end-to-end log must show (next skills build, after merge)

In that build's `builds/<ticket>/loop.md`, the `- Stage log:` lines should read in order:
1. `start → select`, `select → prepare` (`launch.py go`)
2. `prepare → build`. The evidence is the build's terminal address, which must equal `Terminal:` and `hc get`.
3. For each fix round: `build|correct → review`, `review → correct`. The evidence is that round's `brief-rN.md`.
4. `→ review`, `review → publish` (plus `try-it` if the change is visible), with evidence `head <sha>`. Then `publish → merge-approval`, with evidence `<PR URL> at <sha>`, which must match the PR and its head.
5. `merge-approval → integrate` from `approved`, with the same URL at the approved head.
6. `integrate → close-out` (evidence: the merged PR URL), then `close-out → end` from `retire`.

Also check:
- Every entry is `graph: allowed`, and `foreman` is the coordinator's address.
- docket's `stage` for the ticket reads `end`.
- Any `fallback`, `recovery`, `hold` or `needs-coordinator` events sit between the stages they happened in.
- The build's own PR doesn't contain `loop.md`. The next `closeout.py records` PR does.
- `loop_record.py tally` counts it as a whole-flow build with 0 off-graph steps.

## Review

**Standards:** the procedure-to-stage mapping is a single data table, and the graph stays in the factory. Prose was moved out, not duplicated. No changes to the factory, docket or Herdr. Both Python versions pass. Nothing open.

**Spec** (sk-xr6.4 and decisions 8, 9, 11, 13, 18):
- Each test listed in the brief exists and passes.
- Events don't change the stage.
- Off-graph steps are logged, not refused.
- The log rides the records PR only.
- No stage or gate was added.
- I raised one disagreement with today's dispatch (where the records PR comes from) and Ryan decided it (option A).

Open by design:
- **Stage timing:** `review` (and `try-it`) are logged when review ends (at `round` or `publish`), not when it starts, because no script runs when the coordinator starts reviewing. Their timestamps mark the verdict.
- **Try-it problem before a PR exists:** it logs `review → correct`, not `try-it → build`.

**Risk:**
- **Persistence:** `loop.md` leaves the build PR, as approved. Copies already on main are untouched. A loop that hasn't been published by step 9 stays local, and `tally` reads the local copies.
- **Concurrency:** stage writes run only after the loop lock is released. The scripts that rewrite the loop (`prepare_round`, `record_model`, `replace_design`, `replace_terminal`, `adopt`) all keep `Stage log` lines.
- **Fixed during review (Important):** at first, publish logged `publish` before its gates ran. A failed gate then left the build at `publish`, and its fix round would have been off-graph. Publish now logs after the gates pass.

Residual risks:
- Rerunning `publish` on an open PR at an unchanged head logs `merge-approval → review → publish → merge-approval` even though the Approve still holds. That rerun is rare, since a body edit changes the head.
- If a retire stops after removing the tree and branch but before the `end` entry, it leaves `close-out`. The next prepare would then log `close-out → select` as off-graph. The warning prints the fix.

Not verified: `launch.py` and `closeout.py` logging against real docket and hc during a live build. That is the end-to-end check above.

## Discovered work (for the coordinator to file)

- docket: `docket doc show loop` lists `- Stage log:` lines under `unknown` (PR 191's second note). It should parse them into a stage-log array. This is a docket change, off limits here.
- Factory or flow: there's no edge for a try-it problem found before a PR exists while the build is still in review. The lazy logging hides this today; decide whether the try-it stage should be logged when a preview is started.
- `skills/flow`, `skills/tickets` and `skills/finishing-a-development-branch` still say "Close out step 6". Those links still resolve, because I kept the numbering, but outside dispatch they are prose about the gates.

## Test sessions

None started. No `hc` terminals to kill.
