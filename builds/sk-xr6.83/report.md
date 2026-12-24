# sk-xr6.83 — Single-test preflight for fix rounds

## Changed

`skills/dispatch/closeout.md:5` tells the coordinator to put the failing test and the repo’s single-test command in `## This round`, using the failing gate log. The build runs it first in its worktree, fixes and reruns it until it passes, then runs the full recorded gate. The item includes Cargo integration/unit and Python unittest examples. `launch.md` already carries `## This round` into the fix-round brief, so it did not change.

Commit and passing HEAD: `b7d204c5f366d8f039c58debf103799bc94cb34c`. Worktree clean.

## Evidence

- Read the committed paragraph against the ticket and the fix-round instructions in `launch.md`. The existing brief slot carries both the command and run order, and a passing preflight does not replace the full gate.
- Checked the Cargo example against the recorded red/green probe in docket-nwi.51’s report. Verified the Python form locally: `python3 -m unittest test_try_it_brief.TryItBriefTest.test_builder_receives_preview_and_walkthrough_handoff_slots` from `skills/dispatch/scripts` ran exactly one test and passed.
- `docket check` in the main checkout reported `valid: true`, zero errors, and warnings on other tickets.

## Review notes

- **Standards:** Ready; no findings. The three added sentences stay in the existing branch, with no duplicate rule in `launch.md`.
- **Spec:** Ready; no findings. The diff against `b3abcea2e551ca3495e7aa9ae1171699e0a481aa` changes only the checks-failed item. It covers test selection, the brief slot, preflight ordering and both examples.
- **Risk:** Not applicable; no executable code, persistence, public API, shared config or concurrency change.
- **Not verified:** No live sent-back PR or fresh agent trial. The brief asks for a documentation check and does not explicitly require fresh test sessions; none were started.
- **Remaining:** No build work. Publication belongs to the coordinator.

## Final gate

`hc run --bg` terminal `t72y` ran the following from the main checkout, with the gate wrapper niced. It exited 0. `builds/sk-xr6.83/gates.json` records both commands in order, exit 0 for each, at the passing HEAD above.

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.83 --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts'
```

```text
check_gate sk-xr6.83: ok
gates docs/sk-xr6.83-fix-preflight: ok
```
