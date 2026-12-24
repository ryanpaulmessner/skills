# sk-xr6.86 — Instruction creation order

## Changed

`skills/dispatch/scripts/instruct.py` now records each instruction’s zero-based creation-note index as `created_order` and includes it in `status <ticket> --json`. Outcomes still update only the existing latest-note `order`; row order, binding, and other commands are unchanged. The module docstring documents both indices. `skills/dispatch/scripts/test_instruct.py` checks the two resume histories and the existing JSON contract with the added field.

Commit and passing HEAD: `87fe7be0d5da8053601ef23cc7b2ba2daaa5bb3b`. Reviewed against `9f532f24e527a72b6d50d1e93d2c42bb62af9f98`. Worktree clean.

## Evidence

- **RED:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py -k distinguishes_resume` failed at `assertNotEqual`: both CLI calls returned the same JSON, with stop `order: 2` and resume `order: 4`. Latest outcome positions alone lost the relative creation time.
- **GREEN:** the same command passed. The after-stop resume has `created_order: 3 > 2`; the premature resume has `created_order: 1 < 2`. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py` passed all 21 tests.
- `docket check` in the main checkout returned `valid: true`, with unrelated ticket warnings.

## Review findings

- **Standards — Ready, no findings.** The change adds a required field initialized by the existing parser. It adds no dependency, transition, or second parser.
- **Spec — Ready, no findings.** Both indices use the same note enumeration. The test covers both sides of the comparison. Existing exact-output tests cover row order, binding, empty tickets, and human status output. No note writes were added.
- **Risk — Ready, no blocking findings.** The additive JSON field leaves existing values and row order intact. At proof level 4, the committed CLI passed all six status tests (`nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py -k status`), including the assertion that ticket status only calls `docket show x-1 --json`. External consumers that reject unknown fields must accept `created_order`; no in-repo strict consumer was found.

## Final gates

`closeout.py gate sk-xr6.86` ran from the main checkout in Herdr terminal `t76k` (exited; no test sessions launched), with the following `--gate` commands in order. Each exited 0; `builds/sk-xr6.86/gates.json` records the passing HEAD above.

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Terminal output:

```text
check_gate sk-xr6.86: ok
gates fix/sk-xr6.86-created-order: ok
```

## Remaining work / not verified

No remaining work in this ticket. The downstream Foreman adapter and integration with sibling sk-xr6.65 are outside this build and were not tested. No browser or live terminal behavior changed.
