---
id: sk-xr6.72
title: "Gate supervisor leaves adopted children as zombies while the gate runs"
type: bug
status: closed
priority: 0
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-22
close_reason: "Merged in PR 329: gate supervisor reaps adopted children and kills detached ones"
stage: "end"
---

## For you

Gates stop leaving thousands of dead processes behind while they run, so several publishes gating at once no longer crowd the machine's process table.

**What happened**

2026-12-21 ~20:30, five gates running at once (four republishes and one publish): `ps` showed 14,038 `git <defunct>` processes. Each `closeout.py _supervise_gate` process was the parent of 2,500 to 2,850 of them (pids 919003, 1001915, 1063451, 1115309, 1520700). Load average was about 44. In the same window a build's `mise` failed to spawn a thread (OS error 11) and the shell guard's `shfmt` died with SIGABRT. Whether the zombies caused those failures is not established; the user's process count was 14,488 against a limit of 246,572.

**Why it happens**

Since sk-xr6.40 (PR 301) the supervisor sets `PR_SET_CHILD_SUBREAPER`, so every orphaned descendant of the gate (the test suites start many short-lived `git` processes) is re-parented to it. `gate_running()` only reaps with `os.waitpid(-gate.pid, os.WNOHANG)` after the gate's own process has exited, and only that process group. While the gate runs, adopted orphans are never reaped, so they stay as zombies until the supervisor exits.

**Wanted**

- The supervisor reaps adopted children continuously while the gate runs (for example `os.waitpid(-1, os.WNOHANG)` in its poll loop, or a SIGCHLD handler), without reaping the gate process itself before `Popen` reads its exit status.
- Cancellation, the grace period and group kill (sk-xr6.40's tests) are unchanged.

## How to check

- A test gate that starts and orphans a few hundred short-lived children while it keeps running: during the run, the supervisor holds no more than a handful of zombie children; afterwards none.
- `test_gate_timeout_kills_process_group`, `test_gate_timeout_sigkills_stubborn_group` and the other gate-supervisor tests pass unchanged, on both Pythons.

## Visual change

No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: docket coordinator t5cg confirmed the cgroup pids limit was hit (pids.events max): docket gates failed with EAGAIN on thread and process creation (docket-nwi.35, docket-1ph.13). Mitigation: stopped four of the five skills publish gates; zombies 14,294 -> 3,759. Docket's own gate supervisors (cargo gates) held 0 zombies at the same time, so the orphans come from the skills dispatch test suite's git children; the supervisor never reaping them is what lets them pile up.
- 2026-12-21 user: 2026-12-21 coordinator t5c8: second symptom. sk-xr6.23's gate timed out at 1800s with four git-receive-pack children (test fixtures pushing to temp origin.git repos) stuck in futex_wait for ~28 min, holding the runner's stderr pipe. On timeout the supervisor's group kill missed them: the unittest module ran in its own session (PGID 3318222), so they survived and were re-parented to systemd --user. Coordinator killed them (PIDs 3603914, 3612178, 3616895, 3617093). The fix should also kill and reap every adopted descendant on timeout or cancel, not only the gate's process group.
