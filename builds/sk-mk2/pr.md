## Summary

`hc-contract.py` gives the same result on every run. Its wait check expected a live target to time out, but `hc wait <address>` also returns when a message arrives for the caller. So a coordinator message during the check failed it with `reason: message`. The explicit-address wait now runs without `HC_TERMINAL_ID`, and a mismatch prints hc's full reply.

```diff
 hc-contract.py check()
-  hc wait <target> --timeout 1                  (caller's identity → a message to the caller ends the wait)
+  hc wait <target> --timeout 1, without HC_TERMINAL_ID
   expect reason=timeout, ended=false
-  else "expected a timeout on the live terminal"
+  else "expected a timeout on the live terminal; got <full JSON reply>"
```

Tickets: sk-mk2

## Evidence

- **Before** (hc 0.1.23, live): the first instrumented run failed when the coordinator sent a message, with reply `{"reason": "message", "from": "t2j7", "ended": false, …}`.
- **After:**
  - `hc-contract.py` passed 50 of 50 consecutive runs while messages were arriving.
  - A probe aimed at a finished terminal still fails, printing `{"ended": true, "reason": "exit", …}`.
  - `test_hc_contract`: the two new assertions failed on the old code and pass on the fix (6 tests).
- **Gates:** `scripts/check.py`, `hc-contract.py` and the dispatch suite pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** hc contract check

Only the check's own wait changes; dispatch's waits are untouched.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
