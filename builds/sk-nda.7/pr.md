## Summary

A coordinator never files a question to merge or approve a pull request, in any repo. Lesson from today: I filed "Merge GW2 pull request 1?" as a docket question because GW2 is outside docket's config and so not on the Pull requests tab.

```diff
 dispatch, Close out step 6
-  Never file a merge question, including `docket question new --pull`.
+  Never file a question to merge or approve a PR, in any repo and whoever advises it, including
+  `docket question new --pull` and a confirm question with the PR URL as evidence. A repo outside
+  docket's config never appears on the Pull requests screen: say so in the line that carries the
+  link; Ryan then approves that PR in chat or adds the repo to docket's config.
 dispatch, Owner asks
-  Merge approval follows Close out step 6 instead.
+  Merge approval, in any repo, follows Close out step 6 instead: it is never a recorded question.
```

Also carries the coordinator's pending ticket, question and build records.

## Evidence

- **Before:** step 6 did not say what to do for a repo outside docket's config, and the new "record every ask" rule read as requiring a record.
  **After:** the case is named. `python3 scripts/check.py`: 0 errors (~2470/2500 tokens); dispatch script tests OK.
- No Try it section: two sentences of skill text.

**Not verified:** no fresh-session run of the new wording (the coordinator made this edit directly, at the owner's instruction). The stronger check, docket refusing such a question, is requested from the docket coordinator.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

🤖 Generated with [Claude Code](https://claude.com/claude-code)
