# Review: sk-xr6.34 (report read 2026-12-21, coordinator t5c8)

Status: sent back for a merge round before a full review. The branch (head 61d1244) conflicts with main db165e1 in `skills/dispatch/scripts/launch.py` in four places, so the diff a full review would judge is about to change.

## Spec
- Report read in full. It covers every ticket-start path the ticket names (`go`, `start`, `restart`, `resume`, design and after-pick starts, fix rounds, step-ups, fallback, `--self`) and states the one agreed exception (factory runner helpers).
- The report says "the installed Docket does not yet have `slot redeem`". That is no longer true: `docket slot --help` on 2026-12-21 lists `slot redeem` and `slot launch-failed`, and docket-p9m.19.2 is closed. The merge round asks the build to re-check its calls against the shipped contract.

## Standards
- Not judged yet. Main changed slot admission after this branch was cut (sk-xr6.44 claim on launch, sk-xr6.52 `prepare --from` and after-pick admission, sk-xr6.53 design fix rounds, the `<ticket id>-<slug>` name rule). The conflict is in exactly that code.

## Risk
- Not judged yet. This change is on every launch path for every coordinator; the full review after the merge will run the Risk axis.

## Next
- Merge round written: `/tmp/claude-1000/s/906883103310/scratchpad/round-34.md`, waiting for a `fix_round` slot. Full review on the round's report.
