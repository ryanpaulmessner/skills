# sk-czw round 2 report

## What changed

Only `skills/dispatch/scripts/test_closeout.py` changed in this round. On the merged base, the real `launch.py round` asks docket for a `fix_round` slot before restarting the ended build. The test fake always reported support for `slot --help` and returned empty stdout for `slot ask`, so `launch.py` failed to decode the reply and rolled back.

The fake now answers the help probe correctly and requires an explicit reply to the exact `fix_round` ask. The two existing tests explicitly grant a slot and check that the build restarts; their branch, gate log, and conflict-output assertions remain. A new test replies `waiting` and verifies no restart, no new brief or loop change, and no push.

## Evidence and review

- Reproduced both reported failures at `71871bb88db1f37c545807d40603a48bd6fc83d0`. Both passed after the fixture fix. The new waiting test and both existing slot-release tests also passed (5 focused tests).
- **Standards:** The test double follows the `test_launch.py` slot contract. The round diff passes `git diff --check`. The diff against the original brief base also includes two inherited EOF whitespace warnings in `builds/sk-lnd/brief-r2.md` and `builds/sk-qpu/brief-r2.md`; left out of scope.
- **Spec:** Existing send-back assertions were not weakened. The explicit ask and restarted terminal are now checked, as is rollback while waiting.
- **Risk:** No production changes. The tests exercise the real round launcher with a fake docket and Herdr; no live slot, terminal or GitHub branch was touched. No open Critical or Important findings. Publication stays with the coordinator.
- Main-checkout `docket check`: `valid: true`, zero errors, one existing epic warning.

## Final gates

Passing HEAD: `30a308faeb4e1785922cf44f01ebd21b270d16f1` on `feat/sk-czw-tip-merge`. The worktree is clean. No child terminals were started.

Ran from `~/dev/utils/skills`:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-czw \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/mutants.py' \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'
```

```text
check_gate sk-czw: ok
gates feat/sk-czw-tip-merge: ok
```

`builds/sk-czw/gates.json` records all five exits as `0` for the passing HEAD. The gate recorded local tracking ref `82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b` as its base.
