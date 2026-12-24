## Summary

A coordinator send to an agy build can no longer pick an option from agy's quota menu. On 2026-12-18 a `hc send` into a build sitting on that menu pressed Enter on "upgrade" and opened Antigravity's upgrade page in the owner's browser.

```text
send_to_build(address, message)        # round and fallback sends
  Pi build      → hc send (unchanged)
  agy build     → hc read
                  quota menu open? → hc keys esc, reread (≤2s)
                  menu still open or editor not empty → refuse, send nothing
                  → hc send
```

- `model_fallback.py` recognizes "Individual quota reached … Resets in <time>" as a usage limit, on one line or two. `fallback` accepts an agy build that shows `blocked` on that menu.
- `models.md`: an agy quota stop is a usage limit. Record it, wait or ask, Escape before any send, and never choose upgrade or top-up. `launch.md` **Fix round** gets one sentence.

Tickets: sk-0dz

## Evidence

Nothing to try by hand: it only acts at a real agy quota stop.

- **Before:** a send into the open quota menu selected `/upgrade` (t2pk, 2026-12-18).
  **After:** fake-`hc` tests, each failing before the change:
  - `test_agy_round_closes_quota_menu_with_escape_before_send`: Escape comes before the send.
  - `test_agy_round_refuses_when_quota_menu_stays_open_or_editor_not_empty`: nothing is sent.
  - `test_agy_fallback_recognizes_quota_menu_in_blocked_state`
  - Quota banner parsing: single-line, two-line, boxed, and a quoted example that must not match.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python (557 OK) and on Python 3.9: all pass.
- **Not verified:** a live quota screen. The menu wording comes from the incident record, not a capture, because quota was available. The empty-editor layout was checked on a live agy screen.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Sends to agy builds now refuse when the editor can't be confirmed empty. If agy's layout changes, a coordinator falls back to sending by hand after inspecting the build. Pi sends are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
