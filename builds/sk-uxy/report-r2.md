# sk-uxy round 2: merge resolution

Merge commit: `fbcb36cdff4a600438b0ecdd7500e1629bbedadf`. Parents: branch `ac54fd68dc2bc650423814f4f9db8e3994515b7c` and `origin/main` `3691102b10ef62e909077265bbf85933771043df`. Worktree clean. No fetch or push.

## Conflicts resolved

All conflicts were under `.claude/skills/verify-factory-stage-log/`. PR #243 (`sk-xr6.13`) added explicit review and `--sent-back`; its report and production rows agree on their intent.

| Conflicted file | Resolution |
|---|---|
| `FactoryStageLog.tla` | Kept main's `ReviewStart` and `Round(sentBack)`. Replaced the old combined manual review/try-it action with `reviewing → try-it`, using main's review state. Kept main's explicit `--sent-back → build` and ordinary findings `→ correct`, with the try-it exception: both production round rows from `try-it` go to `build`. Both publish procedures can still exit try-it. |
| `SKILL.md` | Kept main's review coverage, round flag, and removal of static state counts. Added the try-it coverage and documented the new entry: `review-start`, then a successful manual `try-it` write. |
| `view.ts` | Kept the review action and added a try-it action and state. The round label now allows either flag form without implying the flag is required to leave try-it for build. |

Both TLC configs kept `ReviewTracked` and `TryItTracked`. Kept every mutant from both parents and added one for the newly reachable `('round sent back', 'try-it')` row. Production files and the generated table match the incoming main tree. No new production finding; `known-findings.txt` is unchanged.

## Evidence

Original mutant-first result (full initial red and green runs in `builds/sk-uxy/report.md`):

```text
NoFaults: 282 distinct states, 0 states break a rule
OneFault: 1402 distinct states, 0 states break a rule
check: no rule breaks
MISSED  NoFaults StartTracked: FACTORY_STEPS loses ('round', 'try-it')
```

The pre-merge try-it model covered 398 and 1,758 distinct states. Main's #243 report recorded 530 and 2,450. The merged model's `check.py` output:

```text
NoFaults: 602 distinct states, 0 states break a rule
OneFault: 2654 distinct states, 0 states break a rule
check: no rule breaks
```

Merged `nice -n 19 python3 -u .claude/skills/verify-factory-stage-log/mutants.py`: exit 0, all 13 caught.

```text
caught  NoFaults OnGraph: factory.yaml loses the edge merge-approval -> review
        NoFaults | OnGraph | build is building | logs merge-approval -> review
caught  NoFaults StartTracked: FACTORY_STEPS loses ('launch', 'prepare')
        NoFaults | StartTracked | build is building | log says prepare
caught  NoFaults ReviewTracked: FACTORY_STEPS loses ('review-start', 'build')
        NoFaults | ReviewTracked | build is reviewing | log says build
caught  NoFaults StartTracked: FACTORY_STEPS loses ('round sent back', 'review')
        NoFaults | StartTracked | build is building | log says review
caught  NoFaults FixRoundTracked: FACTORY_STEPS loses ('round', 'build')
        NoFaults | FixRoundTracked | build is fixing | log says build
caught  NoFaults StartTracked: FACTORY_STEPS loses ('round', 'try-it')
        NoFaults | StartTracked | build is building | log says try-it
caught  NoFaults StartTracked: FACTORY_STEPS loses ('round sent back', 'try-it')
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

Replayed the merged logging procedures against stubbed docket/hc:

```sh
python3 .claude/skills/verify-factory-stage-log/replay.py prepare launch review-start hand:try-it round review-start hand:try-it 'publish visible' published
python3 .claude/skills/verify-factory-stage-log/replay.py prepare launch review-start hand:try-it FAIL 'round sent back' hand:build review-start hand:try-it publish published
```

Both reached `merge-approval` on-graph. The plain round logged `try-it → build`; after the forced failure, `round sent back` printed `--to build` and replaying that command logged the same move. Replay omits the head SHA on `build → review` by design; this emitted the expected warning and did not affect graph classification.

## Review notes

- **Standards — Ready.** Reviewed the model diff against the brief's base `178f10dbea0a016088b58b4fd1da929d0f98ab14` and the resolution against `3691102b10ef62e909077265bbf85933771043df`. No conflict markers or whitespace errors. The model, both configs, view, and docs agree on the two states.
- **Spec — Ready.** Main's review entry and send-back mutants still fire. Both try-it row mutants now fire. No production file differs from the incoming main tree, and no test from either parent was removed.
- **Risk — Ready.** TLC and logging replays check reachable behaviour without adjusting the production tables. The generated table remains clean. Failures of the manual `try-it` entry and trials never logged as `try-it` remain outside the model. No live docket/Herdr build or browser check was required or run.

No open findings or remaining build work. No test-agent sessions. Exited command terminals for coordinator cleanup: `t3jy` and `t3jz`.

## Final gates

Ran from `~/dev/utils/skills` with the runner under `nice -n 19`:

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

`builds/sk-uxy/gates.json` records all three exits as 0 at `fbcb36cdff4a600438b0ecdd7500e1629bbedadf`. `docket check` was valid with zero errors and one unrelated warning.
