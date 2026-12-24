## Summary

docket-sh3.7 moves docket's owner records out of `.git/docket` into `<data>/docket/records/<repo>-<hash>/`. Pi's shell and file checks now refuse writes there too. The old locations stay refused.

```diff
 check-file.py
   protect(path)
     under <data>/docket/approvals            -> approval refusal
+    under <data>/docket/records/…/approvals  -> approval refusal
+    under <data>/docket/records/…            -> owner-record refusal
     <git common>/docket/approvals (legacy)   -> approval refusal
   shell text ($VAR paths, bash -c, python -c, heredocs)
-    mentions docket/approvals                -> refuse
+    owned(text): approvals anywhere          -> approval refusal
+                 docket/records              -> owner-record refusal
```

It finds `<data>` as before (XDG_DATA_HOME or `~/.local/share`), so it works with both the old and new docket. Edit and write tools also go through dotfiles' `docket-owner.py`, which dot-xpw (dotfiles PR 113) updated for the new layout.

There's a second commit as well. `test.ts` still expected `scripts/sub/check` to need lint approval, but dotfiles dot-78e (cf0a59e) deliberately narrowed that to the four gate scripts. Three cases had been failing on main since then. The test now blocks those four scripts and allows `scripts/sub/check`. sk-8yn / dot-sj8 make dotfiles run this test when a hook changes.

Tickets: sk-em2

## Evidence

- **Before:** `node pi/house-guard/test.ts` on main: 339 ok, 3 FAIL (the stale lint cases). The new-layout cases against the old `check-file.py` give 23 FAIL.
  **After:** 384 ok, exit 0. Covered for both new-layout approvals and other records: redirect, `cp`, `rm`, `mkdir`, `cd` then a relative write, `bash -c`, `$VAR` (set and unset), `$(...)`, heredoc, `python -c` and `cp -t`. Legacy approvals are still refused. Ordinary files and non-record `<data>/docket/` files are allowed.
- `python3 pi/house-guard/live.py` (real Pi): refused the legacy `.git/docket/go/demo-1` and `.git/docket/approvals/…`, allowed `notes.md`, and refused `data/docket/records/repo-1234abcd/go/demo-1` and `…/approvals/demo/42/head.json`.
- `python3 scripts/check.py`: 0 errors. Both dispatch unittest runs (current and 3.9): 672 tests, OK.

Not covered: deleting a folder above the records (`rm -rf <data>/docket`). That's filed as sk-d4n.

## Merge Danger

**Door:** two-way

**Blast Radius:** pi-guard

Pi builds in every repo get stricter shell checks. Like the existing approvals check, the text match can refuse a command that only mentions `docket/records`. Once this is merged, the docket-sh3.7 install is unblocked.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
