# Review: sk-xr6.77 (base main 3c42015; coordinator t5c8, 2026-12-22)

Read: ticket, brief, report, the diff (go-state.py, test_go_state.py, test_harness_question.py), and the live run saved in evidence/go-state-live.json.

## Standards
No findings. `NATIVE_STOP` maps native status to the existing kinds; candidates come from loop records in the coordinator scope.

## Spec
No findings. A stopped live build outside `docket stalled` is raised once, with its terminal; a newer report, issue chats, scratch terminals and working builds are excluded; a failed Herdr read exits 1.

## Risk
**Important:** `stopped_outside_stalled` validates every `hc ls` row (89 live today across both machines) and fails closed on any unexpected status or duplicate. An unrelated terminal with a new status value would make go-state exit 1 for every coordinator. Validate only candidate terminals.

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/1/0. Verdict: fix round.

## Round 2 (head c1fde77, coordinator t5c8, 2026-12-22)

Only rows whose address is a recorded candidate terminal are checked for status, state and duplicates; malformed rows (non-string address or state) still fail closed. New test: an unrelated `waiting` row leaves the wake intact, the same status on the recorded terminal exits 1. 80 go-state tests and the harness test pass; seven gates pass at c1fde77. Findings: 0. Verdict: publish.
