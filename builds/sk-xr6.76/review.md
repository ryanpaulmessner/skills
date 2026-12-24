# Review: sk-xr6.76 (head 21afc33, base main 4ab2ad2; coordinator t5c8, 2026-12-22)

Read: ticket, brief, report, `git diff 4ab2ad2 21afc33` (instruct.py, test_instruct.py).

## Standards
No findings. The replay is a row in `OUTCOME_TABLE` run through `step`.

## Spec
**Important:** the replay releases only when `item.kind == 'resume'`, which requires the note text to be exactly `resume <ticket>`. Real resumes from docket chat are prose (all six on 2026-12-22, listed by go-state as kind `ordinary`), and the first completion releases for any non-stop `done`. So the crash this ticket fixes would still strand those. Fix: apply the replay to any non-stop `done`, guarded by `release_resumed`, with a prose-note test.

## Risk
The tightened `release_resumed` (stop unbound at this completion, none binding now) is covered by the replacement-hold and newer-stop tests.

Findings: Standards 0/0/0, Spec 0/1/0, Risk 0/0/0. Verdict: fix round.

## Round 2 (head a301324, coordinator t5c8, 2026-12-22)

The replay now applies to any non-stop `done` (`not item.address`), the same instructions the first completion releases for; `release_resumed` still decides. New CLI test with a prose resume note (as docket chat writes them) went red on 21afc33 and passes. The ordinary no-op test now completes its instruction before the stop so it still exercises "no eligible hold". 16 instruct tests and the seven gates pass at a301324. Findings: 0. Verdict: publish.
