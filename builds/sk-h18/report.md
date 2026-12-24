# Build Report: sk-h18

## What changed

### Hold representation chosen
Limit holds are stored via plain `docket hold <ticket> --reason "limit:<canonical-model>[ <note>]"` (omitting `--waits-on`, so docket records `waits_on: "rescope"`):
- **Why this form:**
  1. Works with existing `docket` without any docket change.
  2. Unlike `--waits-on owner`, it does **not** create a spurious open owner step (`<prefix>-s-hold-...`) in the owner's docket window when the owner has nothing to do.
  3. Unlike `--waits-on instruction:<12-hex>`, it does not fabricate a fake owner stop instruction ID.
  4. `docket stalled --json` accounts for the ticket as `{"kind": "held", "reason": "limit:..."}` (not `stalled` and not `asked`), and `docket ready --go --json` reports `pickup: "held"`.
  5. Whitespace separates `<canonical-model>` from the optional note because Pi model specs can contain `:` (e.g. `provider/model:tag`).

### Code and doc changes
- `skills/dispatch/scripts/model_fallback.py`:
  - Added `limit_hold_model(reason)` to parse and canonicalize `limit:<provider/model|pi:provider/model|agy:model>` prefixes (rejecting missing/invalid specs and whitespace after `limit:`).
  - Added optional keyword argument `until=None` to `update(model, error=None, *, until=None)` so manual limit marks can record an explicit RFC 3339 reset timestamp.
- `skills/dispatch/scripts/go-state.py`:
  - Added limit-hold handling to both the modern `docket stalled` board path (`board_limit_holds()`) and the legacy `hold_state()` path:
    - When a limit hold's canonical model is active in `limited.json`: counts as waiting, excluded from `stale_holds` (unless `other_open_ask` or `pull_request_is_the_ask`) and `unreported`, and reported under optional `"limit_holds": [{"id", "model", "reason", "until"}]`.
    - When the model is unmarked, expired, or cleared via `reset-limit`: gets no 1-hour rescope grace, reported under optional `"ready_to_resume": [{"id", "model", "reason"}]` and `"stale_holds"` (with `limit_cleared: true`, `model`, and integer `age_minutes`), and sets `"board": "work"` (exit 0).
    - Preserves `test_stop_uses_docket_board_without_reading_holds` by not calling `docket hold --list` on the board path when no limit holds exist, and fails closed (exit 1) if `limited.json` is corrupt when a limit hold is present.
- `skills/dispatch/scripts/launch.py`:
  - Added new verb `launch.py hold-limit <ticket> <model> [--reason TEXT] [--until TIMESTAMP]`: validates ticket, coordinator scope, model spec, single-line reason, future `--until` timestamp, and readable `limited.json`; places `docket hold <ticket> --reason "limit:<spec>[ <note>]"`; and writes a mark in `limited.json` if absent (or when `--until` is given), preserving any existing mark's error/reset time when `--until` is omitted.
- `skills/dispatch/scripts/test_model_fallback.py`, `test_go_state.py`, `test_launch.py`:
  - Added TDD unit tests covering parsing/canonicalization, explicit `until`, active/expired/unmarked limit holds on both legacy and docket-board paths, corrupt `limited.json`, and `launch.py hold-limit` validation/scope/failure/mark-preservation behavior.
- `skills/dispatch/models.md` (single paragraph, line 11) and `skills/dispatch/go-queue.md` (single bullet under `### Hold`):
  - Documented `launch.py hold-limit`, `go-state.py`'s `limit_holds` / `ready_to_resume` / `stale_holds`, and resuming after `launch.py reset-limit`.

## Evidence

### TDD (RED -> GREEN)
1. `model_fallback.py`:
   - **RED:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_model_fallback.py` -> 2 failures (`AssertionError: None != 'google-ai-ultra/gemini-4-neon'`, `AssertionError: None != '2099-01-01T12:00:00+00:00'`).
   - **GREEN:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_model_fallback.py` -> `Ran 6 tests in 0.002s OK`.
2. `go-state.py` (legacy path):
   - **RED:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py` -> 1 failure (`AssertionError: 4 != 0`).
   - **GREEN:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_go_state.py` -> `Ran 41 tests in 11.104s OK`.
3. `go-state.py` (modern `docket stalled` board path + corrupt `limited.json`):
   - **RED:** `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_go_state.GoStateTest.test_limit_hold_on_docket_board_waits_while_marked_and_resumes_when_cleared test_go_state.GoStateTest.test_corrupt_limited_json_fails_closed_when_limit_hold_present` -> 2 failures (`stale_holds` not filtered; exit 4 != 1).
   - **GREEN:** same command -> `Ran 2 tests in 0.237s OK`; full `test_go_state.py` -> `Ran 43 tests in 14.166s OK`.
