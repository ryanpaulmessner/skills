# sk-vk9 report: dispatch reads docket's `granted` pickup and asks for slots

Branch `fix/sk-vk9-granted-pickup`, passing HEAD `70df461`. Commits:
- `8ee4254` fix(sk-vk9): go-state reads docket's granted pickup as work
- `493ef25` fix(sk-vk9): launch asks docket for a slot before finishing jobs; granted starts and rounds
- `834469b` fix(sk-vk9): retire releases a self build's slot
- `70df461` docs(sk-vk9): granted pickup and slot asks in dispatch docs

## What changed
- **go-state.py**: `granted` is in `PICKUPS`. A granted row counts as work (the next action is start or round), so it no longer reads as unknown. No new output key.
- **launch.py**
  - `start` accepts pickup `granted` only when the ticket is in `capacity next`. Otherwise it refuses with the existing "not unclaimed" message.
  - `check_round_pickup(…, in_next)`: `granted` is allowed with a live build or in next; `waiting_for_slot` only with a live build and in next; `waiting_for_slot` not in next is refused.
  - Slot asks, one helper `slot_ask(ticket, kind)` called at each entry point, before any send:
    - `round --from` → `fix_round`; `step_up` when the stuck-review rule applies. Placed after all refusal checks and before the loop writes, so a refusal goes through the existing `restore_round` rollback.
    - `resume` → `resume`, before the hc run.
    - `go` (non-self) on a ticket whose loop has a `design` stage → `after_pick`, before any prepare write.
  - Ask outcomes: `granted` sends; `waiting` raises "waiting for a slot; nothing sent; rerun on the grant"; exit 2 raises docket's message. A ticket already in `capacity.granted[]` is not asked again.
  - `--self`: `docket slot self` at `go --self`, before prepare. A failed prepare or claim calls `release_slot`. Prepare/claim moved into `prepare_build()` so the release wraps it.
  - Detection: `docket slot --help` exit 0. Otherwise every slot call is skipped and jobs run as today.
- **closeout.py**: `release_self_slot` in `remove_branch` for `Author: coordinator` loops. Best effort: a refused release (for example, docket already freed the slot) prints a warning and retire continues. The retire step list and its output are unchanged.
- **Docs**: `launch.md` (ask rules, `--self` take/release), `go-queue.md` and `SKILL.md` (granted in pickup lists), `models.md` (step-up ask).

## Evidence
- `python3 scripts/check.py`: 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 748 tests, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 748 tests, OK.
- closeout gate at 70df461 (three gates above, in order): `check_gate sk-vk9: ok`, `gates fix/sk-vk9-granted-pickup: ok`, exit 0.
- New tests: go-state granted (work, no unknown); launch start granted (starts when next, refused when not); round asks then sends; round waiting sends nothing and leaves loop.md byte-identical; round refused ask stops with docket's message; granted rerun asks no second time; no slot verb keeps today's round; resume asks first; after_pick asks before prepare; `--self` takes its slot and releases on a failed claim; `check_round_pickup` seams (4 cases); retire releases a self slot; retire succeeds when the release is refused.

## Review notes
- **Standards**: follows the module's pattern (small helpers, ValueError to exit 2). No new state in launch.py: docket owns the grant, and the only local read is `capacity`.
- **Spec**: every seam in the brief has a test. Scope widened per the ticket notes (round, resume, step-up, after_pick, `--self`).
- **Risk**: no loop.md format change; no docket change; `docket slot` JSON and exit codes read as the nwi.13 notes describe. Concurrency: asks run under the existing registration/checkout locks in `start`. No Critical or Important findings open.

## Deviations and unverified
- **Live granted asked job**: `granted` is allowed with a live build even when not in `next`. The brief's rule "granted always requires in next" was applied to new starts. The seam "granted with a live build → allowed" needed this. docket's `queue()` puts granted tickets in next, so the two agree in practice.
- **`after_pick` marker**: a `design` stage in the loop's stage log. A later design round re-run for the same ticket would also ask `after_pick`. This is the one edge I did not resolve.
- **Against real nwi.13**: I did not ask docket's coordinator (t2j6) for sample rows. Shapes come from the ticket notes and the docket source (`capacity.rs`). Not run against a live docket: the installed docket still has no `slot` verb.
- **Self release at retire**: release happens in `remove_branch` (not a new step), so retire output is unchanged. docket's own close-time free is unverified; a refused release is only a warning.

## Discovered work (not created here)
- `python3 -m unittest <file>` run from the repo root fails `test_stuck_review_round_launches_newest_fable` (`import loop_record`). It passes under `discover -s`, which is the gate form. Fix the import path in the test, or document the gate form.
- The ticket notes say "model moved to Opus for the wider change". This build ran on Haiku 5.5. Review quality on the slot paths may warrant a second read.

## Remaining work
- None in scope. Waiting on the coordinator's close-out.
