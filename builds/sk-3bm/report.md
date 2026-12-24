# sk-3bm — Merge queue and shared checkout lock

## Changed

- `skills/dispatch/scripts/closeout.py`: scoped sessions use `hand-over <ticket>` instead of `approved` or `queue`. The durable note pins the URL and head. A single plain `hc send` prompts the unique live repo coordinator, if present. `queue` lists approved builds; `queue --gate` tests each against the fetched base plus earlier passing heads, rerunning the combined set of checks in detached worktrees. Failed trials leave a ticket note and log and prompt the live initiative owner, or fall back to the repo coordinator. Only passing heads get printed merge commands. The script never merges on GitHub or moves a reviewed head. Retiring a scoped build prints the README reminder when its last sibling closes.
- `merge_queue.py`: the state-machine-skeleton table orders verification, admission, trial, advancement and send-back effects. Docket v1 `pull show --json` has no time. As agreed with t75, the exact live verdict remains mandatory. Only for ordering, `approval_time` reads `.git/docket/approvals/<owner>/<repo>/<number>/<head>.json` (tracked checkout, no writes). Exact fields: integer `version: 1`, matching `pull` URL and `head`, `by: owner`, `source: window`, `at` RFC3339 with up to nine fractional digits. Missing, malformed or mismatched receipts refuse the queue. Confirmed against docket-core `pull/receipt/store.rs` and `receipt.rs`.
- `ask.py`, `launch.py`, `sync-main.py`, `closeout.py`: bounded flock on the Git common directory's `objects` directory. This stable inode creates no files for `records --list` and avoids Docket's own lock on the common directory. Registration/submission retains the independent ask lock. Gates hold neither Git nor ask locks. `launch.py` shares peer discovery with close-out.
- `closeout.md` and `global.md` document roles, the queue, and the agreed records-only exception: repo coordinator `approved --pull`, outside the build queue.

## Evidence

- CLI tests with real scratch Git repos and fake `gh`, `docket`, `hc`: two scoped handovers plus a repo build produced pinned commands in approval order, not handover order (one nanosecond apart). A check passing alone but failing on the second head sent that head back with log and prompt. The third passed only with the first present and the failed one absent. Worktree listings were unchanged. No `gh pr merge` ran.
- Also exercised scoped refusals including `--pull`, absent repo peer, mismatched handover pin, missing/malformed time, revocation and gate changes during trial, and takeover without a self-notice. `test_closeouts_serialize_and_sync_times_out` ran simultaneous close-outs and a bounded sync refusal; `test_real_stop_and_sync_during_gate` ran sync and a real `instruct.py new --stop` from inside a gate and prevented the push. Launch refused contention before both prepare and start.
- Red before implementation: missing `queue`, scoped `approved` printed a merge command, missing README reminder, sync and launch proceeded through contention. The first full suite caught a lock file changing the read-only listing snapshot (433 passed, one failure); corrected and reran. Review regression test reproduced printing commands after a gate plan replacement before the second commit fixed it.

## Review notes

Against `a7749c10a2e3b5271ab51f7ac96e88a924e9a0ed`, in session, no subagents.

- **Standards:** tightened admission to use explicit verification and ordering effects in `merge_queue.py`; added the valid/invalid transition matrix in `test_closeout.py:1831`. No outstanding Important or Critical findings.
- **Spec:** approval time absent from the stated CLI contract; used the coordinator-approved receipt adapter above. Records-only PRs explicitly excluded by coordinator decision. No remaining ticket gaps identified.
- **Risk:** Important, fixed: `closeout.py:1565` could emit commands after a concurrent gate plan replacement. Keep each plan distinct from cumulative checks, recheck approval, time, stop and gates, and buffer commands until the whole batch verifies. Regression: `test_closeout.py:1924`. Lock isolation and read-only behavior verified by real subprocesses. Residual: the local receipt format is a dependency until Docket exposes time; rerun the queue if base or approvals change after printing. The external merge guard remains the final enforcement point.
- **Not verified:** live forge, real owner approvals, live coordinator routing, macOS and Python 3.9. Build checks used scratch fakes and the local Python as instructed. No fresh sessions started or terminals to clean up. No product UI or browser checks.

## Commits and remaining work

- `b4419e0f5577574762821f58fcf51ac4ed8a33ad` — handover, cumulative queue, checkout locking, docs and CLI tests.
- `1417e5d178eeaac1bb6caaf053e2ca529debb693` — recheck inputs before printing, transition and race tests.

No remaining build work. Coordinator owns publication, Python 3.9, and ticket status. No push or PR. Only the pre-existing untracked `.pi/` remains. Commit hook reported valid with unrelated warnings for sk-e21 and sk-rsv.

## Final gates

`nice -n 19 python3 scripts/check.py`

```text
68 skills, always-on ~2469/2500 tokens, 0 errors
```

`nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`

```text
Ran 438 tests in 276.873s

OK
```

`git diff --check a7749c10a2e3b5271ab51f7ac96e88a924e9a0ed...HEAD`: no output.
