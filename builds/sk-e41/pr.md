## Summary

The live pi probe for the guard (`pi/house-guard/live.py`) no longer hangs when its caller has an open pipe on standard input, and a probe that does not finish says so in one line instead of a traceback.

The ticket blamed a busy machine. That was wrong: `pi -p` reads piped standard input to the end, so pi sat waiting for input and never sent a request.

```diff
 subprocess.run(["pi", "-e", …, "-p", "fixture"],
-               stdout=PIPE, timeout=35, check=True)
+               stdin=DEVNULL, stdout=PIPE, stderr=PIPE,
+               timeout=HOUSE_GUARD_LIVE_TIMEOUT or 35, check=True)
+
+on timeout → exit 3, one line:
+  "Probe did not finish: pi took longer than N seconds. This says nothing
+   about the guard. Model requests received: 0. Last pi event: none. …"
+pi exits non-zero → one line with the end of pi's error output
```

## Try it

From the main checkout after merge:

```sh
sleep 100 | python3 pi/house-guard/live.py
```

Expect the three usual lines (Go mark refused, `notes.md` allowed, approval refused) within about a second, not a 35 second wait.

## Evidence

- **Before:** `sleep 100 | python3 pi/house-guard/live.py` → `subprocess.TimeoutExpired … timed out` with a traceback. With diagnostics added and the input still inherited, six runs in a row stopped with "Model requests received: 0. Last pi event: none".
  **After:** the same six-run sequence → exit 0 every time; `sleep 100 | python3 pi/house-guard/live.py` → the three expected lines.
- `HOUSE_GUARD_LIVE_TIMEOUT=0.01 python3 pi/house-guard/live.py` → the one-line message, exit 3.
- `nice -n 19 node pi/house-guard/test.ts` and `python3 scripts/check.py` pass (run at publish).

**Not verified:** no automated test covers the probe itself; it starts a real pi, so the evidence is the runs above.

## Merge Danger

**Door:** two-way

**Blast Radius:** probe

Only the probe script changes; the guard itself is untouched.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
