# sk-xr6.55 — Reviewed reports no longer count as unreported

## What changed

`skills/dispatch/scripts/go-state.py` removes a stopped build from `unreported` if an already-read Docket capacity snapshot shows a pending `fix_round` for that ticket, or if its current report has a strictly newer review file for the same round. That includes a PASS review waiting to publish behind a conflicting sibling PR. The review-file check needs no capacity call. A resume wait, an untyped wait, a review for another round, a stale or same-age review, and a report with neither fact do not clear the entry. The new filters run after research send-back detection so that output is unchanged. `skills/dispatch/go-queue.md` documents when a report stays off the list.

## Evidence and gates

- RED: `python3 skills/dispatch/scripts/test_go_state.py GoStateTest.test_pending_fix_round_is_not_unreported` listed `a-1` alongside the resume and no-ask controls. The review-file test also failed first for both `report.md` and `report-r2.md`. Reversing the mtime comparison reproduced the PASS-review failure.
- GREEN: `nice -n 19 python3 skills/dispatch/scripts/test_go_state.py` passed 63 tests on the fix before base merges. The CLI tests exercise the full board and legacy paths, make a second capacity call fail, and preserve the owner's research send-back. The first full gate found a compatibility regression on ID-only board rows; after the fix, `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p 'test_closeout.py' -k test_running_publish_is_not_unreported` passed. `docket check` reported valid, no errors, and unrelated existing ticket warnings.
- Final receipt: `builds/sk-xr6.55/gates.json` records exit 0 for all five commands, in this order, on `fc88203c0e89ed3d52b5e88ded81a3cb98c24997` (contains main `db165e140dea7e5c70ac310bcccfe84dcb186aaa`):

  1. `python3 scripts/check.py`
  2. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  3. `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  4. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  5. `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`

  `closeout.py gate` in Herdr `t5w4` exited 0:

  ```text
  check_gate sk-xr6.55: ok
  gates fix/sk-xr6.55-reviewed-not-unreported: ok
  ```

  Herdr gate terminals, all exited: `t5sm` (initial failed check), `t5t0` and `t5tn` (earlier passing heads), `t5w3` (main checkout lock busy; no gates ran), `t5w4` (final pass). No test agent sessions or previews.

## Review notes

- **Standards — Ready.** The three changed files are within scope, Python 3.9 gates passed, and `git diff --check db165e1...HEAD` passed. The original brief base was `07ac1ce87acdef92ee3ef9590092029100a8d27b`; the only whitespace warnings against that base after the merges were inherited diff context in `builds/sk-xr6.49/model-update.patch`.
- **Spec — Ready for the coordinator-approved scope.** The pending fix round and newer same-round review cases are covered, including a PASS without an ask, and no other board fields change. Fixed an Important finding: the first version could suppress a research send-back; its regression test now exercises the unchanged send-back result. The queue-only background case is the separate Docket follow-up below.
- **Risk — Ready.** Existing publishing locks, review markers, and research verdict handling remain in place. Fixed an Important finding: rows lacking a report path must stay unchanged instead of making the CLI exit 1. The existing publishing-lock integration test reproduced it and passed after the fix. Review and report mtimes are compared only on regular files in the canonical ticket directory; absent or unreadable evidence does not clear a report. The actual Stop hook was inspected read-only, not run in a live coordinator turn under load.

## Remaining work: typed waits on background reads

The installed `stalled-go.py` calls `go-state.py` without `--grants`. Docket's `stalled --json` currently labels a `waiting_for_slot` row but drops its job kind. A build with only a pending `fix_round` and no newer review file can therefore still appear in the background output. This branch neither adds a capacity call nor reads Docket's private journal.

Proposed Docket contract: add an optional top-level `slot_waits` to `docket stalled --json`, as a scoped array of `{ "ticket": "…", "job": "fix_round" }` rows from the standings snapshot already read by `stalled`. Use the existing `JobKind` wire values (`new`, `design_round`, `fix_round`, `resume`, `step_up`, `after_pick`, `self`); emit only `Standing::Waiting`, not live grants. A top-level list also covers a waiting job whose `tickets[].accounted.kind` is overridden by another state. `go-state.py` should use just `stalled.slot_waits[*].ticket` where `job == "fix_round"` in its final `unreported` filter, alongside any typed capacity evidence it already has. The hook should continue reading `go-state.py`'s filtered `unreported`; it needs no second queue read for reports.

The currently installed hook's `not_queued()` is **not** redundant: it runs on the separate `Stalled Go tickets` section, not `Unreported builds`, and also handles live grants. Any report-specific re-filter would be redundant for facts already handled by `go-state.py` and wholly redundant for pending fixes once the Docket contract lands.

## Commits

- `75ed31a` — filter reviewed builds from `unreported`.
- `e35bb44` — preserve report rows without a path.
- `921ef68` and `fc88203` — local merges of the coordinator-pinned base tips. The final gate ran at `fc88203`.
