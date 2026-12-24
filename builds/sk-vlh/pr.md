## Summary

Publish now checks the copied paths before staging, not the entire repository’s document layout. A failed check or commit still rolls back only publish’s copies. Retire accepts ordered run sheets and validates them before sync. The launch reference leads with `go` and `round --from`.

## Evidence

- Before: a tracked `NOTES.md` alone stopped scratch publish at documents. After: publish succeeded and preserved the file. With a bad copied record too, only `builds/x-1/report-r1.md: not a document layout path; docket doc path report x-1 --next` appeared. Git status stayed clean. Malformed check output warned and allowed commit. The refusing-hook retry test also passed.
- Real scratch docket returned exit 2, `valid: false`, and `errors` entries with `file`, `reason`, `command`. In this worktree `docket check --all --json` returned four errors: `.agents/skills/beads/SKILL.md`, `THIRD_PARTY_NOTICES.md`, `docs/briefs/sk-devserve-mac.md`, `docs/sessions/sk-devserve-mac.md`. None matches `tickets/sk-vlh.md` or any path under `builds/sk-vlh/`. Zero would block this publish.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 385 passed in 174.888s, including ordered actions and rejection before sync. Main checkout `docket check`: valid, 28 legacy skipped. `git diff --check`: clean.
- Prior lookup: 5/5 chose `go x-1 … --from fills.md`. Four used a base-branch placeholder; the feature-branch clarification was not retested. No new sessions this round.
- No owner trial: internal workflow exercised in scratch checkouts without publishing a real PR.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

If docket cannot run or returns an unexpected report, publish prints one warning and leaves validation to the commit hook. That hook can still refuse the commit.

Every coordinator publishes and retires through these scripts.

**Not verified:** a real publish with a refused commit, and a real retire filing a run sheet; the first of each is the next time one is needed. Round 1 of this change ran docket's full check on the whole tree, which fails in this repository on four old files and would have refused every publish; review caught it before publication and round 2 limits the check to the copied files.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
