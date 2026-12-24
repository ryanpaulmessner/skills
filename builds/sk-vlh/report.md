## Summary

- Publish: copy → `docket check --all` in the build tree → stage → commit. A refusal unstages only those paths, restores prior contents and removes new copies.
- Retire: validate before sync → file one ordered run sheet or reuse its exact match.
- Launch: `go --from` for new builds, `round --from` for fixes. Separate stages are for recovery.

## Evidence

- Before: the refusing hook left two added files and a modified report staged. Retry stopped at `dirty worktree`. After: the hook message appeared, `git status --short` matched the original, the old report and `.pi/session` survived, and retry succeeded after removing the hook. Real scratch docket also named `builds/x-1/report-r1.md` before staging.
- Before: retire rejected the new flags but synced and removed the tree for a 121-character instruction. After: invalid instructions and incomplete actions produced no calls. Two actions, machine, report and scoped notes reached one `docket step create` in order.
- Lookup: 5/5 fresh sessions chose `go x-1 … --from fills.md`. Four used a base-branch placeholder, so I clarified the feature branch inline after the single lookup round. Final length 7,130 bytes, down from 7,223. Stopped scratch terminals: t29w, t29x, t29y, t29z, t2b0.
- `python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 383 passed in 171.936s. `docket check`: valid, 28 legacy skipped. `git diff --check`: clean.
- No owner trial: internal dispatch changes tested in scratch checkouts, without a live PR or real owner step.

## Merge Danger

**Door:** two-way

**Blast Radius:** dispatch

`check --all` covers the whole build tree, so an unrelated invalid document can also stop publication. Fix the reported path and retry.

## Review notes

Reviewed 844b874…dcf2b1a (4906899, fe09996, dcf2b1a).

- Standards: CLI regression tests use the existing scratch harness. No new dependencies or changes to the close-out plan. No open findings.
- Spec: all three chores covered. Corrected branch ambiguity after lookup; that clarification was not retested with fresh sessions.
- Risk: rollback is scoped to literal copied paths under the existing single-writer rule. Checked docket's step details JSON in a scratch repo and tested that a different machine prevents reuse. Legacy steps without details still match simple requests. No live publication or concurrent writer tested.
- Ready. Only untracked worktree path is the pre-existing `.pi/jev-lens.log`.
