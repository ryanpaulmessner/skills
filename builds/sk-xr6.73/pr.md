## Summary

`link.py --apply` now tells docket that dispatch understands its consumer contract v1, and that `coordinator-start` can open issue chats. Docket installs stop naming the launcher as behind. Docket's window can drop its "Issue chat unavailable" banner and show Chat about this again.

```diff
+skills/dispatch/scripts/docket_contract.py check|declare
+  compares `docket contract --json` with the pickup values and fields dispatch reads
+  (ready --go, capacity, slot ask, slot redeem, stalled); names any gap
 scripts/link.py --apply
   links skills exactly as before, then
+  check passes  -> write ~/.config/docket/consumer-contract/launcher.json atomically:
+                   {"version":1,"issue_chat":true,"executable":"<resolved coordinator-start>"}
+                   (issue_chat false, no executable, if coordinator-start --help lacks --issue)
+  check fails   -> keep any old declaration, print "link: launcher not declared: …", exit 1
```

Tickets: sk-xr6.73

## Evidence

- **Live:** against the installed docket (main 7a422b75), `python3 skills/dispatch/scripts/docket_contract.py check` refuses with exactly the four row `id` fields dispatch reads since PR 339 and docket hasn't listed yet: `capacity.granted[]`, `capacity.launching[]`, `slot redeem.launch`, `slot redeem --self`. docket-nwi.54 adds them; no other field is missing.
- **Before:** there was no declaration, so docket installs named the launcher as behind, and the window showed "Issue chat unavailable" on every screen.
- **Tests:** v1 passes and writes the file with a temporary HOME. An unknown pickup, an unlisted field or an unknown version fails, names it and writes nothing. Without `--issue` it writes `issue_chat: false`. An incompatible docket, or none, still links skills, keeps the old file and exits 1. The dry run writes nothing. `guard-hook.json` is never touched.
- **Review:** round 2 linked nothing when the check failed; round 3 fixed it.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** what `link.py --apply` writes for docket

Merge only after docket-nwi.54 and docket-1ph.15 are installed. nwi.54 lists the four `id` fields, without which `link.py --apply` declines to declare. 1ph.15 makes docket's installer reader accept the full file; today it reads only `{"version"}`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
