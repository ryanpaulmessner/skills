## Summary

Restarting a build after two failed attempts no longer needs a manual `hc rm`, and retire removes every finished attempt the build left behind.

```diff
 launch.py
+  earlier_attempt(row, name, ticket, tree)
+    finished, same name, cwd == worktree, ticket= label, not issue-chat or scratch,
+    confirmed by both hc ls and hc get; any error → False
 available()
   same name:
+    earlier attempt → skip      # hc run --name needs uniqueness among live terminals only
     otherwise → "name in use"
 closeout.py retire terminals()
+  also earlier attempts and their finished children; live or unrelated terminals untouched
```

Tickets: sk-9mt

## Evidence

Nothing to try by hand until a build fails twice.

- **Before:** on 2026-12-18 the dotfiles coordinator recovering dot-vu4 got `name in use` on the third `restart` until it ran `hc rm` on the first attempt. Retire later left the second attempt behind.
  **After:**
  - `test_restart_after_two_failed_attempts`: failed before with `name in use: demo-build`, passes now.
  - `test_restart_refuses_unrelated_same_name_terminal`
  - `test_retire_removes_earlier_attempts_only`: failed before (removed only the recorded terminal), now removes `t1c t1 t2 t3`.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.
- **Not verified:** a live restart against real `hc`. `hc run --help` and `hc rm --help` confirm the name rule and removal of finished terminals.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Restart and retire treat matching finished attempts as the build's own.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
