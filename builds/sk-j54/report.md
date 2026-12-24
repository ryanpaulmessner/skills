# Build Report: sk-j54

## Summary / What changed

- **`skills/dispatch/scripts/ask.py`**:
  - Raised the default timeout of `checkout_lock()` (`dispatch-ask.lock`, `'owner ask'`) from `2` seconds to `60` seconds (`ASK_LOCK_TIMEOUT = 60`), while keeping `git_lock()` at 5 seconds.
  - Added `ask_lock_timeout()` supporting an optional `DISPATCH_ASK_LOCK_TIMEOUT` environment override (validated as a finite non-negative float) so tests can exercise timeout paths without waiting 60 real seconds, matching `launch.py`'s `DISPATCH_*_WAIT` convention.
- **`skills/dispatch/scripts/closeout.py`**:
  - No production code change was needed: `check_gate()`, `merge()`, `write_documents()`, and `gates()` already persist `gates.json` at the pushed head and skip `run_gates()` on rerun iff `record['tip'] == a.head` and `[g['command'] for g in record['gates']] == a.gate` (and re-run gates when either head or gate list changes).
- **`skills/dispatch/scripts/test_ask.py`**:
  - Updated `test_lock_timeout_never_files` to use `DISPATCH_ASK_LOCK_TIMEOUT=0.2` and assert both `waiting for owner ask lock` and `owner ask lock busy after 0.2s; retry`.
  - Added `test_default_ask_lock_waits_60s_and_fails_with_retry_message` using a fake monotonic clock to verify the 60-second default wait and `owner ask lock busy after 60s; retry` error message.
- **`skills/dispatch/scripts/test_closeout.py`**:
  - Extended fake `gh pr list` with `HOLD_ASK_LOCK` to spawn a separate process holding `.git/dispatch-ask.lock` deterministically when `publish` reaches `pull_request`.
  - Added `test_publish_waits_for_brief_ask_lock_at_pull_request` (3-second cross-process hold: prints `waiting for owner ask lock` and opens the PR).
  - Added `test_publish_rerun_after_pull_request_lock_timeout_skips_unchanged_gates` (fails at `pull_request` after push with `owner ask lock busy after 0.2s; retry`, leaves pushed head intact, skips gate commands on rerun with unchanged head and gate list, and re-runs gates when either the gate list or HEAD changes).

## Commit

- Branch: `fix/sk-j54-ask-lock-wait`
- Commit SHA: `aa5b1a9277e42b4010551b5d411136f74d8421eb` (`fix(sk-j54): wait 60s for owner ask lock and test publish gate reuse`)
- Worktree status: clean (`git status --short` empty)

## Evidence (TDD & Verification)

### RED (before `ask.py` edit)

- `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_ask.AskTest.test_lock_timeout_never_files test_ask.AskTest.test_default_ask_lock_waits_60s_and_fails_with_retry_message`:
  - Failed as expected (`2 != 60` and `2s` instead of `0.2s`).
- `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_publish_waits_for_brief_ask_lock_at_pull_request test_closeout.CloseoutTest.test_publish_rerun_after_pull_request_lock_timeout_skips_unchanged_gates`:
  - Failed as expected, reproducing the exact incident output:
    `waiting for owner ask lock` / `failed at pull_request feat/demo: owner ask lock busy after 2s; retry` / `completed: check_publish, merge, documents, gates, push` / `remaining: pull_request`.

### GREEN (focused & full gates)

- Focused tests:
  - `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_ask test_closeout.CloseoutTest.test_publish_waits_for_brief_ask_lock_at_pull_request test_closeout.CloseoutTest.test_publish_rerun_after_pull_request_lock_timeout_skips_unchanged_gates`
  - Result: `Ran 18 tests in 9.641s — OK`.
- Pre-commit check:
  - `python3 scripts/check.py` -> `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- Final gate recording at passing HEAD `aa5b1a9277e42b4010551b5d411136f74d8421eb`:
  - Command:
    ```sh
    (cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-j54 \
      --gate 'python3 scripts/check.py' \
      --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
      --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
    ```
  - Exact gate command list (in order):
    1. `python3 scripts/check.py`
    2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
    3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
  - Passing HEAD: `aa5b1a9277e42b4010551b5d411136f74d8421eb`
  - Output (exit 0, 13m37s):
    ```
    check_gate sk-j54: ok
    gates fix/sk-j54-ask-lock-wait: ok
    ```

### Not verified

- None. All required unit tests, cross-process lock wait/timeout tests, rerun gate-reuse tests, manifest checks, and Python 3.9 compatibility checks ran and passed on the committed HEAD.

## Review findings (against `bd8ac7de06cb5e7fa96454b8dd5827bc1f189f74`)

### Standards
- **Minor (fixed)**: `test_ask.py` inserted `SCRIPT.parent` into `sys.path` unconditionally; guarded with `if str(SCRIPT.parent) not in sys.path:` and saved/restored `DISPATCH_ASK_LOCK_TIMEOUT` around the in-process default-timeout test.
- **Open**: None.
- **Declined to judge**: Untouched gate-reuse code in `closeout.py`.
- **Verdict**: Ready.

### Spec
- **Open**: None. All requirements in `sk-j54` and `brief.md` are met (60s default wait on owner ask lock, prints `waiting for owner ask lock`, fails with `retry` message past limit, `git_lock` unchanged, rerun after `pull_request` failure skips unchanged gates and re-runs on changed head or gate list).
- **Declined to judge**: Why the original `sk-nz8` incident note stated rerunning publish repeats gates (`closeout.py` prints `gates <branch>: ok` on both run and reuse).
- **Verdict**: Ready.

### Risk
- **Safety fact** (Proof level 4): Raising `ask.checkout_lock()`'s default timeout from 2s to 60s introduces no lock-order inversion (both `launch.py` and `closeout.py`'s `push` acquire `git_lock()` before `checkout_lock()`, and `pull_request`/`ask`/`instruct` acquire only `checkout_lock()`), breaks no existing tests in `skills/dispatch/scripts` (verified on Python 3.x and Python 3.9), and still raises `TimeoutError('owner ask lock busy after 60s; retry')` when held past 60s.
- **Open**: None.
- **Verdict**: Ready.

## Remaining work / Terminals

- Remaining work: None.
- Child test terminals started: None.
