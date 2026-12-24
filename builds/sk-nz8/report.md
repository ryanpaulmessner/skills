# Report: sk-nz8

## What changed

1. **Unpark wake investigation and `SKILL.md` wake-ups row (`skills/dispatch/SKILL.md:76`)**
   - Traced how docket delivers coordinator notices today (`docket-core/src/question/delivery.rs` `Wake` via `hc send`) and what unpark does:
     - `docket unpark --owner` (`crates/docket-cli/src/write.rs:60-81`) calls `parking::change(..., Event::BringBack)` to edit `config.toml` and prints `Project active`; it sends no wake notice and runs no hook.
     - `docket-window` `park_project` (`crates/docket-window/src/view/picker.rs:116-151`) calls `parking::change` + `self.refresh_ready(false, cx)`, whose `collect_ready` (`crates/docket-window/src/wake.rs:302`) skips any ticket that is not `Pickup::Unclaimed` (or is waiting on slots). A repo with `gate_stalled` builds or other stuck work gets no wake on unpark.
   - Sent `[sk-nz8 question]` to `t2j7` naming the exact docket change needed:
     1. Return whether `Parked -> Active` actually transitioned from `parking::change`.
     2. Add `Wake::Unparked` emitting `[docket] unparked` in `crates/docket-core/src/question/delivery.rs`, routed via `Config::resolve` + `Wake::attempt`.
     3. Emit `Wake::Unparked` on `Parked -> Active` from both `docket-window` (`picker.rs` `park_project`) and `docket-cli` (`write.rs` `docket unpark --owner`, best-effort).
   - Per coordinator answer (Option A), added the `[docket] unparked` row to `skills/dispatch/SKILL.md` **Go queue and wake-ups** table: apply **Go queue** (`go-state.py`) and handle `needs_attention` (including `gate_stalled`), `unreported`, `stale_holds`, or ready work.

2. **`gate_stalled` wake-up rule (`skills/dispatch/SKILL.md:68`, `skills/dispatch/go-queue.md:43`)**
   - Added `gate_stalled` to `skills/dispatch/SKILL.md` **Go queue and wake-ups** step 4 pointing to `go-queue.md`.
   - Added the conditional rule under `skills/dispatch/go-queue.md` **Wake-ups**: noting `closeout.py` gates time out after 30 minutes (sk-4j8), read `holder.command` and `holder.worktree`; if the holder belongs to this coordinator (its own build's worktree or its own gate), inspect it and stop the hung gate process; otherwise tell the owning coordinator with `hc send` or raise it to Ryan; never kill another repo's process without checking.

3. **`go-state.py` `gate_stalled` test (`skills/dispatch/scripts/test_go_state.py:737-780`)**
   - Confirmed `skills/dispatch/scripts/go-state.py:325-338` passes `docket stalled --json` `needs_attention` rows (including `gate_stalled` and its `holder` fields) through intact with `board: "work"` and exit `0`.
   - Added `test_gate_stalled_board_passes_holder_fields_through_as_work` covering both `blocked_on_lock` (with `holder.worktree`) and `running_gate` (with `holder.worktree: None`), asserting exact `needs_attention` preservation, `board == "work"`, exit `0`, and no misclassification into `unreported` or `stale_holds`.

## Evidence

- **Focused check**:
  - `python3 -m unittest skills/dispatch/scripts/test_go_state.py -v`: `Ran 45 tests in 10.354s — OK` (including `test_gate_stalled_board_passes_holder_fields_through_as_work`).
  - `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- **Not verified**:
  - Live park/unpark wake against a repo with a `gate_stalled` build: depends on the docket `Wake::Unparked` (`[docket] unparked`) change being filed with docket's coordinator by `t2j7`.
  - Live wording compliance in 5 fresh pi sessions (marked optional in brief).
- **Child test terminals**: none started.

## Review findings

Diff reviewed against `4f8724c8b33551a6ec74d45a51ca65ed79dd0a66` (`HEAD`: `16f50d827692edae8c8dd786d12542ffa9f7bbb7`).

### Standards
- **Findings**: None (0 Critical, 0 Important, 0 Minor).
  - Python 3.9+ compatible test code; public CLI seam tested with literal schema values matching docket PR 357 (`AttentionRow`/`HolderRow`).
  - `SKILL.md` frontmatter description unchanged; `gate_stalled` procedure kept in one source of truth (`go-queue.md`) using conditional-keyed form and explicit prohibition per `writing-for-agents`.
- **Declined to judge**: Live wording sessions (optional per brief).
- **Verdict**: Ready.

### Spec
- **Findings**: None (0 Critical, 0 Important, 0 Minor).
  - Covers `go-state.py` `gate_stalled` passthrough test, `SKILL.md` + `go-queue.md` `gate_stalled` rule, unpark wake investigation + docket change question, and Coordinator Option A `[docket] unparked` row.
  - Stays within allowed paths (`SKILL.md`, `go-queue.md`, `test_go_state.py`).
- **Declined to judge**: Live unpark wake end-to-end (depends on docket `Wake::Unparked` change).
- **Verdict**: Ready.

### Risk
- Not triggered: no changes to persistence, wire formats, public APIs, shared config, or concurrency (`go-state.py` unchanged).

## Remaining work

- **Docket dependency for live unpark wake**: docket needs `Wake::Unparked` emitting `[docket] unparked` on real `Parked -> Active` transitions from both `docket-window` (`crates/docket-window/src/view/picker.rs` `park_project`) and `docket-cli` (`crates/docket-cli/src/write.rs` `docket unpark --owner`, best-effort), routed via `Config::resolve` + `Wake::attempt` (`t2j7` is filing this with docket's coordinator). Once docket lands that change, run the live check from the ticket (park and unpark a repo with a `gate_stalled` build and verify the coordinator wakes, runs `go-state.py`, and acts on the stalled gate).

## Commits

- `16f50d827692edae8c8dd786d12542ffa9f7bbb7` (`fix/sk-nz8-unpark-wake`) — `feat(dispatch): add gate_stalled wake-up rule, unparked notice row, and go-state test (sk-nz8)`

## Final gates

Recorded via `closeout.py gate sk-nz8` at passing HEAD `16f50d827692edae8c8dd786d12542ffa9f7bbb7` (base `4f8724c8b33551a6ec74d45a51ca65ed79dd0a66`, receipt `~/dev/utils/skills/builds/sk-nz8/gates.json`):

```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-nz8 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Output (exit `0`, duration 12m24s):
```text
check_gate sk-nz8: ok
gates fix/sk-nz8-unpark-wake: ok
```
