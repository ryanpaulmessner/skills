# sk-1fi — Merge round

Merged local `main` at `6538341aac230397d1986f8af09e4bffe7465e00` into `fix/sk-1fi-research-retire`. The merge commit is `61e1f0382efac7a1df3832ce3bcfce0039f9a26f`; its worktree is clean. Nothing was pushed.

Resolved `skills/dispatch/closeout.md` and `skills/dispatch/scripts/closeout.py`. Kept main's runner abandonment and result, dependency holds, design-round archival and stage logging, typed merge notices, checkout lock, supervised gate groups and publish base-move handling. Kept the Research results instructions, `--review`, and both sides' tests.

`--review` remains an explicit retirement mode because the existing review question is the only ask. It removes the terminal, worktree and branch without closing the ticket, touching its notes, adding an ask or hold, or advancing the stage. `--close` still hands the close decision to docket. The carried-forward `close-out → end` criterion is superseded by the coordinator's confirmation; that stage change belongs to sk-xr6.21.

## Review notes

- **Standards:** No findings. Reviewed against the brief's `178f10dbea0a016088b58b4fd1da929d0f98ab14`, separating incoming main changes from the merge delta against `6538341`. Relative to incoming main, code changes are confined to retire and its tests. `git diff --check` passed.
- **Spec:** No findings. Eight focused CLI tests passed, covering the four research cases from round 1 plus runner abandonment, held dependencies and design retirement. No test assertions were changed, and no cases were dropped.
- **Risk:** No findings. The fake-docket CLI checks prove that invalid review questions stop before cleanup and that valid retirement leaves the ticket and stage alone. Both full suites passed on both Python versions. Real docket owner acceptance and a real send-back relaunch were not exercised. No child agent or preview was needed.

## Final gates

Ran the ordered gate list once on `61e1f0382efac7a1df3832ce3bcfce0039f9a26f`. All seven commands exited `0`; `builds/sk-1fi/gates.json` records that exact tip and base. Herdr gate terminal `t61r` finished with exit `0` and remains available to the coordinator for cleanup.

```bash
hc run --bg --label ticket=sk-1fi --label scratch=1 --name sk-1fi-r2-gate \
  --cwd ~/dev/utils/skills nice -n 19 python3 \
  ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-1fi \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

```text
check_gate sk-1fi: ok
gates fix/sk-1fi-research-retire: ok
```

The commit hook's docket check returned `valid: true` with no errors and unrelated backlog warnings. No build work remains; publication and sk-xr6.21 are with the coordinator.
