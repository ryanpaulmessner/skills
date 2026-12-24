# sk-4ue report: sync-main keeps the main checkout on the work branch

Status: complete. Commit `27ec0c5` on `fix/sk-4ue-work-branch` in `~/dev/utils/4ue-work-branch`. Not pushed.

## What changed

- `skills/dispatch/scripts/sync-main.py`
  - New `require_checkout(branch, names)`, called before fetch and again after the unlinked docket re-read.
  - When work == default: same check and same message as before (`expected default branch <x>`).
  - When work != default: the main checkout must be on the work branch. Otherwise it refuses with `expected work branch <work>; main checkout is on <branch|a detached HEAD>`. It never switches branches.
  - Removed the old "leave the checkout unchanged" early return. Both cases now fast-forward through the same transaction. Dry-run still fetches only the work branch.
- `skills/dispatch/scripts/closeout.py`: `sync_main` always runs `sync-main.py`. Before, it skipped the sync when `separate` was true, which would leave the main checkout behind after a retire merge.
- `skills/dispatch/closeout.md` step 9: one sentence updated to the new behaviour.
- Tests:
  - `test_sync_main.py`: `test_work_branch` replaced by `test_work_branch_needs_work_checkout`, `test_work_branch_refuses_default_checkout` and `test_work_branch_fast_forwards_checkout` (default production, work staging; checkout stays on staging, fast-forwarded, local identical record dropped, clean status). Added `test_default_work_branch_keeps_default_checkout` for work == default. `sync()` helper takes an optional `target`.
  - `test_closeout.py`: see deviations below.

## Audit (every default-branch assumption)

- `sync-main.py` `checkout_base`: fixed.
- `closeout.py`:
  - `checkout()` gets `base` from `checkout_base`, so it inherits the new refusal.
  - `publish` and `records` use `a.target` (the work tip) for merges and local-record diffs.
  - `verify_merged` uses `a.protected`, which is `a.target` when separate. `a.target` is read at retire time, after the PR merged on origin, so it is the post-merge tip.
  - `sync_main`: fixed.
  - `check_install` checks `merge-base --is-ancestor <head> origin/<default>`. This is a policy check on origin's default, not on the main checkout, so I left it. See open items.
- `launch.py` `check_branch`: already uses `remote_tip(work)` when work differs, and `HEAD` only when work == default. `sync-main` guarantees the main checkout is on default in that case. No change.
- `skills/tickets/SKILL.md`: no statement about the default branch or main checkout branch, so no change.

## Evidence

- New and updated sync-main tests pass (23 tests).
- Closeout: after the `work_branch()` fixture change, all 201 closeout tests pass.
- Full suite, default Python: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`, Ran 719, OK.
- Full suite, Python 3.9: `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`, Ran 719, OK.
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 .claude/skills/verify-factory-stage-log/check.py`: no rule breaks.
- Recorded receipt: `builds/sk-4ue/gates.json`, tip `27ec0c5b8497b6d7765c67cfd8e789a484db7ddb`, all four gates exit 0.

## Test deviations (please read)

The brief says existing sync-main, closeout and launch tests pass unchanged. Four existing expectations encoded the superseded behaviour, so I changed them:

1. `test_sync_main.py::test_work_branch` asserted that a work branch sync leaves a main checkout on default untouched. Replaced by the three work-branch tests above.
2. `test_closeout.py::work_branch()` switched the main checkout back to `main` after pushing `work`. It now leaves the checkout on `work`, as the contract requires.
3. `test_closeout.py::test_work_publish_retire` asserted HEAD stays on `main` after retire. It now asserts HEAD fast-forwards to the merged `work`.
4. `test_closeout.py::test_work_mixed_records` switched back to `main`. Removed that switch.
5. `test_closeout.py::test_work_capture` replaced the main checkout HEAD with a stale base. It now uses `HEAD~1`, which is the same commit as the old `main`.

Launch tests are unchanged. The sync-main sentence `main checkout and local records unchanged` no longer exists; no test or doc depends on it.

## Code review

- Standards: Python 3.9 compatible (verified by the uv run). No new dependencies. Equal-branch code path is the same check with the same messages. Read by me, no subagents.
- Spec: every decision in the brief is met. The work != default refusal is explicit and never switches branches. Retire fast-forwards in both cases. Records and publish already base on the work tip.
- Risk:
  - Persistence and wire formats: no new formats. The sync-main stdout for work != default changed: the `origin/<work> <sha>; main checkout and local records unchanged` line and the `skipped by records` line are gone, replaced by the normal sync output.
  - Concurrency: unchanged. Locks and transaction steps are untouched.
  - Shared behaviour: every sync runs `require_checkout`. Equal-branch behaviour is the same as before.
- Critical or Important findings: none open. Nothing needed fixing before the final gate.

## Remaining work and open items

- Migration hazard, needs the coordinator's awareness: any project whose work branch differs from default and whose main checkout is on default will now be refused by sync-main, retire and records. Each such checkout needs a one-time `git switch <work>` by the owner before the next sync. I did not switch any checkout.
- Open question, not changed: `closeout.py` `check_install` requires the install declaration to be an ancestor of `origin/<default>`. For a staging project that means installs wait for promotion to default. That matches the closeout doc ("a separate work branch may need promotion first"), so I left it. Confirm that is intended.
- No discovered work needs a ticket beyond the two items above. I did not create tickets.

## Try it

Not user-facing. No preview, server, walkthrough or browser checks.

## Terminals

None started. No child sessions. No `hc kill` needed.
