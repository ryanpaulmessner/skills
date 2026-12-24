## Summary

The hc contract now exercises every hc call shape the house scripts use, against the real installed hc. A static scan fails when a script adds an hc call the contract doesn't cover. This change was prompted by hc 0.1.23, which changed `exec --json` to base64-encode stdout and stderr and forward stdin only with `-i`. That silently broke docket's Mac updater, and the old contract didn't catch it.

```diff
 hc-contract.py   (run after an hc upgrade; a gate in this PR)
-  a handful of shapes: run, wait, send, get, ls
+  22 shapes from one declared table: the 20 used by dispatch scripts and coordinator-start,
+  plus run --bg without --json and exec --json -i
+    keys (both forms) reach the PTY · interrupt reaches the child · label set/clear
+    ls --label / --all · run --cwd lands in the asked directory · exec base64 + stdin
+  cleanup: kills only its own terminals (by generated name or nonce labels), never unrelated ones
 test_hc_calls.py   (new)
+  scans the scripts' hc argv and fails on a shape the table doesn't cover, naming file:line
```

hc doesn't change, and neither do docket's and dotfiles' callers. The build's report lists those callers, grouped by subcommand, for their coordinators.

Tickets: sk-xr6.32

## Evidence

- **Contract on this machine:** `hc 0.1.23 contract passed: 22 call shapes (t4t4 removed)`. I ran it again myself, from the coordinator terminal, after the build's run.
- **Old-style exec, caught:** run against a stand-in hc that returns plain-text `exec` output, the contract exits 1 with `hc exec --json -i: expected base64 stdout and stderr`. Before this change, that test passed when it should have failed.
- **New hc call, caught:** a scan given an added `hc ls --table` fails, naming `coordinator-start:631: uncovered hc ls --table`.
- **Gates:** all four pass at 7f31644 on base 498a41f:
  - `scripts/check.py`
  - `hc-contract.py`
  - the dispatch suite on both Pythons

## Merge Danger

**Door:** two-way

**Blast Radius:** hc contract

This touches only the check and its tests. No caller changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
