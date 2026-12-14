## Summary

A coordinator that has opened a pull request now stops and waits for approval on docket's Pull requests screen. It no longer files a question to ask for the merge.

```diff
 dispatch, Close out step 6 (same correction in tickets, flow, finishing-a-development-branch)
-  Merge only after Ryan approves that PR in chat or docket's Questions screen
-  (a confirm question with the PR URL as evidence)
+  Send Ryan one line with the PR link, then stop and wait. Never file a merge question.
+  On "[docket question <id>] answered accept": docket question show <id> --json,
+  require a still-answered accept and a pull URL equal to this PR, then gh pr merge.
+  Do not merge on decline or reopening.
 pr template
+  ## Try it     # what to run or open and what you should see; omitted when nothing can be tried
 dispatch, Close out step 5
-  share the try-it in chat or docket's Questions screen
+  put it in the PR's Try it section; approving that PR accepts the try-it
```

Also carries the coordinator's pending ticket and question records.

## Evidence

- **Before:** given the old Close out text and a just-opened pull request, 5 of 5 fresh sessions proposed filing a docket confirm question (the mistake a coordinator made six times today).
  **After:** with the new text and the same prompt, 5 of 5 sent the link and stopped; none proposed a question. One quoted line per session is in the build report.
- `rg -n -i 'confirm question|question new' skills`: the only merge-related hit is the prohibition; the rest are build questions, interviews and go-marked work that cannot be built.
- Coordinator rerun on the branch: `python3 scripts/check.py` 0 errors (~2470/2500 tokens); dispatch script tests OK.
- No Try it section: this changes skill text only, and its effect shows the next time a coordinator opens a pull request.

**Not verified:** the Approve button and the merge-approval hook themselves were not exercised (dry-run sessions only). docket's own `--skill` text still suggests creating a pull question; the docket coordinator is fixing that.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every coordinator loads this text. If the Pull requests screen were unavailable, a coordinator would wait instead of asking; chat approval still counts where the merge-approval rule is off.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
