## Summary

A design pull request published in one run is no longer sent back by the Pull requests screen as "stale or duplicate Captured". This fixes a defect in pull request 109 (sk-pif).

```diff
 closeout.py publish, design build
   pr.md says:  Captured: <base tip> <build tip when the screenshots were taken>
   merge the base, commit the report; refuse if anything outside builds/ now differs
-  post pr.md as written              →  names a commit one behind the pushed head; docket sends it back
+  post the body with the final head  →  Captured: <base tip> <pushed head>
+  before pushing: docket pull check-body <that body> <base> <head> <tickets> --json
+    complete            →  push and post
+    gaps                →  refuse, listing each gap; nothing is pushed
+    any other failure   →  refuse
+    docket without the command  →  skipped, as before
```

`pr.md` in the main checkout stays as the coordinator wrote it. Docket's rule is unchanged and stays the only definition.

Written by the coordinator, not a build.

## Evidence

- **Before:** docket pull requests 227 and 229 were sent back; the body named 86acdc0 and the pushed head was 929e800. The updated one-run test failed the same way: the posted body carried the earlier commit.
  **After:** the posted `Captured:` head equals the pushed head. A second test feeds a refusing reply and three malformed ones (exit 1 with "complete", empty output, wrong version): each stops publish before anything is pushed or posted; a complete reply publishes, and the body docket was asked about is byte-for-byte the one posted.
- The real command's reply was probed in this repo and matches the shape the code reads: `{"version":1,"complete":false,"gaps":[{"subject":"","item":"design ticket","reason":"missing"}]}`, exit 1.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 278 tests OK under the current Python and under 3.9; `scripts/check.py` 0 errors.

**Not verified:** a real design publish accepted by the window without a hand edit. The docket coordinator's next design pull request will be the first.

## Merge Danger

**Door:** two-way

**Blast Radius:** publish

The posted line names a commit the screenshots were not literally taken at; it is written only after the script has proved the product code is identical. Publish now depends on docket's verdict: if docket's check is wrong, design publishes stop until it is fixed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
