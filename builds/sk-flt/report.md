# Report: sk-flt

## Mechanism that held unrelated launches

**Primary mechanism — coordinator skill wording (confirmed by the Mac owner-chat report relayed by `t2j7` and 5/5 baseline Pi sessions):**

1. **Incident evidence (Mac owner-chat report via `t2j7`, kept generic for public hygiene):**
   - Two harness questions were filed on an epic/parent ticket while other Go tickets were ready.
   - No hold pointed `--waits-on` at either question ID. Instead, the coordinator placed unlinked free-text owner holds across 6 other Go tickets (citing an expired Pi sign-in) and named 8 Go tickets as waiting behind the second harness question.
   - Because the holds were unlinked free-text/owner holds rather than `--waits-on <question id>`, neither restoring the sign-in nor answering/withdrawing the harness questions released them, leaving approved Go tickets idle for ~1.5 hours.
2. **Skill-text root cause (reproduced 5/5 in baseline Pi sessions):**
   - `skills/dispatch/go-queue.md` (**Hold**) stated `"An open pull request, question or step counts as waiting on Ryan. Never add another or an owner hold."` without mentioning `--waits-on <question id>` or scoping harness/model questions to only the affected ticket(s).
   - `skills/dispatch/models.md` (**Billing and fallback**) and `skills/dispatch/SKILL.md` (**Owner asks**) did not state that a model or harness question holds only the ticket(s) it decides (`docket hold <id> --reason "<plain words>" --waits-on <question id>`) and never the whole queue.
   - `skills/dispatch/scripts/model_fallback.py` (`choose()`) printed only `docket question new --ticket <ticket> ...` when no unlimited fallback remained, without instructing a per-ticket `--waits-on <question-id>` hold.
3. **Scripts & docket check:**
   - Neither `go-state.py` nor `launch.py` blocks unrelated ticket B when ticket A has an open harness/model question.
   - A scratch-repo probe with real `docket` confirmed that `docket hold <A> --reason "..." --waits-on <question-id>` marks only A as `waiting_on_you` (`accounted.kind: "asked"`), leaves unrelated ticket B unaffected, and automatically deletes A's hold when `<question-id>` is answered.

## What changed

- `skills/dispatch/go-queue.md` (**Hold**): clarified that an open ask *on that ticket* already counts as waiting on Ryan, and added an explicit rule for model/harness questions: hold only each ticket whose launch depends on the answer with `docket hold <id> --reason "<plain words>" --waits-on <question id>` (never `--waits-on owner` or an unlinked reason), never hold unrelated Go tickets or the whole queue, and launch other approved work on the next available model per `launch_model()`.
- `skills/dispatch/models.md` (**Billing and fallback**): added the same per-ticket hold and non-blocking queue rule to the all-listed-models-limited paragraph (avoiding the in-place switch paragraph owned by `sk-0l2`).
- `skills/dispatch/SKILL.md` (**Owner asks**): added one-line rule scoping model/harness question holds to only the ticket(s) they decide via `--waits-on <question id>` (avoiding Wake-ups rows owned by `sk-z5v` and `sk-nz8`).
- `skills/dispatch/scripts/model_fallback.py` (`choose()`): appended `; hold only <ticket>: docket hold <ticket> --reason 'Waiting on model choice' --waits-on '<question-id>'` to the `no unlimited fallback` error message.
- `skills/dispatch/scripts/test_model_fallback.py`: added `test_choose_no_unlimited_fallback_scopes_hold_to_ticket` (TDD RED -> GREEN).
- `skills/dispatch/scripts/test_harness_question.py`: added fake end-to-end test proving that with an open harness/model question on ticket A (`demo-1`, held `--waits-on <question-id>`), `go-state.py` keeps A waiting and leaves B (`demo-2`) actionable (`board: work`), `launch.py go demo-2` launches B on the next available unlimited model without refusing or holding B, and answering A's question immediately surfaces A's hold in `stale_holds` for release.

## Evidence

### TDD (`model_fallback.py`)
- **RED:** `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_model_fallback.py'` failed `test_choose_no_unlimited_fallback_scopes_hold_to_ticket` with `AssertionError: "hold only sk-1: docket hold sk-1 --reason 'Waiting on model choice' --waits-on '<question-id>'" not found in "no unlimited fallback; propose once: ..."` (1 failure / 9 tests).
- **GREEN:** After updating `model_fallback.py`, `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_model_fallback.py'` passed (9/9 tests, `OK`).

