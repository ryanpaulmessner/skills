# Report: sk-0dz

## Changed
- `skills/dispatch/scripts/model_fallback.py`:
  - Added `agy_quota_menu(view)` and `agy_editor_empty(view)` to detect agy's quota menu and verify an empty agy input editor between its `────` rules.
  - Updated `LIMIT`, `reset_time()`, `agy_screen()`, and `refusal()` so agy's quota menu text (`Individual quota reached` + `Resets in <time>`, single-line or two-line, with or without `────` rules, followed by selectable menu items) is recognized as a provider usage limit while ignoring quoted examples.
- `skills/dispatch/scripts/launch.py`:
  - Added `send_to_build(address, message, *, harness=None)` in front of build sends (`start()`'s `round` send path and `switch()`): Pi builds send directly with no extra calls; `agy` builds read the visible screen (`hc read --lines 0`), send `hc keys <address> esc` if the quota menu is open, reread until the menu is gone and the editor is empty (bounded by `DISPATCH_AGY_ESC_WAIT`, default `2`s), refuse without sending if the menu stays open or the editor is not empty, and only then call `hc send`.
  - Updated `switch()`'s `guard()` to allow `status.state == 'blocked'` for `app == 'antigravity'` so `launch.py fallback` recognizes an agy quota menu stop in either `error` or `blocked` state.
- `skills/dispatch/scripts/test_model_fallback.py` & `skills/dispatch/scripts/test_launch.py`:
  - Added unit tests for `agy_quota_menu`, `agy_editor_empty`, `agy_screen` + `refusal` + `reset_time` on quota menus (single-line, boxed in `────` rules, two-line, and quoted-example rejection).
  - Added fake-`hc` tests for `round` closing the quota menu with Escape before sending, `round` refusing when the menu stays open or the editor is not empty (with or without a menu), `round` sending without Escape on a clean agy screen, and `fallback` recognizing the quota menu in `blocked` state.
- `skills/dispatch/models.md`:
  - Added one short `**Agy quota stop:**` paragraph under `## Billing and fallback` specifying that an agy quota stop is a usage limit, to record it and wait for reset or ask Ryan, to close the menu with `hc keys <address> esc` and confirm an empty editor before any `hc send`, and never to choose upgrade/top-up or press Enter to dismiss the menu.
- `skills/dispatch/launch.md`:
  - Added one sentence to `**Fix round:**` noting that `round` closes any open agy quota menu with Escape and confirms an empty editor before sending.

## Quota-menu text matched and source
- **Matched text**:
  - Banner: `Individual quota reached` (`AGY_QUOTA = r'\bindividual quota reached\b'`, case-insensitive), plus optional `Resets in <time>` (both long units like `Resets in 4 hours` and compact units like `Resets in 2h 30m`, on the same line or the next line).
  - Selectable options: `Upgrade`, `Buy top-up credits` / `top-up credits`, `Switch model`, `Not now` (`AGY_QUOTA_OPTION`, with optional cursor/bullet/number prefix).
  - Empty agy editor: two `────` horizontal rules with either no non-empty lines between them or a single prompt/mode placeholder line (e.g. `> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)`).
- **Source**: Quota menu wording came from ticket `sk-0dz` and the brief (incident on `t2pk`/`t2pj`, 2026-12-18). A live quota-reached screen could not be captured safely while account quota is available (and no unauthorized child sessions were started). The empty agy editor layout (`────` rules around `> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)`) was verified read-only via `hc read --lines 0 "$HC_TERMINAL_ID"`.

## Evidence
- **TDD RED → GREEN**:
  - `test_agy_quota_menu_and_empty_editor_detection`: failed `AssertionError: False is not true` on stub, then passed (`Ran 7 tests in 0.002s — OK`).
  - `test_agy_screen_and_refusal_recognize_quota_menu`: failed `ValueError: no current provider limit error; inspect terminal`, then passed (`Ran 8 tests in 0.002s — OK`), including the two-line banner regression test added after review.
  - `test_agy_round_closes_quota_menu_with_escape_before_send`: failed `AssertionError: ['hc', 'keys', 't9', 'esc'] not found in [['hc', 'send', 't9', ...]]`, then passed alongside `test_agy_round_sends_to_done_build` and `test_round_sends_brief_to_idle_build_once` (`Ran 3 tests in 3.366s — OK`).
  - `test_agy_fallback_recognizes_quota_menu_in_blocked_state`: failed `launch: inspect stopped build: hc get t9`, then passed alongside `test_agy_round_refuses_when_quota_menu_stays_open_or_editor_not_empty` (`Ran 2 tests in 2.109s — OK`).
- **Standalone gates at final HEAD `1c49266cb723db591f97427904704ed54e7b471a`**:
  - `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors` (exit 0)
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → `Ran 557 tests in 325.220s — OK` (exit 0)
- **Recorded gates via `closeout.py gate`** (exact command list, passing HEAD `1c49266cb723db591f97427904704ed54e7b471a`):
  ```bash
  cd "~/dev/utils/skills" && nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0dz \
    --gate 'python3 scripts/check.py' \
    --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
    --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'
  ```
  Output (exit 0, duration 10m12s):
  ```text
  check_gate sk-0dz: ok
  gates fix/sk-0dz-agy-quota-menu: ok
  ```

## Not verified
- Live `agy` quota-reached menu capture: could not be triggered safely while quota is available; verified against ticket `sk-0dz`'s recorded wording and fake `hc` tests. Live verification happens at the next real agy quota stop.
- Live `writing-for-agents` wording test sessions (`pi --model anthropic/claude-sonnet-5-5`): marked optional in the brief and skipped.

## Code review (against `60f16e68141fb6eac951562dfef8948e10827cb5`)
- **Standards**:
  - *Important (fixed in `1c49266`)*: `model_fallback.refusal()` only matched single-line `Individual quota reached ... Resets in <time>`; if agy splits `Resets in <time>` onto a second line below `Individual quota reached`, `refusal()` raised `ValueError`. Fixed with TDD in `model_fallback.py` and `test_model_fallback.py`.
  - *Minor (open)*: Parked-agy-build setup is repeated across three `test_agy_round_*` methods in `test_launch.py` (matches existing test file style; left as-is).
  - *Declined to judge*: None.
  - Verdict: Ready.
- **Spec**:
  - All required items in `sk-0dz` and `brief.md` are implemented and verified; touched files stay strictly within allowed scope and away from sibling PR 176 (`closeout.py` and `launch.md` Done when).
  - *Declined to judge*: Optional `continue` CLI verb (marked optional in ticket and brief; omitted to keep scope minimal).
  - Verdict: Ready.
- **Risk**: Not required (no persistence, wire format, public API, shared config, or concurrency changes).

## Remaining work
None.

## Commits
- `c19aebb` — `fix(dispatch): close agy quota menu with Escape before sending (sk-0dz)`
- `abf127f` — `docs(dispatch): document agy quota-stop handling in models.md and launch.md (sk-0dz)`
- `1c49266` — `fix(dispatch): handle two-line agy quota banner in refusal (sk-0dz)`

## Child terminals
None started.
