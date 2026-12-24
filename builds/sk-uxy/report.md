# sk-uxy build report

Commit: `54119ef12db273ef7bd1d452e26ba99306bc01ac` on `fix/sk-uxy-model-try-it`. Clean worktree.

## Changed

The stage-log model can now stop at `try-it` before publish. It checks `review → try-it`, `try-it → build` on send-back, and `try-it → publish` with either publish procedure. Review findings at other stages still go to `correct`. The expected destination of `round` comes from the model's actual build position, not from the row being checked. Both TLC configs check `TryItTracked`.

The diff stays in `.claude/skills/verify-factory-stage-log/`. No new production rule breaks appeared, so `known-findings.txt` is unchanged.

## Evidence

Commands for both runs: `nice -n 19 python3 .claude/skills/verify-factory-stage-log/check.py` and `nice -n 19 python3 -u .claude/skills/verify-factory-stage-log/mutants.py`.

Before the model change, with only the new mutant added (`check.py` exit 0; `mutants.py` exit 1):

```text
NoFaults: 282 distinct states, 0 states break a rule
OneFault: 1402 distinct states, 0 states break a rule
check: no rule breaks
caught  NoFaults OnGraph: factory.yaml loses the edge merge-approval -> review
        NoFaults | OnGraph | build is fixing | logs merge-approval -> review
caught  NoFaults StartTracked: FACTORY_STEPS loses ('launch', 'prepare')
        NoFaults | StartTracked | build is building | log says prepare
caught  NoFaults FixRoundTracked: FACTORY_STEPS loses ('round', 'build')
        NoFaults | FixRoundTracked | build is fixing | log says build
MISSED  NoFaults StartTracked: FACTORY_STEPS loses ('round', 'try-it')
caught  NoFaults PublishTracked: FACTORY_STEPS loses ('publish', 'build')
        NoFaults | PublishTracked | build is publishing | log says build
caught  NoFaults AwaitingTracked: FACTORY_STEPS loses ('published', 'publish')
        NoFaults | AwaitingTracked | build is awaiting | log says publish
caught  NoFaults ApprovedTracked: FACTORY_STEPS loses ('approved', 'merge-approval')
        NoFaults | ApprovedTracked | build is approved | log says merge-approval
caught  NoFaults MergedTracked: FACTORY_STEPS loses ('merged', 'integrate')
        NoFaults | MergedTracked | build is merged | log says integrate
caught  NoFaults EndTracked: FACTORY_STEPS loses ('retired', 'close-out')
        NoFaults | EndTracked | build is ended | log says close-out
caught  OneFault StartTracked: launch.py no longer retries the stages a --self prepare left unlogged
        OneFault | StartTracked | build is building | log says prepare
```

After the model change (both exit 0, 10 of 10 mutants caught):

```text
NoFaults: 398 distinct states, 0 states break a rule
OneFault: 1758 distinct states, 0 states break a rule
check: no rule breaks
caught  NoFaults OnGraph: factory.yaml loses the edge merge-approval -> review
        NoFaults | OnGraph | build is fixing | logs merge-approval -> review
caught  NoFaults StartTracked: FACTORY_STEPS loses ('launch', 'prepare')
        NoFaults | StartTracked | build is building | log says prepare
caught  NoFaults FixRoundTracked: FACTORY_STEPS loses ('round', 'build')
        NoFaults | FixRoundTracked | build is fixing | log says build
caught  NoFaults StartTracked: FACTORY_STEPS loses ('round', 'try-it')
        NoFaults | StartTracked | build is building | log says try-it
caught  NoFaults PublishTracked: FACTORY_STEPS loses ('publish', 'build')
        NoFaults | PublishTracked | build is publishing | log says build
caught  NoFaults AwaitingTracked: FACTORY_STEPS loses ('published', 'publish')
        NoFaults | AwaitingTracked | build is awaiting | log says publish
caught  NoFaults ApprovedTracked: FACTORY_STEPS loses ('approved', 'merge-approval')
        NoFaults | ApprovedTracked | build is approved | log says merge-approval
caught  NoFaults MergedTracked: FACTORY_STEPS loses ('merged', 'integrate')
        NoFaults | MergedTracked | build is merged | log says integrate
caught  NoFaults EndTracked: FACTORY_STEPS loses ('retired', 'close-out')
        NoFaults | EndTracked | build is ended | log says close-out
caught  OneFault StartTracked: launch.py no longer retries the stages a --self prepare left unlogged
        OneFault | StartTracked | build is building | log says prepare
```

Replayed the real logging code with stubbed docket/hc. Both commands reached `merge-approval`, with all written edges allowed. The second replay failed the round write on purpose; the exit report printed `--to build`, which recovered `try-it → build`:

```sh
python3 .claude/skills/verify-factory-stage-log/replay.py prepare launch hand:review hand:try-it round hand:review hand:try-it 'publish visible' published
python3 .claude/skills/verify-factory-stage-log/replay.py prepare launch hand:review hand:try-it FAIL round hand:build hand:review hand:try-it publish published
```

Five additional in-memory probes: dropping any of `review → try-it`, `try-it → build`, or `try-it → publish` triggered `OnGraph`; dropping either publish row from `try-it` triggered `PublishTracked`. The probes restored the generated table.

## Review notes

Reviewed against `178f10dbea0a016088b58b4fd1da929d0f98ab14`, Standards then Spec then Risk. No Critical, Important, or Minor findings in the diff.

- **Standards — Ready.** The existing TLA+ state-machine structure holds; the new action comments cite the manual procedure and describe the abstraction. Both TLC configs and the diagnostic view name the new state. `git diff --check` passed.
- **Spec — Ready.** The dropped row went from missed to caught, and TLC checks the three try-it edges and both publish rows. The off-limits production paths are unchanged against the base. No browser or user-facing change to judge.
- **Risk — Ready.** Production files and stage-log formats are unchanged. The direct logging replays and five extra probes show the new paths are reachable and checked (proof level 4). Check and mutants regenerated `FactoryTables.tla` without leaving a diff. The model combines two successful manual entry writes; it does not check a failed manual entry or a preview that was never logged as try-it. No live docket/Herdr build was exercised.

No remaining sk-uxy work. No fresh test-agent sessions. Exited command terminals for coordinator cleanup: `t36x` (red), `t370` (green), `t371` (receipt).

## Final gates

Ran from `~/dev/utils/skills` with the gate runner under `nice -n 19`:

```sh
python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-uxy \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py'
```

```text
check_gate sk-uxy: ok
gates fix/sk-uxy-model-try-it: ok
```

`builds/sk-uxy/gates.json` records all three exits as 0, in order, at HEAD `54119ef12db273ef7bd1d452e26ba99306bc01ac`. The repo checker reported 68 skills and 0 errors. `docket check` in the main checkout was valid with no errors and unrelated ticket warnings.
