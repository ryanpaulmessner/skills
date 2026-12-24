## Summary

`coordinator-start <repo> --pair --headless --json --expect ADDRESS`

```text
Verify live repo coordinator → start only missing chat in its space → print both roles
Wrong, ended or scoped coordinator, or chat elsewhere → refuse before launch
```

## Evidence

- **Contract:** docket-qe3's build report, section "Launcher contract and remaining work": argv `coordinator-start --pair --headless --json --expect ADDRESS PROJECT`; under the lock, refuse a missing, ended, wrong or changed coordinator before starting anything; never start a coordinator; one JSON object on stdout. A coordinator other than ADDRESS (including none) is refused by the existing `--expect` check; only chat is in the start plan.

- **Before:** `test_pair_headless_expected_coordinator_starts_then_reuses_chat` exited 2: `--headless cannot be used with --focus or --expect`.
- **After:** The CLI launched only `owner-chat` in `custom`, then reused it without another launch. Both calls printed `{"coordinator":{"address":"t4","role":"coordinator"},"chat":{"address":"t9","role":"owner-chat"}}`. No `herdr-app` calls.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 416 tests in 251.603s, OK (rerun after a 180s tool timeout).
- No visual change or live trial: the brief requires fake terminals only. No scratch terminals started.

## Merge Danger

**Door:** two-way

Reverting restores the argument refusal.

**Blast Radius:** small

Only the new flag combination changes. Recheck the scoped-address refusal when merging sk-e21, which edits the same script.

**Not verified:** a real call from the docket window on another machine.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
