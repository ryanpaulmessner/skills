## Summary

The stage-log model check now describes the dispatch code as it is on main. Its sync commit was `b583e31`, older than several merged dispatch changes, so its green result described old code. The owner ran `/maintain-formal-verification-skill` on 2026-12-21; this PR commits that model update unchanged (five files under `.claude/skills/verify-factory-stage-log/`) and merges it with the abandon action PR 293 added.

| Model change | Because the code changed |
| --- | --- |
| Restart no longer requires an untouched branch | `e98c6af` restarts a build that has commits |
| A start can fail to confirm after a design round, not only after a fresh prepare | `start` never reads the logged stage |
| Design-round and unchanged retire guards rewritten | `76abc05` lets a build retire without having launched |
| Review start refuses a stage with no row | `review_start` raises instead of logging |
| Approved by pull URL logs for a build's branch | `e2f24aa` |

No rule was weakened and no bound reduced. The sync commit is now `07ac1ce`.

Once the model matched the code it found two real bugs, both replayed on the real scripts. They are listed in `known-findings.txt` so the check exits 0 for unrelated work, and ticketed:

- **sk-xr6.56:** a startup fallback after a design round logs no stage, so the log stays at design through publish, Approve, merge and retire.
- **sk-xr6.57:** retiring a design round whose startup never confirmed, then preparing again, logs an off-graph `prepare -> select`.

## Evidence

Nothing to try by hand: a model and its checks. No dispatch code changes.

- **Before** (main at the old sync commit): `python3 .claude/skills/verify-factory-stage-log/check.py` explored 616 and 2,698 states with no rule breaks, on a model that did not allow a restart with commits.

  **After** (this head, merged with main `294f39e`): 917 and 3,346 states; 20 rule-break lines, all `KNOWN` (the two bugs above), none `NEW` or `GONE`; exit 0.

- `python3 .claude/skills/verify-factory-stage-log/mutants.py`: 16 of 16 caught.
- The committed patch is byte-identical to the owner's saved update (`cmp` exit 0).

Not verified: no mutant shows that putting the old no-commits Restart guard back would be caught (sk-xr6.60). While sk-xr6.56 is open, another break that leaves an after-pick build at design would read as known.

## Merge Danger

**Door:** two-way

**Blast Radius:** local

Only the repo's own model check and its skill text change.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
