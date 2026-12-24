## Summary

```text
build: gate → gates.json (full HEAD + ordered commands)
publish: matching pass → clean base merge → documents commit → published tip
         missing or mismatched pass → run the full list before push
approved: same head + passing receipt + live checks and approval → pinned merge command
```

A base move alone no longer costs a gate run. A conflict resolution, failed check or failed merge needs fresh checks.

## Evidence

- **Before:** the CLI rejected `gate`; `approved` refused a passing head after main advanced. **After:** a counting gate ran once across two build invocations, a clean base merge, a documents commit and a second publish. Approval after a base move emitted the pinned merge command without running checks again.
- A changed head, reordered commands, unexpected code in the documents commit and a resolved conflict all caused fresh runs. A failed gate left no pass. A rejected documents commit followed by retry went from two runs to one.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 470 tests in 299.930s, OK.
- No Try it: internal dispatch workflow only. Tests used scratch Git repositories and simulated forge responses; no live PR or merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** Dispatch

A clean base merge is not a new integration test. The receipt preserves the original tested SHA alongside the current tip. A failed external `gh pr merge` requires an explicit `regate`; closeout does not observe that command's exit.

## Review notes

- **Standards:** Ready. `gate` uses the existing closeout plan, worktree checks, ticket locks, failure logs and atomic receipt writer. No open findings.
- **Spec:** Ready. The brief now records the builder's exact ordered gates, including Python 3.9 only when listed. Coordinator review no longer reruns them. `publish` compares the full starting SHA and entire command list and carries a matching pass through its own clean base merge and documents-only commit. `approved` and `hand-over` no longer demand `regate` for base drift. Explicit `regate` still tests a detached trial merge after an external merge failure or missing receipt. A failed merge invalidates the pass; resolve and republish. `queue --gate` remains an explicit combined-branch check, not a per-head publish rerun. Owner approval and merge guard unchanged.
- **Risk:** Important retry issue fixed in a878e3e: a failed documents commit lost the clean merge pass. CLI regression reproduced two calls, now one. Test hooks also proved unrelated code in the documents commit forces a fresh check. No open Critical/Important findings. No live external merge attempted. This brief ran the two prescribed gates directly, not a new receipt in the real checkout. Python 3.9 excluded by this brief.
- Five of five read-only lookup sessions found the command, reuse key and retry rules. Stopped t2hq, t2hr, t2hs, t2ht, t2hv with `hc kill`; removal left to coordinator.
- Compared 6ec822770a7188b6fbe7090d2bfd5e1f25ed2fcd...a878e3e7217b906688803c230c881e8314e06b1e; commits 1c1a87d and a878e3e. `git diff --check` clean. Main checkout `docket check` valid, unrelated warnings sk-rsv and sk-rwl. No ticket edits, push or PR. Coordinator owns publication.
