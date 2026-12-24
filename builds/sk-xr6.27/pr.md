## Summary

Relaunching a build no longer leaves files that make publish fail. recovery.md now says where to put a stopped attempt's brief and loop: outside the checkout. Publish's documents refusal names the file and that rule.

```diff
 recovery.md
+  Abandoned attempt records: keep the active brief and loop.md in builds/<ticket>/;
+  snapshots of stopped attempts go in ~/.local/state/dispatch/abandoned/<repo>/<ticket>/<attempt>/
 closeout.py publish, documents step
-  "builds/x-1/abandoned-2026-12-17/brief.md: not a document layout path"
+  … plus a pointer to recovery.md → Abandoned attempt records
```

Snapshots are local recovery material, not round records, so they stay out of git and need no docket layout change. Restart and resume already reuse the active records.

Tickets: sk-xr6.27

## Evidence

- **Before:** `test_publish_refuses_abandoned_attempt_with_recovery_hint` reproduced docket's case. The refusal didn't point to the rule.
- **After:** two new CLI tests pass, along with five neighbouring publish tests (fake docket, real git).
  - A restart with archived snapshots publishes only the current records.
  - The refusal names the file and the rule.
- **Fresh Pi sessions:** 5/5 gave the documented archive path.
- **Leftover scan:** none in docket, dotfiles or form-engine `builds/`. Docket's `xg4.13` folder was already moved.
- **Gates:** `scripts/check.py`, and the dispatch suite on both Pythons, pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** recovery docs

One doc rule and a longer error message.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
