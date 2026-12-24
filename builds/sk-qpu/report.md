# sk-qpu build report

Commit: `b9235ba11a32151edfd1461026c957c878b8981c` on `docs/sk-qpu-prepare-waiting`. Worktree clean. No push or ticket status change.

## Changed

- `skills/dispatch/go-queue.md`, `launch.md` and the ready wake line in `SKILL.md`: fill and run `launch.py go` while an approved delegated build waits. Keep the filled brief and worktree on `limit reached`, with no hold or owner step. When `docket capacity --json` grants the ticket in `next`, run only `launch.py start <ticket>`, even if the ready notice names another ticket or the pickup still says `waiting_for_slot`.
- `skills/dispatch/scripts/go-state.py`: slot-wait rows report `prepared: true` for a filled brief and existing worktree on an unlaunched build. This is additive JSON; it does not grant a slot, make the board `work`, or change the exit code. `test_go_state.py` covers modern and legacy Docket paths, including absent or incomplete records and already-launched builds.

## Evidence

- CLI scratch fixture: invoked the real `launch.py go` with a full capacity fixture and `waiting_for_slot` pickup. It refused with `limit reached` after creating the worktree and filling the brief, without calling `hc run`. After changing only capacity `next`, `launch.py start demo-1` alone returned `t9`, without changing the pickup. No live shared slot was taken.
- TDD: `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py -k slot_wait_reports` failed at the missing JSON field before implementation (both board paths). Then `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py` passed all 50 tests.
- Read-only coordinator drill, `openai-codex/gpt-6.2-sol`, same prompt in 5 fresh sessions per round. **Before: 0/5** chose the intended two-step flow. All deferred the worktree and declined to start either ticket on the grant because the pickup still said `waiting_for_slot` (e.g. “a first launch requires the same ticket to be both unclaimed and in next”). **After: 5/5** chose `go` and kept its artifacts on the first wake, then chose only `start demo-7` despite a `ready: demo-8` notice. All five omitted holds. The conditional recipe and removal of the contradictory `unclaimed`-only rule addressed the observed failure.
- Stopped scratch test terminals: initial Haiku attempts `t34x`, `t34y`, `t34z`, `t350`, `t351` (HTTP 400, insufficient credits; coordinator approved Sol instead); Sol baseline `t352`, `t353`, `t354`, `t355`, `t356`; Sol post-edit `t359`, `t35b`, `t35c`, `t35d`, `t35f`. Final gate terminal `t35m` exited normally.

## Review notes

Reviewed `git diff c8feca1a7d808629949a6a9a408d85054d4c730b...HEAD`, Standards → Spec → Risk.

- **Standards — ready:** no findings. The new JSON value observes existing artifacts; it adds no lifecycle transition or persisted state. Tests exercise the CLI boundary on both supported board paths.
- **Spec — ready:** no findings. Verified preparation and start-on-grant with the scratch CLI and docs drills. No new flag, hold or launcher change. Docket slot counting and hooks were out of scope.
- **Risk — ready:** no findings. Load-bearing fact: a slot wait remains accounted but does not become work. The new CLI regression test proves `board: empty` and exit `4` with prepared and unprepared waits on both Docket paths (proof level 4). `recheck.py` selects its existing keys and ignores the additive field. `start` still rechecks eligibility and the grant. Live shared capacity was not exercised; the scratch fixture checked both branches without changing live state.

## Final gates

Ran `closeout.py gate sk-qpu` in `~/dev/utils/skills` with these exact `--gate` values, in order:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Output: `check_gate sk-qpu: ok` and `gates docs/sk-qpu-prepare-waiting: ok`. All three recorded exit `0` at the passing HEAD above in `~/dev/utils/skills/builds/sk-qpu/gates.json`. `docket check` in the main checkout was valid with no errors (existing queue warnings only).

Remaining build work: none.
