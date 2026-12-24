# sk-xr6.60 build report

## What changed

`749aaed1a232e36feecad6b1c8f4518db1f6e934` adds `RestartAfterWork` to the NoFaults model. On a confirmed build with commits, no PR and a report still outstanding, it requires `ENABLED Restart` under the model's existing terminal-gone and descendant-HEAD assumptions. The old `~commits` guard is reinstated only in the mutant's temporary TLC model. No dispatch code, existing invariant, bound, known-finding entry or sync pin changed in this commit.

`3e590cb9c5dcb9f1cd6f0c6f2656c3b2acf9cec0` merges main `2298d9f70c078fbc93ee5a6176e3befaf17811cf`, including sk-xr6.57’s fix and mutant for finding E. `a86347dceb654e4471bb8020ad668288acc2acd0` merges main `1183462b0e8c7ac0fe4c52cf78580ffae4300688`. Both merged cleanly; the second merge made no change to the verifier files.

## Evidence

- Red: `python3 .claude/skills/verify-factory-stage-log/mutants.py` exited 1 with `MISSED NoFaults RestartAfterWork: Restart requires ~commits again`; every existing mutant was caught.
- Green: the same command caught `NoFaults | RestartAfterWork | build is building | log says build`. On the merged tree, the mutant's raw TLC trace confirms `none/FALSE → prepared/FALSE → building/FALSE → building/TRUE` for `pos/commits` (`Prepare → Launch → Work`); the tracked model was byte-for-byte unchanged by the probe.
- On the merged tree, `check.py` explored 909 NoFaults states and 3,309 OneFault states; all 16 findings were known (8 per config). `docket check` was valid with unrelated ticket warnings. Worktree clean.

## Review notes

- **Standards — Ready.** Reviewed the diff against the brief base, separating inherited main changes from the four-file build delta. The check lives in the existing declarative model. The temporary model override is a keyword-only input and does not mutate the checkout's source. `git diff --check` was clean. No Critical, Important or Minor findings. Declined to re-review inherited features.
- **Spec — Ready.** The post-`Work` state requires restart to remain enabled even when it would write no log entry. The mutant changes the actual `Restart` guard, not a log row, and is caught specifically by `RestartAfterWork`. Terminal disappearance and descendant HEAD remain restart scenario assumptions, not new state variables. No Critical, Important or Minor findings. Declined to review restart modes outside the ticket or to recertify the covered dispatch paths since the sync pin.
- **Risk — Ready.** The model substitution is confined to TLC's temporary directory, verified by checking the tracked source bytes before and after the mutant run. Both checker configs and the full mutant gate passed together after integrating the overlapping finding E changes. No Critical, Important or Minor findings. No production or browser replay was needed for this model-only change.

## Final gates

Ran in Herdr terminal `t5vb` from `~/dev/utils/skills`:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.60 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

Exit 0: `check_gate sk-xr6.60: ok` and `gates fix/sk-xr6.60-restart-guard-mutant: ok`. `builds/sk-xr6.60/gates.json` records exit 0 for all five commands on HEAD `a86347dceb654e4471bb8020ad668288acc2acd0` against main `1183462b0e8c7ac0fe4c52cf78580ffae4300688`. No open implementation work. No push or PR.

Herdr terminals started (all exited): `t5tz` red, `t5v0` green, `t5v3` first merged gate, `t5v6` merged model check, `t5vb` final gate. No agent test sessions started.
