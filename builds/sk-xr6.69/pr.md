## Summary

A design pull request keeps its screen capture when main moved only in tests, docs or records. Before, `closeout.py publish` required the `Captured: <base> <head>` line to name exactly the current base and head, so any move of main forced a fresh capture. On 2026-12-21 the docket coordinator's docket-1ph.4 was refused three times this way although main's only change was test-only; each refusal cost a slot grant and a build round.

```diff
 publish, design PR (Captured: B H in Evidence)
-  refuse unless B == current base and H == branch head
+  B must be an ancestor of the current base, H an ancestor of the publish head
+  carry when H..head touches only builds/, tickets/, docs/specs/, *.md or test files
+  otherwise refuse, naming up to ten changed paths and the Captured line to use
   body posted to GitHub names the current base and head (docket requires it)
```

- Every retry checks the capture again; the pending-retry file no longer grants an exception.
- A file renamed from source into tests counts as a source removal.
- Not included: a per-repo list of screen paths. `x-house` keys are validated in `scripts/check_factory.py`, so it needs its own change.

## Evidence

Nothing to try by hand without a design build to publish.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_design_publish_carries_capture` failed with `refused at check_publish ... recapture the final comparison` after main changed only a test.

  **After:** it publishes, leaves `pr.md` unchanged and posts the new base and head.

- Eight more CLI tests with real Git pass:
  - a source change refuses and names the file;
  - a source file renamed into tests refuses;
  - unrelated history with the same tree refuses;
  - the check runs on the merged head;
  - a retry after a documents commit carries;
  - docket checks the exact body GitHub gets.
- Two older tests expected refusals the new rule accepts. Each now refuses a capture from unrelated history, and its old case is a passing test.

## Merge Danger

**Door:** two-way

**Blast Radius:** design pull requests in every repo dispatch publishes

A stale capture could now publish when the only changes since it are Markdown or tests in a repo whose screens are built from those files. No repo publishing design PRs today renders its screens from Markdown.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
