# sk-xr6.46 build report

## Changed

- Row 34 now names `--keep REASON --abandon`. The flag describes the runner action and makes the no-ask form explicit. It requires an existing `end` in both the loop and Docket. It keeps tickets open, preserves existing asks and holds, creates neither, and skips retire's stage writes. Existing `--step`, `--question` and `--waits-on` behaviour is unchanged.
- Retirement still checks the worktree, branch, and terminals. A build with no terminal can retire from `prepare → end`, just as a prepared-only build could retire from `prepare` before. An unpublished commit or live child still blocks retirement. This flag does not replace the separate design-round retirement path.
- A `hold-recovery` event links a recovery agent address to an earlier hold by its one-based `Stage log` row index. It appends under the existing loop lock, not by rewriting the hold. Repeating the same link does not append twice; it refuses a different address for the same hold.
- The TLA+ model now covers the runner's successful end write followed by retirement with no stage write. The added wildcard mutant catches loss of the runner's edge to `end`. The generated stage tables did not change. I left `Restart` and the wider model sync marker alone.

## Foreman commands

Run in the ticket repo's main checkout, with `D` set to the dispatch scripts directory. `REASON` is the owner's abandonment reason. Proceed to retire only once `end` is recorded; if it is already recorded, do not call `stage` again.

```sh
python3 "$D/loop_record.py" stage "$T" --to end --reason "$REASON" --evidence "$EVIDENCE" --foreman "$RUNNER"
python3 "$D/closeout.py" retire "$T" --keep "$REASON" --abandon
```

After recording the hold and launching the worker:

```sh
python3 "$D/loop_record.py" event "$T" hold-recovery --foreman "$RUNNER" --hold-index "$N" --recovery "$ADDRESS"
```

`N` is the hold's one-based position among **all** `- Stage log:` lines in `loop.md`, including older builds, events and checks. Do not count `- Runner:` lines. The receipt is `kind: "event", event: "hold-recovery", hold_index: N, recovery: ADDRESS` plus the usual event metadata. A reader applies `recovery` to that earlier hold, not the latest hold. Python's `loop_record.read_holds(text)` does this without altering `parse_stage_log`'s raw rows. Docket `doc show loop --json` exposes the complete receipt in `stage_log[].raw`.

## Evidence and review

- **RED → GREEN, retire:** `cd skills/dispatch/scripts && python3 -m unittest test_closeout.FactoryStageTest.test_retire_keep_abandon_reuses_runner_end_without_an_ask` failed before the fix with `unrecognized arguments: --abandon` (exit 2, expected 0). The same test passed after the fix. `python3 -m unittest -k abandon test_closeout` then ran 8 tests, all passing. The fixture uses real Git and fake Docket, hc and gh.
- **RED → GREEN, receipt:** `cd skills/dispatch/scripts && python3 -m unittest -k test_hold_recovery_links_an_address_without_rewriting_the_hold test_loop_record` failed before the fix with `unrecognized arguments: --hold-index 2` (exit 2, expected 0). The same test passed after the fix. `python3 -m unittest -k hold_recovery test_loop_record` ran 4 tests, all passing, including a read through real Docket in a scratch repo.
- **Standards — Ready.** The retire effect order is unchanged; the new form adds guards to the existing plan. The linked event uses the same locked append path as ordinary events. No Critical or Important findings. No review of unrelated `sk-xr6.45` changes brought in by the clean local main merge.
- **Spec — Ready.** Both CLI seams match the brief. The merged-branch regression proves abandon does not run the ordinary retire path that releases the existing PR wait. The prepared-only regression proves the pre-existing no-terminal exception still works after row 34 writes `end`. No Critical or Important findings. Typed owner facts remain `sk-xr6.48`.
- **Risk — Ready, proof level 4.** The new flag bypasses owner-record and stage writes, not artifact checks: tests with a live child and an unpublished commit refuse and leave artifacts in place. Hold-link validation and retry deduplication run under the append lock; the CLI tests link the earlier of two holds, reject missing and conflicting links, and compare the original bytes. No Critical or Important findings. This did not exercise overlapping retire and launch calls, which the stage-log model also does not cover.
- `docket check` in main returned `valid: true`, no errors, with existing warnings about unpublished records. `git diff --check` passed against the requested base. No browser work or test agents. Command terminals `t5nx` (pre-commit verifier) and `t5nz` (final gate) both exited normally.

## Commits and final gate

- Implementation: `8e37db6284f280970ea5f96c4b8f8757e1474d90`.
- Passing HEAD: `a6250b1708d39369696809a13674c8899ed1273c` after merging local main `07ac1ce87acdef92ee3ef9590092029100a8d27b` at the coordinator's request. Worktree clean.
- The pre-commit model check found zero rule breaks (826 NoFaults states and 3,115 OneFault states). All 16 mutants were caught.
- Final `closeout.py gate` ran from `~/dev/utils/skills` under `nice -n 19` in `t5nz`. `hc wait t5nz` returned exit 0. Output:

```text
check_gate sk-xr6.46: ok
gates fix/sk-xr6.46-abandon-retire: ok
```

`builds/sk-xr6.46/gates.json` records this HEAD and exit 0 for all seven commands, in order:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

## Remaining / not verified

No remaining work in this build. Foreman still needs to call the new forms and fold the receipts during reconstruction; its checkout was read-only here. No live owner-abandon or recovery-worker launch was attempted. Expect parser overlap when `sk-xr6.35` lands; retain both retire forms.
