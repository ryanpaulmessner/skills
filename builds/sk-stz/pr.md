## Summary

After a Herdr restart, coordinator and chat tabs come back as plain shells that keep their `role` labels. `coordinator-start` (and docket's Start coordinator and chat buttons) saw those labels, printed "already running at tX" and launched nothing. Now a labelled terminal counts only when an agent is actually running in it, using the same rule as docket's own reachability check.

```diff
 coordinator-start [--pair] <repo>
   existing(role)
-    any live terminal with role=<role> → "already running"
+    live + agent_running (Herdr status.app is the foreground program) → "already running"
+    live, no agent → stale
   for each role to start (coordinator, owner-chat with --pair, global, issue chat)
+    retire(stale): check every stale shell is idle (foreground argv == its own shell argv),
+                   else refuse and close nothing;
+                   drop role=, hc kill the shell (it holds the terminal name),
+                   return its session label (newest wins)
+    resume that session unless --fresh or a different agent was asked for
-    recovery(finished history) → resume or start fresh
+    else recovery(finished history) → resume or start fresh
```

Tickets: sk-stz

`eed9df5` is docket-chat's coordinator fix, built when no coordinators were reachable and live-verified then. `4abe9f9` extends it to the owner chat (`--pair`, as Ryan chose in docket), refuses to close a shell with no verified `argv`, checks every stale shell before closing any, and adds tests.

## Evidence

- **Before:** the skills chat button printed `skills-chat: already running at t2fx` into a bare `zsh` tab labelled `role=owner-chat` and started nothing. The same happened to coordinator tabs for docket, skills and dotfiles after the restart.
  **After:** `test_coordinator_start.py` (77 tests) covers a bare-shell coordinator, a bare-shell owner chat (`--pair`, `--pair --headless --json` as docket's button calls it, `--pair --fresh`), both together (including `session-agent=pi`), missing or invalid session labels starting fresh, a live agent staying "already running", and a busy or unverifiable shell refused without closing anything.
- Live, read-only: `agent_running` is false for the real bare-shell chat `t2fx` (`status: null`, foreground `zsh`) and true for the live coordinator `t2j7` (`claude-code`, foreground `claude`). Applied before the hardening commit, `eed9df5` recovered the docket, skills and dotfiles coordinators live in new terminals. Only docket resumed its session (`t1fx` → `t2j6`). The skills (`t75` → `t2j7`) and dotfiles (`t16s` → `t2j8`) shells had no session label, so those coordinators started fresh.
- Gates: the full dispatch suite on the current Python and on Python 3.9, and `scripts/check.py`.

## Try it

After merge, if a coordinator or chat tab ever comes back as a plain shell, click Start coordinator (or the repo's chat button) in docket. The shell closes, a new tab starts and resumes the old session. Today's skills chat shell (`t2fx`) already had its label removed by hand, so it is no longer picked up. To get that old chat back, run `claude --resume e1829b60-7203-4980-ade7-9f4ad162850a` in the skills checkout.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinator start-up

`coordinator-start` now closes idle labelled shells it finds for the role being started. It refuses, and closes nothing, if any of them runs something other than its own shell.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
