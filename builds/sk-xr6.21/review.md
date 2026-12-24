# Review: sk-xr6.21 (head 13ef9a6, merged main 39de35c; coordinator t5c8, 2026-12-22)

Read: the ticket, brief and brief-r2, report and report-r2, and `git diff 39de35c 13ef9a6` outside `builds/` and `tickets/` (14 files: factory.yaml, check_factory.py and its test, loop_record.py, launch.py `FACTORY_STEPS`, closeout.py retire `--review`, closeout.md, the stage-log model, tables and mutants). Gate receipt: seven commands, exit 0 at 13ef9a6 (terminal t6fs).

## Standards
No Critical or Important findings.
- Minor: the label `wayfinder:research` is spelled in `closeout.py` `research_reviews` as well as `check_factory.RESEARCH_LABEL`; `loop_record` already imports the constant.
- Minor: the ticket-label condition is recognised for the one `review → close-out` edge only (`RESEARCH_CLOSE_OUT_EDGE`). A second `x-house.ticketLabel` edge added later would be treated as unconditional by `loop_record.classify` rather than refused. Fine for one owner-approved edge; generalise when a second appears.

## Spec
No findings.
- Edge `review → close-out` in `factory.yaml`, conditioned on `x-house.ticketLabel: wayfinder:research`; `check_factory` refuses it without that exact condition (tested).
- `loop_record.classify` logs the edge off-graph for a ticket without the label; docket is read for labels only when that edge is taken.
- `retire --review` after a verified Accept (latest review answered `accept`, no open review, ticket closed) logs `review → close-out → end`, also when an earlier `--review` already removed the build; a repeat writes nothing new. An older Accept cannot finish a later open review.
- `closeout.md` Research results and step 8 match the behaviour. Main's `--review`, after-pick round, pull pin and abandon paths are kept; `--spec-epic` (PR 323) and the publish review guard (PR 320) are correctly not taken.

## Risk
- `record_stage` now calls `docket show` inside the loop lock, only for the research edge. A docket failure there fails that stage write, and the script prints the retry command as for other stage-log failures.
- PRs 320 and 323 touch `check_retire` and `remove_branch` near this change; expect a small merge when whichever lands second publishes.

Declined to judge: none.

Findings: Standards 0/0/2, Spec 0/0/0, Risk 0/0/0. Verdict: publish.
