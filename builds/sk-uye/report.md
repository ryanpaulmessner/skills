# sk-uye build report

## What changed

`evals/code-review/runner.py` now runs the edit hook via `hook-python.sh`, matching Claude's configured command. `evals/code-review/README.md` lists the Python 3.9 gate. No hooks or tests changed, and no version-specific skips were added.

## Root cause and evidence

Before the fix, the requested Python 3.9 suite ran 81 tests and failed three existing HookProof assertions:

- `test_edit_inside_fixture_is_allowed`: `AssertionError: 1 != 0`
- `test_edit_to_docket_approvals_store_is_blocked`: `AssertionError: False is not true` (`v["blocked"]`)
- `test_every_verdict_matches_expectation`: `AssertionError: False is not true` (`self.proof["all_pass"]`)

Under `uv run --python 3.9`, the eval's bare `python3 -I` selected Python 3.9.25. Both edit requests crashed at `~/.claude/hooks/docket-owner.py:526` (`match call:`, `SyntaxError: invalid syntax`). With the same payloads and environment, the configured launcher selected Python 3.14.10 and returned the expected results: `0` for the scratch file and `2` for the protected approvals path. The fault was the eval bypassing the launcher, not the dotfiles hook.

After the fix, all five focused HookProof tests passed on Python 3.9.25. The full suite passed all 81 tests on both 3.14.10 and 3.9.25. `docket check` in the main checkout returned `valid: true` with no errors and unrelated ticket warnings.

## Review findings

- **Standards — Ready.** No findings. The change keeps interpreter selection with the installed hook launcher; the comment explains the external command contract.
- **Spec — Ready.** No findings. Both Python gates pass, the README documents the 3.9 gate, and the diff stays in scope. Dotfiles source changes were out of scope and not needed.
- **Risk — Ready.** No findings. The installed launcher is already required by HookProof's Bash check; the edit check now uses it directly. The real-hook probe and focused tests verify both allow and deny verdicts (proof level 4). Older or incomplete override hook directories without the launcher were not tested.

## Final gates

Commit and passing HEAD: `762552e2a337d4bbeab9956fb40d0204f889cd42`.

Recorded in this order (all exit 0):

1. `python3 scripts/check.py`
2. `python3 -m unittest discover -s evals/code-review`
3. `uv run --python 3.9 --no-project python -m unittest discover -s evals/code-review`

`closeout.py gate` printed `check_gate sk-uye: ok` and `gates fix/sk-uye-eval-py39: ok`. Receipt: `builds/sk-uye/gates.json` in the main checkout.

No remaining build work, browser checks, or child sessions.
