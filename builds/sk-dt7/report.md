## Summary

`coordinator-start <repo> --pair --headless --json --expect ADDRESS`

```text
Verify live repo coordinator → start only missing chat in its space → print both roles
Wrong, ended or scoped coordinator, or chat elsewhere → refuse before launch
```

## Evidence

- **Before:** `test_pair_headless_expected_coordinator_starts_then_reuses_chat` exited 2: `--headless cannot be used with --focus or --expect`.
- **After:** The CLI launched only `owner-chat` in `custom`, then reused it without another launch. Both calls printed `{"coordinator":{"address":"t4","role":"coordinator"},"chat":{"address":"t9","role":"owner-chat"}}`. No `herdr-app` calls.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 416 tests in 251.603s, OK (rerun after a 180s tool timeout).
- No visual change or live trial: the brief requires fake terminals only. No scratch terminals started.

## Merge Danger

**Door:** Two-way. Reverting restores the argument refusal.

**Blast Radius:** Dispatch. Recheck the scoped-address refusal when merging sk-e21, which edits the same script.

## Review notes

Reviewed `8945facaa29b9d6bf3d70e113160978c0d0f917b...c490fba2da7fe1e8a3008989b88f66cb775c1764`.

- Standards: No open findings. Reuses `PAIR_STARTS`, the repo lock and the existing `hc get` verification.
- Spec: Fixed acceptance of scoped addresses and the wrong refusal when the role changed after listing. Both regression cases now exit 1 with the expected message and no launch. No overriding ticket note.
- Risk: No open findings. Existing focus and headless JSON tests pass; non-pair headless `--expect` remains invalid. Real cross-machine execution and the sibling merge were not tested.