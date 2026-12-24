# sk-xr6.21 — Merge round

## What changed

Merged local `main` at `39de35c05456753198c059aa77391228f49b0b18` into the build branch. The merge retains main’s after-pick round and mutant, publish pull pin, startup/restart handling, and design and abandon retirement. It does not take `--spec-epic` from PR 323 or the review guard from PR 320. Research still retires without moving the log while review is open. After verified Accept it logs `review → close-out → end`, including when cleanup already ran. The new edge is off-graph for code tickets.

`b9dff3a` is patch-equivalent to the sk-xr6.24 fixes on main. It remains in the merge ancestry but was not reapplied and contributes no duplicate test changes to the diff against the merged main.

## Evidence and review

- **Standards — Ready.** Conflict resolutions preserve main’s transition rows and reuse its `set_row` mutant helper. `git diff --check` is clean against the merged main. The original brief base comparison shows only inherited whitespace diagnostics in `builds/sk-xr6.49/model-update.patch`; this round does not touch that file.
- **Spec — Ready.** Preserved both open-review stage tests: retirement keeps a log at `build` if review was never logged and keeps it at `review` otherwise. The fake-Docket, real-Git CLI tests verify both Accept timing paths, repeated retirement, stale Accept rejection, and the code-ticket off-graph classification. The malformed-condition checker tests pass. The one-shot Accept fixture was updated to expect main’s current `x-1-build` name; no assertions about retirement behavior were dropped.
- **Risk — Ready.** Runtime changes against merged main remain limited to the research path and the guarded edge. The merged model found no violations in 909 no-fault states and 3,404 one-fault states; all 24 mutants were caught. `docket check` in the ticket checkout reported no errors (unrelated ticket warnings). No live Docket owner action or browser check was performed.

## Remaining work

None for this round. Fresh prepare after a Send back that arrives after early research cleanup remains outside this ticket. No later tip was merged, per the brief.

## Commit and final gates

Passing, clean HEAD: `13ef9a6f7a54c72825967e91aae0c26a976e8fda`.

The initial precommit mutant run stopped when mise could not spawn a Tokio thread. The coordinator authorized retrying the read-only toolchain probe after load subsided and using the documented `TLA2TOOLS` and `JAVA` environment. The precommit check and mutants then passed. The owner stop ended gate terminal `t6fj`; after the coordinator resumed the build, terminal `t6fs` ran the same ordered gates once. Java was capped at four processors; the commands below were unchanged.

`builds/sk-xr6.21/gates.json` records exit 0 for every command at the passing HEAD. Its `base` field is the local tracking ref observed by `closeout.py gate` (`fb7df033`); the merge parent tested in that HEAD is `39de35c`, as instructed.

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Final output: `check_gate sk-xr6.21: ok` and `gates feat/sk-xr6.21-research-edge: ok`. Round command terminals `t6f5`, `t6fh`, `t6fj`, and `t6fs` are no longer running. No interactive test agents were started.
