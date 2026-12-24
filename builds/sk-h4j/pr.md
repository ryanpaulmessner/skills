## Summary

`launch.py fallback` missed a real usage limit on the sk-mav build on 2026-12-17. Pi wrapped the 429 over two lines and printed its `/bug` hint last, so the last screen line was not the error. The coordinator had to switch the model by hand. This fixes the fallback to read hc's native error first.

```diff
 switch(ticket)
   screen(address)                    # current model + body
-  refusal(body)                      # last body line must be "Error: …limit…"
+  status = hc get address            # native status
+  refusal(body, status.msg if status.state == 'error')
+    native msg names a limit  -> "Error: <msg>"
+    else drop a trailing "If this looks like a pi bug, use /bug …" line
+    then the last body line must be "Error: …limit…" (unchanged guards)
```

The screen guards are unchanged. A quoted example, a later turn, a second error or text after the error still refuse. A native message counts only while the build is in `error` and names a limit.

Tickets: sk-h4j

## Evidence

- **Before:** `launch.py fallback sk-mav` printed `launch: no current provider limit error; inspect terminal`. The screen showed `Error: 429 You've reached your monthly Google AI Ultra allowance in third-party apps. … Learn more:` / `https://ai.dev/connect` / `If this looks like a pi bug, use /bug …`. hc's status `msg` held the full 429 text.
- **After:** new tests in `test_launch.py`:
  - That exact wrapped screen with the native message switches the model and records `Error: 429 You've reached …`.
  - `Error: Codex error: The usage limit has been reached` followed by the `/bug` hint switches.
  - A limit message while `idle`, a non-limit native error (401) or no message all refuse. Nothing is sent and no limit is marked.
  - All 11 fallback tests pass, and so do the full suite and the Python 3.9 suite (gates).

Nothing to try by hand: the live check is the next real usage limit on a Pi build.

## Merge Danger

**Door:** two-way

**Blast Radius:** small. Only `launch.py fallback` reads the change, and only on a stopped build.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
