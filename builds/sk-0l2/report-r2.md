# Build report (Round 2): sk-0l2

## What changed
Addressed the Important review finding on `c6ed096` (`type_slash` typing blind when no `────` editor rules are visible):

- `skills/dispatch/scripts/launch.py`:
  - Changed `type_slash` to fail closed: `if len(rules) < 2 or rules[-2] != rules[-1] - 1: raise ValueError('cannot verify empty Pi editor')`. A screen with zero or one `────` rule now refuses and types nothing.
- `skills/dispatch/scripts/test_launch.py`:
  - Added `test_fallback_refuses_screen_without_editor_rules_and_types_nothing` verifying a screen with no rule lines refuses with `empty Pi editor` and makes no `hc keys` or `hc send` calls.
  - Updated the three compact screen fixtures where `type_slash` executes (`limited_build`'s `AFTER_MODEL`, `test_fallback_new_build_uses_first_listed_unlimited_then_reset_restores_default`, and `test_fallback_skips_pi_bug_hint_after_single_line_error`) to include the two `────` empty-editor rules.

## Commits
- `6aa3c0d` — `fix(dispatch): type Pi slash commands via hc keys in send_to_build (sk-0l2)`
- `c6ed096` — `docs(dispatch): use hc keys for manual Pi in-place model switch (sk-0l2)`
- `22757a9` — `fix(dispatch): fail closed in type_slash when Pi editor rules are missing (sk-0l2)`
- Passing HEAD: `22757a96278ce6292fd29617555be4ea68846f12`

## Evidence

### TDD RED / GREEN
- **RED**: `python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py -k test_fallback_refuses_screen_without_editor_rules_and_types_nothing` failed with `AssertionError: 0 != 2` before the fix.
- **GREEN**: `python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py -k fallback` — `Ran 19 tests in 21.335s — OK`.

### Scratch Pi session verification (`t2sm`, stopped with `hc kill t2sm`)
- Started read-only interactive Pi (`hc run --bg --label ticket=sk-0l2 --label scratch=1 -- pi --model google-ai-ultra/gemini-4-neon --tools read --no-mcp --no-skills --no-context-files --no-session`) at `t2sm`.
- Waited for idle (`t2sm idle, turn 0`), called `launch.type_slash('t2sm', '/model google-ai-ultra/gemini-4-carbon')` directly from Python, confirmed it passed the fail-closed empty-editor check (`type_slash: OK`) and switched `t2sm` to `(google-ai-ultra) gemini-4-carbon • medium`.
- Stopped `t2sm` with `hc kill t2sm` (round 1 scratch session `t2rt` also stopped with `hc kill t2rt`).

## Review findings (Round 2 diff `c6ed096..22757a9`)
- **Standards**: Ready. Single-line fail-closed guard; Python 3.9+ compatible; no stray comments.
- **Spec**: Ready. Matches the Round 2 brief and `sk-0dz`'s fail-closed `agy_editor_empty` contract.
- **Risk**: Ready. Verified on both fake `hc` tests and a live idle Pi screen (`t2sm`); compact screens without editor rules are refused rather than typed blind.

## Final gates
Recorded at HEAD `22757a96278ce6292fd29617555be4ea68846f12` via:
```sh
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0l2 \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```
Output:
```text
check_gate sk-0l2: ok
gates fix/sk-0l2-fallback-keys: ok
```

## Remaining work
None. Worktree `~/dev/utils/fallback-keys` is clean on `fix/sk-0l2-fallback-keys`.
