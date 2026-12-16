## Summary

docket-v4f (docket pull request 156, not installed) will report a repo as covered by the global coordinator, with a `warning`, when the repo's own coordinator cannot receive notices. This makes the global coordinator pass that reason on in docket's words.

```diff
 global.md, source "covered": tell the owner once
+  with `warning`    → name the repo and quote the warning verbatim;
+                      never remove the label, message that terminal
+                      or answer its dialogs
   without `warning` → "<repo> has no coordinator. Run coordinator-start …"
   (the merge rule for a verified approved pull request is unchanged)

 orient
+  a covered repo's `warning` is shown beside the repo in Live state,
+  not as a failed read
```

The coordinator also changed "List these repos" to "List parked repos" in orient, so the Parked rule cannot be read as applying to covered repos.

## Try it

Nothing to try until docket-v4f is installed. After that, a repo whose coordinator is stuck on a dialog should produce one message from the global coordinator quoting docket's warning, e.g. "t5 cannot receive notices. Remove its role=coordinator label."

## Evidence

- **Before:** fresh global-coordinator sessions given a ready notice for a covered repo with a warning: 0 of 5 quoted it; all five said the repo had no coordinator and advised `coordinator-start`.
  **After:** 5 of 5 quoted the warning verbatim with the repo and ticket in one message, gave no start-up advice and took no action on the terminal.
- Without a warning, 2 of 2 kept today's "has no coordinator" message.
- `python3 scripts/check.py` → 68 skills, 0 errors. `global.md` 2,533 bytes; orient `SKILL.md` 10,903 bytes.

**Not verified:** a live run against docket-v4f, which is not installed. The orient clause was checked by reading, not by a fresh-session test.

## Merge Danger

**Door:** two-way

**Blast Radius:** wording

Text only, and inert until docket sends a `warning`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
