# sk-lnd build report

## Changed

- `skills/dispatch/brief-template.md`: when a question send is refused before delivery, save the question under the build worktree at `builds/<ticket>/question.md`, send only the tagged path, and wait. If the path-only send is refused, stop and wait. This takes precedence over the ordinary same-message retry rule.
- `skills/dispatch/SKILL.md`: coordinators open a question file when they receive its tagged path.
- `skills/dispatch/scripts/test_launch.py`: rendered-brief regression test checks the worktree path, exactly one path-only payload, precedence over ordinary retries, and the stop-and-wait instruction.

## Verification

The focused regression failed before the fallback was present. It passed alongside `test_round_from_findings` after the fix (`Ran 2 tests ... OK`). `git diff --check` passed, the worktree is clean, and `docket check` reported zero errors (unrelated warning about the completed children of epic `sk-i4k`).

Final ordered commands recorded by `closeout.py gate sk-lnd` in `builds/sk-lnd/gates.json`, each exit 0 at `b32a121703d51479174288864494a048b359b70c`:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final gate output: `check_gate sk-lnd: ok`; `gates fix/sk-lnd-refused-ask: ok`.

## Review findings

- **Standards:** Ready. Only the scoped prompt, coordinator guidance, and test changed. No open findings.
- **Spec:** Fixed the conflict with the existing instruction to retry any refused send; the fallback now takes precedence. No open findings.
- **Risk:** The full gate initially caught an Important regression in `test_round_from_findings`: repeating the coordinator address in the fallback changed a section of the brief meant to carry over unchanged. The fallback now specifies only the message payload and uses the address already supplied by the standing rules. The focused fix-round test and both dispatch suite gates passed after the fix. No open findings.

Not verified: live refusals or agent adherence to the prompt. The requested verification exercises actual brief rendering, not a live classifier or terminal send. No test terminals were started.

## Remaining work

No build work remains. At integration with `sk-oc9`, keep the fallback and its retry exception together in the fixed builder rules and verify they render once. Publication stays with the coordinator.

## Commits

- `927280488975ed73dc7cfe546145c132d50f52cf` — builder fallback and rendering test
- `91e8f39c9a47e0afacb19062bd54202d2b4bdcec` — coordinator guidance
- `d14266e60fa57f35d343b3292c3a3d39deb668a5` — fallback takes precedence over ordinary retries
- `b32a121703d51479174288864494a048b359b70c` — keep fallback stable across fix rounds
