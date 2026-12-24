# sk-e21 — round 2

Merged main `8945fac` into `feat/sk-e21-scoped-coordinators` at `50872de52b65c2e55ddd70718037d908ebca5830` (first parent `d014684`). Resolved `launch.py` and `test_launch.py`. Restart retains the scope check and labels, checks the selected provider, launches with the selected model, and appends the restart history. The registration lock covers the previous-terminal check through the terminal write, not confirmation.

## Evidence

`test_restart_scoped_build` caught an unlocked `hc ls --all` before the fix. Now it verifies the lock, scoped stalled read, `ticket=demo-1`, `scope=demo-a`, `second/model` and the recorded restart terminal. All 10 focused restart/scope tests passed.

- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 424 tests in 316.428s — OK.
- No unmerged entries or conflict markers. `git diff --check` clean against both the original base and main. Main checkout `docket check` valid; unrelated warning `sk-dt7: claimed, nothing running`.

## Review notes

- Standards: existing lifecycle and restart records preserved. No open findings.
- Spec: both launch behaviours covered by one CLI regression test. No open findings.
- Risk: fixed the unlocked restart lookup; the fake probes lock contention from subprocesses. No live scoped coordinator or real restart attempted. No new scratch terminals. Round 1 probe, Orient and hook handoff remain unchanged.

No remaining build work. Publication stays with the coordinator.
