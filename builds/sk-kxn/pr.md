## Summary

The model fallback policy for Pi builds lives in one place: dispatch step 3, "Billing and fallback".

```diff
 pi-wait exit 5
-  LIMITED -> post a usage-limit card, wait for Ryan
+  LIMITED provider=<p> model=<m>
+    Astra limited       -> continue the same session on Opus, progress note, no card
+    Opus limited / hold -> usage-limit card (as before)
 close-out fix rounds
+  3 rounds without a clean review -> next round on the newest Fable Pi lists
```

- Exact keystrokes to switch the model of a running session (`/model`, then `/bifrost pin` alone, Enter as its own command).
- implement skill: its Pi model-tier and three-round rules now point to dispatch.

## Evidence

- **Before:** three usage-limit cards on 11-10 all answered "Switch to Opus"; two stuck-review cards answered "use fable 5.2".
- **After:** `pi-wait` tests for the model in the LIMITED line (Astra, Opus after a switch, narrow footer, prose). `python3 -m unittest discover -s skills/dispatch/scripts`: 75 tests OK. `scripts/check.py`: 0 errors. The model switch was tried in a scratch tmux server.

## Merge Danger

**Door:** two-way. Skill text and one output line.

**Blast Radius:** coordinator handling of usage limits. An Astra limit now moves a build to Opus (API billing) without a card. Anything matching the whole `LIMITED` line exactly would see the extra fields; nothing in this repo does.
