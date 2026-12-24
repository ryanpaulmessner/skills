# Review: sk-xr6.72 (head 30dc495, base main 93499b8; coordinator t5c8, 2026-12-22)

Read: the ticket and both notes, the brief, the report, and `git diff 93499b8 30dc495` (`closeout.py` gate supervisor, `test_closeout.py`). Gate receipt: seven commands, exit 0 at 30dc495 (terminal t6fy).

## Standards
No findings. The new behaviour hangs off `GATE_TRANSITIONS` (`cancelled exit` → `done` with a `sweep` effect) and the executor applies it, per the house state-machine rule. The diff is confined to the supervisor functions.

## Spec
No findings.
- Continuous reaping: `reap_gate_children` runs `waitpid(-1, WNOHANG)` on every Linux poll. When it collects the gate itself it stores the exit code on `gate.returncode`, so `Popen` does not wait again and the supervisor's exit code stays the gate's (tested: 37).
- Red first: 250 of 250 adopted zombies while the gate ran; after the fix 0 of 250, none left after exit.
- Timeout and cancel: `kill` and the new `sweep` SIGKILL every direct child listed in `/proc/self/task/<pid>/children` and repeat until `waitpid` reports none, so descendants in their own session (the git-receive-pack case) are killed and reaped. Tested with a detached child and grandchild, for a gate that handles TERM (23) and one that needs SIGKILL (137).
- Existing group-kill, grace, forwarding, parent-death and lock tests pass unchanged. Non-Linux keeps the old poll.

## Risk
- Minor: `kill_gate_children` loops until no child remains. A descendant stuck in uninterruptible sleep would keep the supervisor (and so `run_gate`'s second `communicate()`) waiting, where before the supervisor exited and left it orphaned. That trade is the one the ticket asked for; noted, not a finding to fix.
- A gate that exits normally while a detached descendant still runs is not swept (only cancel and timeout are, per the ticket). The descendant is reaped by the supervisor while it lives and orphaned to init after.

Declined to judge: macOS runtime behaviour (inspection only, as the report says).

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/0/1. Verdict: publish.

## Round 2 (head f6d2725, coordinator t5c8, 2026-12-22)

The publish gate on Python 3.9 failed in the new zombie test: `/proc/<pid>/stat` raised `ProcessLookupError` when the supervisor reaped the child mid-read. Round 2 catches `ProcessLookupError` beside `FileNotFoundError` at both `/proc` read sites in the two new tests; `closeout.py` is unchanged. The race reproduced on attempt 13 before the fix; 20 runs passed on each Python after it. Findings: 0. Verdict: publish.
