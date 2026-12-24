# sk-xr6.26 — Research send-back after cleanup

## Changed

- `launch.py prepare` and `go` log `review → prepare` when the previous resources are gone and the research ticket’s latest review was answered Send back. The log names that review question. The normal start still logs `prepare → build`, and the first build’s log and report remain intact.
- Chose `review → prepare` over `review → build`: fresh preparation creates a worktree but does not confirm a start. Reusing the label guard from the research Accept edge keeps the new edge off-graph for code tickets. Live fix rounds, slots, and docket were not changed.
- Updated the blueprint and runner tables, validator and stage reader, TLA model and mutants, and the Send back instructions in `skills/dispatch/closeout.md`.

## Evidence

- Red: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_closeout.FactoryStageTest.test_research_sent_back_after_retire_rebuilds_on_graph` failed on `('review', 'select', 'off-graph')`. The negative CLI test initially found `('review', 'prepare', 'allowed')` for a code ticket, and the validator initially accepted all three invalid label variants.
- Green: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest -k research test_closeout.FactoryStageTest` passed 5 tests. The worker-to-worker fixture ran `retire --review`, simulated the owner decision, and ran `go`; every step was allowed and the original report survived. The code-ticket edge stayed off-graph. `cd scripts && nice -n 19 python3 -m unittest test_check_factory` passed 41 tests.
- TLC checked 910 NoFaults states and 3,408 OneFault states with no rule breaks. Mutants caught deletion of the edge (`OnGraph`), deletion of the research label guard (`ResearchPrepareGuarded`), and omission of the prepare log step (`StartTracked`). `docket check` in the main checkout returned valid, with existing records warnings.

## Review findings

- **Standards — Ready.** The transition lives in the existing stage tables and uses the existing logging and validation paths. No open findings.
- **Spec — Ready.** Fixed the missing edge and, with coordinator approval, the reader and validator that initially recognized the research label only on Accept. The live code send-back route is unchanged. No open findings.
- **Risk — Ready.** The safety fact is that the replacement edge is not available to code tickets, while the research revision keeps earlier history and writes a new prepare entry. The positive and negative CLI tests prove this at level 4, and the guard mutant independently checks the graph. No live owner interaction was exercised; the CLI tests fake docket/Herdr and use real temporary Git worktrees. Research builds that never logged `review` were outside this ticket.

## Final gates

Commit and passing HEAD: `095db4a415cb10249c50a718218429a8a0016fe2` (base `9253a3e29fa6e1517d373de0fb3f004e0749d3e3`). The following ran in order through `closeout.py gate sk-xr6.26` from the main checkout, with one `--gate` per command:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Gate terminal `t6yv` exited 0: `check_gate sk-xr6.26: ok` and `gates fix/sk-xr6.26-research-sendback: ok`. `builds/sk-xr6.26/gates.json` pins the HEAD and records exit 0 for all seven commands. Focused mutant terminal `t6yj` also exited 0. Both terminals have finished; no interactive test sessions or previews were started.

## Remaining work

None in the brief. Publication and ticket close-out remain with the coordinator.
