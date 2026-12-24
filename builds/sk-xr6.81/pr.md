## Summary

Pictures pushed to the public `pr-assets` branch can no longer carry the owner's real name. Before a push, dispatch checks the text the pictures were made from and the report for any name listed in the local `DISPATCH_OWNER_NAMES`. If it finds one, it refuses, naming the file and line. On 2026-12-22 the docket coordinator caught design mockups for docket-c9s.7 crediting a request to the owner by first name; nothing enforced it.

```diff
 design round pictures
-  coordinator pushes reviewed PNGs to pr-assets by hand (closeout.md)
+  closeout.py design-images <ticket> --png TICKET/CHANGE/FILE.png
+    coordinator terminal only; builder's draft report must exist first
+    owner-name check on the prototype's added lines, untracked fixtures, draft report, design pack
+    pushes only the listed PNGs, pinned to a full commit; prints the Image: lines
 closeout.py publish with an evidence manifest
+  same check on the branch's added lines, capture fixtures and the report before pushing pictures
 file-design-question.py
+  same check on the final report before filing the question
```

Tickets: sk-xr6.81

## Evidence

- **Before:** with a made-up owner name configured, a fixture saying `Raised by Alex in owner chat` reached a scratch remote's `pr-assets` through the design-round push, and the manifest publish returned 0.
- **After:** both paths refuse before any ref moves, naming the file and line. `Raised by Sam in owner chat` passes. A mention already on the base passes; only added lines and new files count. With no names configured, the check refuses and says how to set them. Binary files are skipped. Picture-publish, design-images and design-question tests pass against real temporary Git remotes.
- No real owner name in the diff.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** every repo's picture publishes, design images and design questions

Before merging, set `DISPATCH_OWNER_NAMES` (comma-separated names to block) in your local untracked shell config, for example `~/.zshrc.local`, and restart the coordinators. Until it's set, those three steps refuse with "owner names not configured". Pictures themselves are not read; reviewing the captures still matters.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
