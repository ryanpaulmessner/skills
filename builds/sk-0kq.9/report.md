# sk-0kq.9: Retire a prepared-only build

Commit `76abc05d5c913c53d52d1507c57b8d3897a16b17` on `fix/sk-0kq.9-retire-prepared`. The worktree is clean.

## What changed

`closeout.py retire` accepts a loop with no `Terminal` field only when its last logged stage is `prepare`. For a clean build at its recorded base SHA, `--close` closes the ticket and `--keep --question` leaves it open with its ask. Both remove the worktree and branch without querying or removing build and scratch terminals. `--close` still handles local issue chats as before. The existing abandonment route logs `prepare → end`; the model now checks that route. Step 8 of `skills/dispatch/closeout.md` documents the case.

## Evidence

- RED: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.FactoryStageTest.test_retire_closes_prepared_only_build` exited 1. The CLI returned 2 with `refused at check_retire x-1: missing Terminal in loop.md`.
- GREEN: all five focused CLI tests passed (3.519 s), using real scratch Git repositories and fake hc and docket. They cover close, keep with its ask, a started build missing the terminal, an empty `Terminal` field at `prepare`, and refusal without data loss on an unpublished branch commit. The initial close and two existing launch and self-closeout tests also passed together.
- TLC: no rule breaks in 286 no-fault states and 1,418 one-fault states. `nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py` exited 0 and caught all nine mutants.
- `docket check` in the main checkout returned valid with no errors and unrelated ticket warnings. The build changed no ticket status.

## Review notes

### Standards

Ready. The exception only changes the retire guard. The existing plan still selects cleanup steps from the parsed terminal, and the existing abandonment transition handles the end stage. No Critical or Important findings.

### Spec

Ready. The CLI tests check the ticket, ask, worktree, branch, terminal operations, and stage log. `publish` still rejects a prepared build without a terminal, and started and coordinator builds keep their existing paths. No Critical or Important findings.

### Risk

Ready. The terminal exception does not bypass the Git preflight. The unpublished-commit CLI test proves this: retire refused, left the worktree and branch at the original commit, and did not close the ticket. No Critical or Important findings in the documented workflow. Concurrent `start` and `retire` on the same ticket were not tested or made atomic; step 8 tells the coordinator to run one or the other. No live Herdr or docket retirement was attempted. No browser checks apply.

## Final gate

Ran in the main checkout, with the gates executed by closeout in the build worktree:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0kq.9 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'
```

```text
check_gate sk-0kq.9: ok
gates fix/sk-0kq.9-retire-prepared: ok
```

All four exits are 0 in `builds/sk-0kq.9/gates.json` at HEAD `76abc05d5c913c53d52d1507c57b8d3897a16b17`. No implementation work remains. The finished scratch gate terminal is `t36d`; no test-agent sessions were started.
