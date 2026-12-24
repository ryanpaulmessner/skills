# sk-xr6.14 — Factory runner rows

## What changed

- `factory/factory.yaml` declares Decision 20’s 39 rows in order. `waiting` is the initial state; `done` and `abandoned` are end states. `asked` and `held` keep `return_to` data rather than owning a stage. Rows name guards and effects; they do not implement them.
- `scripts/check_factory.py` checks state ownership and edge coverage. The first row takes `start → select → prepare`; the owner’s revise row takes the explicit `design → design` edge. Internal moves and guarded recovery do not cover blueprint edges. Abandon uses the existing `x-house.abandon` route and cannot stand in for the normal close-out edge.
- `scripts/test_check_factory.py` exercises the CLI against the real factory and invalid fixtures. No existing blueprint fields, stages, edges, gates, workers, `x-house` settings, or dispatch scripts changed.

## Evidence

- RED: the focused unittest cases for an unowned state, duplicate ownership, a stage-owned interrupt, a row without an edge, and an edge without a row each initially got exit 0 instead of the required exit 1. The missing-`clear` test also got exit 0 before the guard check was added.
- GREEN: `python3 -m unittest scripts.test_check_factory` ran 29 tests, all passing. Fixtures also prove that an internal move cannot cover a self-edge and that abandon depends on `x-house.abandon` without covering the ordinary edge to `end`.
- `python3 scripts/check_factory.py`: `factory: 11 stages, 2 workers, 0 errors`. A comparison to Decision 20 matched all 39 origins, destinations, events and explicitly labelled sources in order. The standard YAML and house parsers agreed; removing only `x-runner` from the parsed result gave the exact base manifest.
- `docket check` in the main checkout returned `valid: true`, with no errors.

## Review

Reviewed `178f10dbea0a016088b58b4fd1da929d0f98ab14...HEAD`.

- **Standards — ready.** No findings. The machine stays declarative, the validator uses the existing parser and stdlib Python 3.9, and tests exercise the CLI. `git diff --check` passed.
- **Spec — ready.** No findings. Both observed and claimed cross-stage rows are checked. The only non-blueprint route is owner abandon; startup and design re-entry use existing edges. Decision 13’s approval-kind rule remains with sk-uht; it was not on the base at build start. Declined to judge guard/effect implementation and generated table parity: those belong to the runner work.
- **Risk — ready.** No open Critical or Important findings. Parser agreement and unchanged pre-existing data were checked by executing both parsers against the real manifest. The stage-log gate passed. Row 35 has no per-cause source labels in the spec; the table treats those synthesized faults as world observations so they can hold a build even when a claimed runner action may not run. The future runner must honor that convention, the dynamic recovery guard, and `return_to` semantics; no runtime runner behavior was verified here.

## Final gates

Commit and passing HEAD: `9d18c87db86a5773b4d9253c0533606b93955e5e`. Clean worktree.

Recorded in `builds/sk-xr6.14/gates.json` with `exit: 0` for each command, in order:

1. `python3 scripts/check.py`
2. `python3 -m unittest discover -s scripts`
3. `python3 .claude/skills/verify-factory-stage-log/check.py`

```text
check_gate sk-xr6.14: ok
gates feat/sk-xr6.14-runner-rows: ok
```

No remaining work in this slice. No browser check or preview applies. The gate terminal `t32g` exited successfully; no fresh agent sessions were started.
