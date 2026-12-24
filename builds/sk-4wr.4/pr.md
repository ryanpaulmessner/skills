## Summary

One command files an ask for the owner, and it files nothing when the ticket already has one. Chat and coordinator both use it, so the two roles cannot ask the same thing twice.

```text
ask.py question <ticket> …   |   ask.py step <ticket> 'Instruction' --then …
  take the lock (git common dir, dispatch-ask.lock; refuse after 2 seconds)
    read the ticket's open questions, open steps, pull hold and in-review pull request
    one exists  → print "reused <id>", file nothing
    none        → docket question new / docket step create → print "filed <id>"
  release the lock
```

- `closeout.py retire` no longer has its own copy of the check: it calls the same function, once as a preflight for every ticket and again under the lock at the moment it writes. A different ask appearing between the two stops the retire instead of adding a second one.
- The lock is held only for the reads and the one write. If the pull request read is unavailable the command refuses; it never files blind.
- A failed write is not retried: the next call's check finds the record if it was created.
- `tickets` skill: one changed line pointing both roles at the command.

## Evidence

- **Before:** two sessions each ran check-then-file on their own; a test with two processes in different worktrees filed two questions.
  **After:** the same test produces one `docket question new` and one `reused`. A held lock refuses after two seconds without writing. An open step or an in-review pull request blocks a new question; another ticket is not blocked.
- Real docket in a scratch repository with temporary home and config folders: `filed demo-q-4811279f8042a1bd` then `reused demo-q-4811279f8042a1bd`; the reverse order with a step gave `filed demo-s-…` then `reused demo-s-…`.
- Retire race: a question filed by another session between retire's two checks used to be followed by a second ask; retire now stops.
- `python3 scripts/check.py`: 68 skills, 0 errors.
- `python3 -m unittest discover -s skills/dispatch/scripts`: 322 tests pass, also under Python 3.9.

**Not verified:** the lock covers sessions that use this command. A raw `docket question new` still bypasses it, and a pull request being opened at the same moment is not yet reserved; that part belongs to sk-4wr.7.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

`closeout.py retire` with `--question` or `--step` now goes through the shared check. Its existing tests pass unchanged apart from the new race case.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
