## Summary

This adds a project-local verify skill, `verify-merge-approval`. It runs the real `closeout.py approved` and the real merge guard (dotfiles `merge-approval.py`) against a fake GitHub, docket and `gates.json`. Between any two reads, the fake world may change: a push, an Approve, checks flipping, a regate, a close or reopen, or a retarget. Every order of those changes is tried.

| Rule | Promise |
| --- | --- |
| ApprovedMerge | A `gh pr merge` that the guard lets through lands only on a commit the owner approved, whatever head the agent pins. |
| VerifiedPin | `approved` prints a merge command only for a commit that was approved, was the open PR's head into the base, had passing checks and, with a ticket, a passing `gates.json`. |
| ExactRecord | Both guards take only the exact `docket pull show` record: version 1, this URL, this head, approved by the owner. |
| ExactGates | `approved <ticket>` takes `gates.json` only with its tip at the head and every gate exiting 0. |
| ChecksPass | `approved` takes a check list only when no check failed or is unfinished. |

```text
.claude/skills/verify-merge-approval/
├── SKILL.md     # when to run it, the rules, the bounds, sync commits for skills, dotfiles and docket
├── world.py     # the fake GitHub, docket and gates.json, and the changes between reads
├── check.py     # runs every order of changes up to the bound
└── mutants.py   # removes one condition at a time; each must be caught
```

This is your sk-xr6.11 session's work (owner step sk-s-3625a2615f463c31), the Approve-on-head check that sk-xr6.6 left out.

Tickets: sk-xr6.11

## Try it

From the repo root:

```bash
python3 .claude/skills/verify-merge-approval/check.py
```

It should end with `check: no rule breaks (up to 2 world changes per run)` after about 12 seconds.

## Evidence

- `check.py` on this branch: `no rule breaks (up to 2 world changes per run)`. Your session also passed it at 3 changes.
- `mutants.py`: all 19 removed conditions across `closeout.py` and the hook are caught. For example, `caught ChecksPass: closeout.py: passing takes any commit status`.
- Your session also made a plausible refactor in a scratch copy: comparing docket's head with the listed head instead of the `gh pr view` head. The check reported it with a trace.

Not covered, listed in SKILL.md: `queue` and hand-over, finding `gh pr merge` in a command line, docket itself (a copy pinned at docket 8b9a5d5c), checks that turn red after the read, and repos with no CI.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

It adds a tool only. `closeout.py` and the hook are unchanged.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
