## Summary

```text
Check mockups → file a pictured design question per ticket → retire
  retire: verify pr-assets pins + open design questions → remove the build
  discard: keep the existing checks, but skip pins and questions
```

`skills/dispatch/closeout.md` now puts the design questions before retirement. `skills/dispatch/scripts/closeout.py` refuses before teardown if any ticket lacks an open `design` question; the refusal gives the filing command for each missing ticket. The `design` stage and `design → build` transition are unchanged.

## Evidence

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_round_to_publish` failed with `AssertionError: 0 != 2`. The CLI retired the prototype despite having valid pins and no open design question.
- **After:** The same test passed. `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k round` passed all 13 tests. Fake docket and hc tests cover missing, answered, and non-design questions; per-ticket refusal in a batch; preserving the worktree, branch, terminals and loop on refusal; retirement with all questions open; and discard without questions.
- **Final gates:** `check_gate sk-xr6.20: ok` and `gates fix/sk-xr6.20-design-order: ok`. `builds/sk-xr6.20/gates.json` records exit 0 for these commands, in order, at clean HEAD `0a514c5e2b908c9e4c3c178295d6f2120a093295`:
  1. `python3 scripts/check.py`
  2. `python3 .claude/skills/verify-factory-stage-log/check.py`
  3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- `docket check` in the main checkout reported `valid: true`, no errors, and unrelated ticket housekeeping warnings. No browser trial applies; the regression is in coordinator CLI teardown.

## Merge Danger

**Door:** two-way. **Blast Radius:** dispatch. The new check affects normal design-round retirement only. A docket read failure now blocks that retirement rather than letting it proceed without proof of an open question.

## Review notes

- **Standards:** Ready. Reuses the existing docket list and open-status helpers inside the existing retire preflight. No findings.
- **Spec:** Ready. The CLI tests exercise every requested case and verify the real-build follow-on still launches after a pick. No findings.
- **Risk:** Ready. The regression proves that the missing-question refusal happens before teardown. The question list is a preflight snapshot, not an atomic lock against a concurrent owner answer; live owner interaction was not tested. No changes to docket, stage logging, or launch.
- **Remaining:** Coordinator publication only. Gate terminal `t399` finished with exit 0; no test-agent terminals were started.
