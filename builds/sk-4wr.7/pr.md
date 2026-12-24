## Summary

Close-out checks now leave records bound to the exact commits they ran on, and the merge check reads those records instead of trusting what a coordinator remembers.

```text
closeout.py publish <ticket> --gate …     gates pass on the combined tip
  → builds/<ticket>/gates.json: base commit, tip, each command, exit, time

closeout.py approved <ticket>             before printing the pinned merge command
  pull request open, into the right base, from the right branch
  gate record names this head and the current base
  GitHub checks all passing
  your Approve in docket is for this head
  → gh pr merge <n> --merge --repo <owner/name> --match-head-commit <sha>     (printed, never run)

closeout.py regate <ticket> [--gate …]    the base moved, or the pull request predates gate records
  temporary detached worktree: merge the current base into the unchanged head
  run the recorded gates there (or the --gate list)
  → gates.json rewritten with the new base and the trial merge's tree; head untouched

closeout.py install <ticket>              after the merge
  no tracked .agents/closeout.toml → "nothing to install"
  else run its install command once → builds/<ticket>/install.json: target, commit, exit
```

- **A moved base does not cost you another Approve.** When another pull request merges first, `approved` refuses and names `regate`; that re-proves the merge result without changing the head you approved. Only a changed head needs publish and a fresh Approve.
- **Pull requests opened before this change** have no gate record. `regate <ticket> --gate '<command>' …` creates one for them.
- A failed gate removes any earlier green record and keeps its log (as in sk-cj7). A conflict in the trial merge says to publish again.
- Install never merges and never retries. A failure leaves the ticket open with the full output; a crash leaves the record with no exit code, which reads as "uncertain, inspect first".
- This repo declares no install command.

## Evidence

- **Before:** `approved` checked your Approve against the listed head only; whether gates had run on that head and base lived in the coordinator's memory of the session.
  **After**, in scratch repositories with a fake forge:
  - publish writes the record; a second publish replaces it with the new tip
  - base moved, head unchanged: `approved` refuses naming `regate`; after `regate` it prints the pinned command for the same head, and the remote branch and local worktree list are unchanged
  - head moved: still requires publish, even with replacement gates supplied
  - conflicting base, failing gate, and a failing checkout hook each leave no extra worktree behind
  - install: no declaration exits 0; a passing command records commit and exit 0; a failing command runs once, keeps both output streams, leaves the ticket in progress and never calls the merge command; it refuses before the merge
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 324 tests pass, also under Python 3.9.

**Not verified:** live GitHub, a real merge and a real install. The first pull request merged after this one is the live check of `approved`; open pull requests at that moment need one `regate` each.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

Every repo that merges through `closeout.py approved` is affected the moment this lands: a build pull request without a gate record is refused until `regate` is run for it. Records pull requests (`approved --pull`) need no gate record but now also require passing GitHub checks. The docket coordinator has been told.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
