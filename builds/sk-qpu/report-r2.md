# sk-qpu round 2 report

Passing HEAD: `09c4d9ffdad8fc59cbe45af40d1759bc3c9d0c4d` on `docs/sk-qpu-prepare-waiting`, following `b9235ba11a32151edfd1461026c957c878b8981c`. Worktree clean. No push or ticket status change.

## Changed

`skills/dispatch/go-queue.md`, `launch.md`, and the wake table in `SKILL.md` now say to start a prepared build on `[docket] Slot granted: <ticket>` or a matching `granted` entry in `docket capacity --json`. A place in `next` is not a grant; the launcher checks that the grant is unexpired and matches the job. The instructions still say to start if `[docket] ready:` names another ticket or `ready --go` still says `waiting_for_slot`. Prepare-while-waiting and no holds for capacity waits are unchanged. No code or test changes in this round; the drills were not rerun, as requested.

## Review notes and evidence

Reviewed against `c8feca1a7d808629949a6a9a408d85054d4c730b`, Standards → Spec → Risk. `git diff --check` passed.

- **Standards — ready:** one wake-table line and targeted docs edits; commands and branch conditions are explicit. No findings.
- **Spec — ready:** replaced `next`-based authorization in the three docs; retained both ready-race cases and the separate preparation step. Read PR 249's local branch (`fix/sk-sj4-grant-only` at `66823f9`) to confirm the launcher checks ticket, job and expiry and accepts the lagging `waiting_for_slot` pickup. No findings.
- **Risk — ready with integration dependency:** wording describes PR 249's ranked-slot launcher, not the pre-PR launcher on this worktree. `launch.md` and `go-queue.md` overlap PR 249. Preserve both the explicit grant check and prepare-while-waiting instructions on integration. No live slot was taken. Round 1's CLI scratch run and JSON regression evidence remain in `report.md`; the scratch run tested the prior capacity contract, not ranked-slot admission.

## Final gates

Ran `closeout.py gate sk-qpu` in `~/dev/utils/skills` with these exact `--gate` values, in order:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Output: `check_gate sk-qpu: ok` and `gates docs/sk-qpu-prepare-waiting: ok`. All three recorded exit `0` at the passing HEAD above in `~/dev/utils/skills/builds/sk-qpu/gates.json`. `docket check` was valid with no errors (existing queue warnings only). Gate terminal `t364` exited normally; no scratch agents started this round.

Remaining build work: none. Publication and coordination with PR 249 belong to the coordinator.