4. `launch.py hold-limit`:
   - **RED:** `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_launch.LaunchTest.test_hold_limit_records_mark_and_docket_hold test_launch.LaunchTest.test_hold_limit_validation_scope_and_failure` -> 2 failures (`invalid choice: 'hold-limit'`).
   - **GREEN:** same command -> `Ran 2 tests in 0.715s OK`.

### Scratch end-to-end probe (real `docket`, `launch.py`, `go-state.py`)
Ran in a fresh temporary git repo with isolated `XDG_STATE_HOME`:
1. `launch.py hold-limit tst-s5h google-ai-ultra/gemini-4-neon --reason "Waiting for Pi reset"` -> `tst-s5h: held on limit:google-ai-ultra/gemini-4-neon`; `docket step list --json` returned `[]` (no owner step created).
2. `go-state.py` while limited -> exit `4`, `board: "empty"`, `stale_holds: []`, `unreported: []`, `limit_holds: [{"id": "tst-s5h", "model": "google-ai-ultra/gemini-4-neon", "reason": "limit:google-ai-ultra/gemini-4-neon Waiting for Pi reset", "until": null}]`, no `ready_to_resume`.
3. `launch.py reset-limit google-ai-ultra/gemini-4-neon` -> cleared mark.
4. `go-state.py` after reset -> exit `0`, `board: "work"`, no `limit_holds`, `ready_to_resume: [{"id": "tst-s5h", "model": "google-ai-ultra/gemini-4-neon", "reason": "limit:google-ai-ultra/gemini-4-neon Waiting for Pi reset"}]`, `stale_holds: [{"id": "tst-s5h", "reason": "limit:google-ai-ultra/gemini-4-neon Waiting for Pi reset", "age_minutes": 0, "limit_cleared": true, "model": "google-ai-ultra/gemini-4-neon"}]`.

### Verification summary
- **Changed:** `skills/dispatch/scripts/model_fallback.py`, `go-state.py`, `launch.py`, `test_model_fallback.py`, `test_go_state.py`, `test_launch.py`, `skills/dispatch/models.md`, `skills/dispatch/go-queue.md`.
- **Verified:** All unit tests (Python 3 and Python 3.9), `scripts/check.py` (`68 skills, always-on ~2469/2500 tokens, 0 errors`), end-to-end scratch repo probe, and `closeout.py gate` recording at HEAD.
- **Not verified:** Live Pi `writing-for-agents` wording sessions for `models.md` and `go-queue.md` (explicitly deferred by brief until Pi models reset).

## Review findings (against `80906cdb2ddfadc767c9d33bc2a0f21a68ee7d59`)

### Standards
- No Critical, Important, or Minor findings. Python 3.9+ syntax verified; no stateful transition table needed (pure parser, pure board projection, single-shot CLI verb); `launch.py` edits limited to the new verb and `models.md` edits limited to one paragraph.
- Declined to judge: none.
- Verdict: **Ready.**

### Spec (`sk-h18`)
- No Critical, Important, or Minor findings. All ticket and brief requirements met without docket changes or edits to `sk-81o`/`sk-0zu` live holds.
- Declined to judge: live Pi wording sessions (held per brief).
- Verdict: **Ready.**

### Risk
- Safety fact: `~/.claude/hooks/stalled-go.py` requires `go-state.py` exit code in `(0, 3, 4)` and `stale_holds` rows with `id: str`, `reason: str`, `age_minutes: int`; when no limit holds exist, `go-state.py` output is unchanged and never calls `docket hold --list` on the board path.
- Proven by `test_go_state.py` (including `test_stop_uses_docket_board_without_reading_holds`) and the real-`docket` scratch probe.
- Confirmed risks: none.
- Cleared risks: sibling merge conflicts with `sk-p8u` (isolated to new verb in `launch.py` and line 11 in `models.md`), Python 3.9 compatibility (verified via `uv run --python 3.9`), isolated mode (`test_isolated_imports.py`), backwards compatibility of `model_fallback.update()`.
- Declined to judge: none.
- Verdict: **Ready.**

## Remaining work
- Run live Pi `writing-for-agents` wording/lookup sessions for the updated `models.md` and `go-queue.md` instructions after Pi models reset.
- After merge, move `sk-81o` and `sk-0zu` from their `--waits-on owner` holds onto `launch.py hold-limit`.

## Commit SHA
- `22f1077162dd12d9271acd5a9e5456f3ce069aaa` (`feat(dispatch): support provider usage limit holds in go-state and launch (sk-h18)`)

## Final gates
Recorded at HEAD `22f1077162dd12d9271acd5a9e5456f3ce069aaa` via:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-h18 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```
Output:
```text
check_gate sk-h18: ok
gates feat/sk-h18-limit-hold: ok
```
Direct `python3 scripts/check.py` output:
```text
68 skills, always-on ~2469/2500 tokens, 0 errors
```
