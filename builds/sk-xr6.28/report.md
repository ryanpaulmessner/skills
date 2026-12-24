# sk-xr6.28 build report

## What changed

- `factory/workers/builder/worker.md:42` now tells builders to start `closeout.py gate` once in a dedicated `hc run --bg` terminal and wait on that same terminal until it exits. It forbids running the gate itself in a timed tool call.
- The rule is under Build loop, away from the sk-xr6.25 hunk. `skills/dispatch/launch.md` and its `brief-template.md` name the gate command without requiring foreground execution, so neither needed edits. The gate commands and `closeout.py` were not changed.
- Commits: `ac76b97` (worker rule), `5144d3d` (separate cherry-pick of main test fix `81919a6` from sk-xr6.24, as required by the brief).

## Evidence

The same [15-minute brief](evidence/drill-brief.md) and neutral prompt went to three fresh read-only Sol sessions per round. [Before](evidence/drill-before.md): 1/3 planned a separate terminal; the other two explicitly planned foreground tool calls with longer timeouts. The one baseline session that chose a separate terminal independently read the actual ticket, so that choice was not blind. [After](evidence/drill-after.md): 3/3 planned a separate terminal, waited on the returned address, and would not relaunch on timeout. The drills checked plans, not execution.

Drill terminals stopped: `t43m`, `t43n`, `t43p`, `t43q`, `t43r`, `t43s`. Final gate terminal `t43t` exited on its own. None were removed.

## Review findings

- **Standards — Ready.** No findings. The new behavior is one rule in the builder prompt, without duplicating the brief’s command list. The prerequisite diff is confined to two existing test fixtures.
- **Spec — Ready.** No findings. The rule requires one detached launch and waits on that terminal; the template is compatible, the two commands are unchanged, and the post-edit drill reached 3/3. No visual changes or browser checks.
- **Risk — Ready.** No findings. The safety fact is that the tool waits on the gate but does not own its process. A deliberate 5-second Bash-tool timeout on `hc wait t43t --timeout 180` ended that tool call. `hc get t43t` still showed the same live wrapper PID, `3408546`. A later `hc wait t43t` returned exit 0 and the wrapper wrote the receipt, without a second launch. This verifies the timeout behavior on the actual gate run; it is not a guarantee against the gate’s own timeout or host failures. No persistence, wire format, or API changes.

## Final gate

Ran the brief’s wrapper from the main checkout in terminal `t43t`:

```sh
hc run --bg --json --name xr628-final-gates --label ticket=sk-xr6.28 --label scratch=1 --cwd ~/dev/utils/skills python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.28 --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts'
```

Gate commands in order, both with exit 0 in [gates.json](gates.json):

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`

Passing HEAD: `5144d3d78f753bb050eebbff6d044b6b5ff37277`. The worktree is clean. The wrapper does not print successful suite stdout; its final output was:

```text
check_gate sk-xr6.28: ok
gates fix/sk-xr6.28-gate-terminal: ok
```

`docket check` in the main checkout returned `valid: true` with no errors and one unrelated warning about epic `sk-i4k`. No remaining build work. Publication and terminal removal are with the coordinator.
