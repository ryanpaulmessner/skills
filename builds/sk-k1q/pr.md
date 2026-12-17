## Summary

Second part of sk-k1q: the dispatch scripts now ask docket for the answers they used to re-derive. With the installed docket the Python rules are no longer what decides; against an older docket each script falls back to exactly what it did before.

```text
go-state.py        board, stale holds, finished epics, hidden marks, stopped and unreported builds
                     ← one read of `docket stalled --json`; output keys and exit codes unchanged
closeout.py retire "epic finished" notice ← the same finished-epics answer (was: direct children only)
loop_record.read   every reader of a build record ← `docket doc show loop <ticket> --json`
launch.py          is this design pick approved? ← `docket pull verify-design "<line>" --json`;
                     the refusal lists docket's gaps
closeout.py        which checkout a pull request belongs to ← `docket pull checkout <url> --json`;
                     where the owner's config is ← `docket guard paths --json`

old docket (the command answers "unknown command")  →  the previous Python rule, marked as legacy
any other failure, malformed or duplicate-key JSON  →  refuse; never a silent fallback
```

Not in this pull request: docket's pull request body check at the end of publish. That is pull request 111 (sk-kle).

## Evidence

- Each switch-over has a test with the new command present and one with it absent, failing first. The drifted cases from round 1 (closed dependency, open grandchild) now pass through docket's answer.
- In the main checkout, the old and new `go-state.py` printed identical JSON and exit code on the live board.
- A scratch repo with the real docket ran a parked build through another round to publish.
- Run over every real build record in this repo, docket's reader accepts 77 of 84. The seven it refuses are old records of closed tickets (missing `# Loop:` heading, a non-numeric `Fix rounds`, a missing Worktree); nothing reads them today.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → OK (rerun at publish) and 284 tests OK under Python 3.9 (build's run); `scripts/check.py` 0 errors; scripts still start under `python -I`.

**Not verified:** a real fix round and a real retire with docket's reader in the path; the next builds here will be the first.

## Merge Danger

**Door:** two-way

**Blast Radius:** dispatch

Docket's record reader is stricter than the old regex: a build record with a duplicated single-value line (for example a second `- Report:` appended by hand) is now refused with docket's message where it used to be read as "last one wins". If docket's board answer is wrong, the Stop hook and the coordinator are wrong with it; that is the point of having one definition.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
