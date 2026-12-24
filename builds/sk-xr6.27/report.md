# Build report: sk-xr6.27

## What changed

- `skills/dispatch/recovery.md` keeps the active brief and `loop.md` in `builds/<ticket>/`. Optional snapshots of stopped attempts go in `~/.local/state/dispatch/abandoned/<repo>/<ticket>/<attempt>/`, outside the checkout.
- `skills/dispatch/scripts/closeout.py` reports the rejected file and points to **Abandoned attempt records** when Docket rejects a copied build document’s layout. The existing design-pack hint remains.
- Chose an outside-checkout archive because snapshots are local recovery material, not current or numbered round records. `restart` already reuses the brief and appends to the active loop; `resume` reopens the recorded session and updates the loop. Neither creates an archive. No `launch.py` change or Docket layout change was needed.

## Evidence

- CLI RED: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_publish_refuses_abandoned_attempt_with_recovery_hint` reproduced `failed at documents x-1: builds/x-1/abandoned-2026-12-17/brief.md: not a document layout path`. The assertion failed because the recovery pointer was missing.
- CLI GREEN: both new tests and five neighboring publish checks passed (`Ran 7 tests ... OK`). With fake Docket and real Git, the restart test preserves both snapshots, publishes the current records to a local bare remote, and does not publish the archive. The refusal test verifies the file and recovery rule are named and the worktree stays clean.
- Recovery lookup: 5/5 fresh read-only Pi sessions gave the documented archive path and left the active brief and loop in `builds/<ticket>/`. Stopped sessions: `t3zj`, `t3zs`, `t3zt`, `t3zv`, `t3zw`. Gate terminals `t413` and `t43h` exited normally.

## Leftover scan

| Checkout | Finding |
| --- | --- |
| `~/dev/utils/docket/builds` | No abandoned-attempt folders or misplaced nested brief/loop copies found. The previously reported `docket-xg4.13/abandoned-2026-12-17/` is no longer present. Two nested files with `brief*.md` names (`docket-dnc.24/evidence/brief-triage.md`, `docket-lqi.7/evidence/brief-r1.md`) are under `evidence/`, which publish skips. |
| `~/dev/dotfiles/builds` | No matching leftovers. |
| `~/dev/form-engine/builds` | Path absent; scanned the actual checkout at `~/dev/music/form-engine/builds` and found no matching leftovers. |

Nothing moved or edited in the scanned repos.

## Review findings

- **Standards — Ready.** No Critical or Important findings. The change extends the existing error formatter without adding validation or lifecycle state. Tests use the established CLI fixture and standard-library Python.
- **Spec — Ready.** The documented placement and refusal both have CLI coverage. Docket’s layout, relaunch behavior, and sibling work remain outside the diff.
- **Risk — Ready.** The load-bearing fact is that publish still refuses Docket-rejected copied records before staging. The focused CLI tests exercised that rollback and confirmed unrelated document errors, the design-pack hint, and standard build records still behave as before. No persisted format changes; no live GitHub publish attempted.

## Commits and final gates

- `70094df31b25abc5ec3798f8a08d0efd645efe58` — ticket fix.
- `9db4ae81b5d34ac850b9747b9b58daa1ec1fe845` — separate cherry-pick of `81919a6` for the two known baseline tests; passing HEAD.

Recorded in `builds/sk-xr6.27/gates.json`, in this order, at the passing HEAD:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

```text
check_gate sk-xr6.27: ok
gates fix/sk-xr6.27-abandoned-records: ok
```

The gate process and all three receipt entries exited 0. `docket check` also returned valid (no errors; existing epic warning). No build work remains. The coordinator owns publication; no browser check applies.