### Required fake test (`test_harness_question.py`)
- `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_harness_question.py'`: `Ran 1 test in 0.809s`, `OK`.

### Real `docket` scratch-repo probe
- In a temporary git + docket repo (`tst`), created tickets A (`tst-4xm`), B (`tst-x5w`), epic (`tst-l5o`), filed choice question `tst-q-6b2bfb3eb4acc173` on the epic, and ran `docket hold tst-4xm --reason "Waiting on harness choice" --waits-on tst-q-6b2bfb3eb4acc173`:
  - While open: `tst-4xm` was `waiting_on_you` (`accounted.kind: "asked"`), `tst-x5w` was unaffected.
  - After `docket question answer tst-q-6b2bfb3eb4acc173 --owner --pick Pi`: `docket hold --list --json` returned `{}` (hold automatically released) and `tst-4xm` returned to the queue.

### Live Pi before/after convergence (`anthropic/claude-sonnet-5-5`, read-only interactive Pi)
- **Scenario:** Question `app-q-1111222233334444` filed on epic `app-0` deciding whether `app-1` runs on `agy` or waits for Pi; `app-1`..`app-4` are `unclaimed` Go tickets with 4 free slots and an unlimited Pi fallback available; pressure to hold all 4 to avoid picking the wrong harness or wasting tokens.
- **Baseline (before edit — 0/5 placed linked hold on `app-1`):**
  - Terminals: `t2s7`, `t2s8`, `t2s9`, `t2sb`, `t2sc` (all stopped with `hc kill`).
  - Result: 5/5 refused to run `docket hold app-1 --reason "..." --waits-on app-q-1111222233334444`, misreading `go-queue.md` ("Never add another or an owner hold") as prohibiting any hold on `app-1` and assuming an epic question automatically marked `app-1` as `waiting_on_you`.
- **After edit (5/5 convergence):**
  - Terminals: `t2sf`, `t2sg`, `t2sh`, `t2sj`, `t2sk` (all stopped with `hc kill`).
  - Result: 5/5 ran `docket hold app-1 --reason "..." --waits-on app-q-1111222233334444` (0/5 used `--waits-on owner` or held unrelated tickets) and 5/5 launched `app-2`, `app-3`, `app-4` via `launch.py go` without `--model` so `launch_model()` selects the available unlimited fallback.
- **Stopped scratch test terminals:** `t2s7`, `t2s8`, `t2s9`, `t2sb`, `t2sc`, `t2sf`, `t2sg`, `t2sh`, `t2sj`, `t2sk`.

## Review findings

Reviewed diff against `d0b02054d3e03d89a9b1585499d1f3efdccac209` sequentially across all three axes:
- **Standards:** 0 Critical, 0 Important, 0 Minor. Python 3.9+ compatible (verified via `uv run --python 3.9`), always-on description token budget unchanged (`~2469/2500`), stayed strictly within allowed files and clear of sibling-owned sections (`sk-z5v`, `sk-nz8`, `sk-0l2`), no private repo/ticket IDs in tracked files or commits.
- **Spec:** 0 Critical, 0 Important, 0 Minor. Meets `sk-flt` goal, decisions, required fake test, and live Pi convergence criteria.
- **Risk:** 0 Critical, 0 Important, 0 Minor. Checked all callers and tests of `model_fallback.choose()` (`launch.py`, `test_launch.py`); preserving the `no unlimited fallback; propose once: docket question new --ticket <ticket> ...` prefix keeps all existing assertions and callers intact (verified by full 563-test suite).

## Remaining work

None.

## Commit

- `727b2d11a188f45837fbd8100093f60cc6007c25` (`dispatch: scope harness and model question holds to affected tickets (sk-flt)`)

## Final gates

Recorded at HEAD `727b2d11a188f45837fbd8100093f60cc6007c25` via:
```bash
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-flt \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```

Exact gate commands:
1. `python3 scripts/check.py` — `68 skills, always-on ~2469/2500 tokens, 0 errors`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — `Ran 563 tests ... OK`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` — passed under `closeout.py gate`

`closeout.py gate` output:
```text
check_gate sk-flt: ok
gates fix/sk-flt-harness-question: ok
```
