## Summary

A design question filed in docket's new form (one shared Before per change, one After per option, for the grid card) now leads to a build that publishes, and the skills tell coordinators to file that form.

```diff
 closeout.py publish, reading the question's design options (per change)
   ["URL", ...]                                  old list form: still accepted
+  {"before": "URL", "after": "URL"}             new: after required, before optional
+  a missing after, any other key, an empty or non-string value   → refused
+  lists and named sides mixed in one question                    → refused
   the approved option must have at least one change              (unchanged)
   every proposal picture, both sides, all options, may not be reused as a
   pull request Before/After capture                              (unchanged, now covers named sides)

 to-tickets step 2, tight-spec
-  Give each pictured option distinct files, even for Before.
+  Give each change its shared before once, on the first option showing it; omit it for a
+  new screen; one after per option; same fixture, state, width and capture path on both sides;
+  one --evidence per distinct URL; at most 16 pictures; never mix the two forms.
```

## Evidence

- **Before:** new test `test_named_design_publish` failed at publish with `invalid change or images for x-1`.
  **After:** it passes: a shared Before, an After-only option, an empty "Neither", malformed unselected options refused, and reuse of each proposal picture refused.
- The exact recipe JSON from the skill text was accepted by the installed docket in a scratch repository with a temporary home, and read back unchanged. No real question was filed.
- Dispatch suite 233 OK under the current Python and under 3.9.25; `scripts` suite OK; `scripts/check.py` 0 errors (build's run; publish reruns the gates).

**Not verified:** no real design build has been published from a new-form question yet. Design-round image proof and retire do not read the options, so they are unchanged.

## Merge Danger

**Door:** two-way

**Blast Radius:** design gate

After this merges, coordinators file the new form. A repo whose docket is older than the grid card would refuse it at filing; the skill says to confirm that first.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
