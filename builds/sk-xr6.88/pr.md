## Summary

When a build launched without a design turns out to change something you see, the coordinator can now publish that build's own mockups and file them as your design question. They used to push pictures by hand. `design-images` accepted only a mockups-only design round. On 2026-12-23, docket's coordinator pushed six PNGs to `pr-assets` by hand for docket-xg4.42.

```diff
 closeout.py design-images <ticket> --png <ticket>/<option>/<name>.png …
   mockups-only design round: unchanged
+  running build: allowed when each pictured ticket has the docket `design` label
+    reads untracked PNGs under .pi/design/ in the build worktree
+    refuses a tracked PNG ("keep mockups out of the build branch")
   both: coordinator-terminal, worktree, base and owner-name checks; pinned pr-assets URLs
 closeout.md: Visible after launch, publish before filing the design question
```

Tickets: sk-xr6.88

## Evidence

- **Before:** a running build was refused with `design-images needs a mockups-only design round`.
- **After:** a labelled running build publishes pinned `Image:` URLs, and the fake remote receives exactly the reviewed bytes. An unlabelled ticket is refused, naming the label, and so is a PNG committed to the branch. The mockups-round tests still pass (9 design-images tests).
- **Review:**
  - Round 1 first required a recorded owner pick, which can't exist before the question; the gate is now the label.
  - Round 1 also read the pictures from the committed head; round 2 keeps them untracked so they never enter the product PR.
- **Gates:** `scripts/check.py`, the stage-log check and mutants, the merge-approval check, and the dispatch and `scripts` suites on both Pythons, all pass.

## Merge Danger

**Door:** two-way

**Blast Radius:** `closeout.py design-images`

Mockups-only rounds behave as before. A running build can publish only for a ticket labelled `design`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
