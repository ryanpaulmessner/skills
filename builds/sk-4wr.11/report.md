## Summary

`--pair --headless --json` → flush verified JSON → name only newly started tabs `coordinator` and `chat`. Reusing both terminals skips Herdr entirely.

Tickets: sk-4wr.11

## Evidence

- **Before:** Two CLI tests failed: the fake app recorded no renames for a fresh pair or a new chat alongside a live coordinator.
- **After:** All 58 coordinator-start tests passed, including exact one-line JSON, reuse, unavailable app and rejected renames. With a five-second fake app stall, the JSON line arrived while the process was still running; lookup timed out and the command exited 0 without further output.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 444 passed in 238.113s on rerun after a 180s harness timeout.
- No live Try it: the brief requires fakes only. No Herdr terminals started.

## Merge Danger

**Door:** Two-way

**Blast Radius:** Narrow

Naming can extend process lifetime and the repository lock after stdout flush. Callers waiting for exit rather than a line still wait for naming.

## Review notes

Reviewed `0599ebe9bdf8fc727a8135bc35c2a176893e81e9...5b38352347c9826b896dcc86b1f507c1111546fd`.

- **Standards:** No findings. Reuses the existing naming helper and CLI fakes.
- **Spec:** No findings. Headless pairs always start with no preloaded layout, so naming uses the known space and the helper's guarded lookup. Single-role headless starts have no space and skip naming. Interactive behavior unchanged.
- **Risk:** No blocking findings. The stall probe verified early delivery to a pipe, not the live Docket window. The existing helper's two-second timeouts remain unchanged. Check for overlap with sk-s2a at publication; issue chats are outside this diff.
