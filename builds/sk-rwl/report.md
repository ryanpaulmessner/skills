## Summary

```text
docket branch --json
  ticket checkout → tickets, briefs, loop, reports, gate receipts and PR source
  code_repo       → build worktree, branch, origin, PR and merge checks
  no code_repo    → existing single-checkout workflow
```

## Evidence

- **Before:** Launch looked for `origin/work` in the ticket repo. Sync tried that repo’s missing origin. **After:** CLI tests with fake docket and real local Git repos create the build beside the code checkout, push only to its bare remote, regate and verify approval, then retire without deleting the ticket repo’s same-named branch.
- `python3 scripts/check.py`: 68 skills, ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 470 tests in 281.299s, OK. `git diff --check` clean. `docket check` valid; unrelated sk-rsv warning.
- No visual change or preview. Real linked output needs a scratch run after docket-uh3 merges. No live GitHub operations or child terminals.

## Merge Danger

**Door:** Two-way for the scripts. Reverting does not undo pushes or restore retired branches.

**Blast Radius:** Dispatch

Merge only after docket-uh3. A wrong checkout could publish or delete the wrong branch. Dispatch validates the checkout and checks worktree ownership before publish and removal.

## Review notes

Reviewed 6ec822770a7188b6fbe7090d2bfd5e1f25ed2fcd through 2d43b3c and 8b4d41c.

- **Standards:** No open findings. Shared project reader and lock order; existing command plans and sync transaction retained. No record format changes.
- **Spec:** Fixed an important launch gap: a linked default base used HEAD even on an unrelated branch. Regression now checks the named branch and refusal after a link change. Prepare/start tested; restart and round ownership checks inspected.
- **Risk:** Fixed an important sync gap: a local code change under `questions/` was treated as a coordinator record. Regression now requires refusal. Launch, sync and close-out lock ticket then code; unlinked branch selection still refreshes after fetch. No outstanding Critical or Important findings.
- **Publish:** Tested code-only push, GitHub cwd, gate execution without copied records, and ticket-side receipt. Reviewed evidence object and asset push routing.
- **Approved:** Tested code PR lookup and pinned merge command with tracked ticket checkout. Real docket pull mapping remains unverified.
- **Regate:** Tested code trial worktree and ticket-side receipt.
- **Retire:** Tested default sync, worktree and code branch removal, ticket branch and report preservation. Reviewed separate work-branch compare-and-delete and design retirement.
- **Sync-main:** Tested linked fast-forward, invalid links and local code conflicts. Reviewed separate work-tip fetch without copying records.
- **Other paths:** Inspected queue, hand-over and install routing to code, and records routing to tickets. These paths and linked restart were not separately exercised with linked fixtures.
