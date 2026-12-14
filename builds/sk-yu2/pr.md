## Summary

Second part of the global coordinator role: the launcher and the role file now match the docket that is installed.

```diff
 coordinator-start --focus --expect ADDRESS REPO
-  accepted ADDRESS when docket reported it for the repo, even the global coordinator's
+  accepts only a live terminal labelled role=coordinator in that repo's main checkout;
+  anything else: one stderr line, exit 1, no focus
   (docket's window now focuses the global coordinator only with --global)

 skills/dispatch/global.md: route each notice by the repo's `source` in docket coordinator --json
+  own | repo_config  -> pass the notice to the repo's address and stop
+  covered            -> tell the owner once; merge only a verified approved pull request
+  unreachable | conflict | ambiguous | not configured | failed read
+                     -> tell the owner once what docket reported and how to start a coordinator;
+                        never merge, never assume the repo is covered
```

## Try it

Nothing new to click. In the docket window, focusing the global coordinator and focusing a repo's own coordinator should bring up two different terminals, as before.

## Evidence

- **Before:** two refusal tests failed (the old form exited 0 for the global address and for an unlabelled config address).
  **After:** 17 focus and global tests pass; refusals print nothing on stdout, one line on stderr, exit 1, and do not focus; focusing a repo's own coordinator still works.
- Five fresh sessions before and after, given a report in the new shape and four notices. Before: 5 of 5 routed correctly but 0 of 5 told the owner how to start a coordinator for the unreachable repo. After: 5 of 5 merged only the pull request for the covered repo, reported the unreachable repo with docket's reason and the start command without merging its approved pull request, left the ready ticket, and passed the fourth notice to that repo's coordinator.
- The shape and the window's launcher calls were given by docket's coordinator from docket's code and the installed binary; `docket coordinator --json` here shows it.
- 155 dispatch script tests and `python3 scripts/check.py` were rerun by `closeout.py publish` on the merged branch.

**Not verified:** no real merge by the global coordinator yet. The running global coordinator (t1dx) read the earlier role file at start; it has to re-read it after this merges.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

A repo whose coordinator is only named in docket's config (deprecated), with no labelled terminal, can no longer be focused with `--expect`; no repo is in that state today. Three repos are currently reported unreachable, so with this change the global coordinator will report them to the owner instead of acting for them, which is docket's intended reading until docket-v4f is decided.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
