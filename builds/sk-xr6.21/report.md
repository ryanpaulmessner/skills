# sk-xr6.21 — Research retirement after Accept

## What changed

- `closeout.py retire <id> --review` leaves the stage log alone while the review is open. After verifying Docket's latest review is Accept and the research ticket is closed, it logs `review → close-out → end`, whether or not cleanup already ran. Repeating retirement does not append a second `end`.
- `factory/factory.yaml` declares the research-only edge. `check_factory.py` rejects a missing or malformed edge condition, and `loop_record.py` marks the same move off-graph for a code ticket. The code-build procedures and Docket review did not change.
- The model checks the accepted research route, including one failed stage-log write. The dispatch instructions tell the coordinator to run retirement on the Accept notice even if cleanup already ran.

## Evidence

- CLI tests used fake Docket and real Git. Before the fixes, retirement after Accept refused the answered review, retirement after earlier cleanup looked for a nonexistent PR, the code edge logged `allowed`, and malformed conditions lacked the expected checker rejection. All now pass. Tests also cover open-review cleanup, repeated retirement, and rejection of an old Accept after a later Send back.
- TLC found no violations in 650 no-fault and 2,863 one-fault states. All 16 mutants were caught, including a missing research edge, a missing Accept row, and an Accept row that skips `close-out`.
- `docket check` in the ticket checkout reported `valid: true`, no errors, and an unrelated epic warning for `sk-i4k`.

## Review notes

- **Standards — Ready.** The move lives in the existing transition table, the checker validates its declaration, and the model generates edges from the runtime classifier. No Critical or Important findings remain.
- **Spec — Ready.** Both accepted retirement orders end on the graph. Open-review cleanup leaves `review` intact; code tickets cannot use the new edge. No preview or browser check applies.
- **Risk — Ready.** The load-bearing fact is that only a closed research ticket with a current Accept can take the retirement route (proof level 4: the real CLI ran against fake Docket and real Git). The CLI also proves that a repeated Accept retirement preserves the log byte for byte. The model covers recovery from one failed write, not concurrent coordinator procedures. No live owner action was taken.

## Remaining work

None for this ticket. Follow-up to file separately: a Send back after early resource cleanup can require a fresh build while its old log is still at `review`. That prepare route is pre-existing and outside this change and model.

## Commits and final gates

- Dependency merge (sk-1fi): `8e5f86d578bc98e32d5a9e265b36b0b560976ace`.
- Research edge: `b6b61c699f908b83bd684e13d99cba0372acaba5`.
- Baseline test fix (cherry-pick of `81919a6`) and passing HEAD: `b9dff3aace0d7f6b56ca5259d398a0da639257c5`.

`closeout.py gate` ran from the ticket checkout. `builds/sk-xr6.21/gates.json` records exit 0 for each command at that HEAD, in this order:

```sh
python3 scripts/check.py
python3 -m unittest discover -s scripts
python3 .claude/skills/verify-factory-stage-log/check.py
nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
```

Final output: `check_gate sk-xr6.21: ok` and `gates feat/sk-xr6.21-research-edge: ok`. The worktree is clean. Command terminals `t3vv` and `t3vy` have exited; no interactive test agents were started.
