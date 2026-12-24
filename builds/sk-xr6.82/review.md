# Review: sk-xr6.82 (head d5b7baa, base 2773f51; coordinator t5c8, 2026-12-22)

Read: ticket, brief, the agreed docket handshake, report, the diff (closeout.py, test_closeout.py, closeout.md).

## Standards
No findings. Admission is a transition table with a separate reader; flags shared by gate and publish.

## Spec
No findings. Queued time no longer spends the execution timeout; admission has its own limit and message; unwrapped gates keep the launch-time timeout; progress is shown live; cancellation while queued covered.

## Risk
**Important:** the `_supervise_gate` argv gained the admission fd before the lock fds. A publish that loaded the old closeout.py before a `sync-main` starts the new supervisor with the old argv; the first publish lock is taken as the admission fd, gets no supervisor pid (gate_stalled evidence) and is handed to the gate. Keep the old entry and add a new one.

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/1/0. Verdict: fix round.

## Round 2 (head c2aa222, coordinator t5c8, 2026-12-22)

`_supervise_gate parent command lock…` is unchanged; `run_gate` uses the new `_supervise_gate_admission parent command admission_fd lock…`. A test with the exact legacy argv went red at d5b7baa (empty lock marker) and passes: the lock holds the supervisor pid, no admission variable reaches the gate, exit 0. 58 focused gate tests and the seven gates pass at c2aa222. Findings: 0. Verdict: publish.
