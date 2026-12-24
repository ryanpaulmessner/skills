# sk-zss.4: Prototyping review routing

## What changed

- `factory/factory.yaml` and `launch.py` allow a non-visible build at `build` to go directly to `publish` after its gates pass. `closeout.py` reads `docket repo review-routing --json` in the project checkout. Only a literal `needs_review: false` selects the guarded edge. The normal review path stays in place for `true`, `null`, or lookup errors.
- The skip writes no review verdict. It uses the existing head-bound gate check, including the existing carry when publish only changes build records. Docket still decides whether to allow the merge.
- A fix round at `correct` still goes through `review` to `publish`. A send-back that returns to `build` can use the direct edge again when it qualifies. Approved or specified visible changes keep review and Try it. Mockup rounds still cannot publish.

## Evidence

- RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_prototyping_publish_skips_review_with_gate_evidence_at_pushed_head` failed because the CLI logged `build → review → publish`.
- GREEN: The same test passed. The `-k prototyping` run passed 5 tests, including the real fix-round CLI, visible publish, and a carried gate pass naming the pushed head and original tested head. The full dispatch suites passed at the final head.
- The stage-log check found no rule breaks in 616 NoFaults states and 2,698 OneFault states. The mutants gate also passed, including the mutant that removes `build → publish`. `docket check` in the main checkout returned valid with unrelated ticket warnings.

## Review

Reviewed against brief base `2ba46a23dd4509f22770ec01a303281c872fe6dd`. Compared with `6888567` separately to isolate this change from the three sibling merges.

- **Standards.** The state-machine skeleton places the guarded edge in `FACTORY_STEPS`; `factory_step` still executes the same logging and retry code. The factory validator caught the missing runner row on the first implementation pass. Added complementary report guards and verified the result. No open findings in this diff.
- **Spec.** The CLI covers the direct edge and the fallback for `true`, `null`, an error with `false` on stdout, and numeric `0`. Fix rounds and visible builds retain their existing paths. The stage-log model's pre-existing `Restart` guard still excludes committed work that the CLI now allows; the coordinator filed `sk-xr6.49` for that drift. The model's sync marker remains unchanged.
- **Risk.** Proof level 4 for the dispatch evidence contract: real Git in the CLI fixture verifies that the passed gate names the pushed SHA and the direct edge records no review verdict. The writer and schema are unchanged. Docket's `docket-p9m.21` report separately verifies that its reader accepts this evidence. No live Docket/GitHub typed merge was attempted. The form-engine check belongs to the owner after merge.

## Final gates

Implementation commit `f5fa016`. Final head `d7764f3c6200d70dec236ebbab39db7abc5bc995` includes the requested base merge from `6888567`. Clean worktree; no push or PR. No child agents or previews. The gate terminal `t5fq` exited 0.

Ran from the main checkout:

```sh
env UV_PYTHON_PREFERENCE=managed nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-zss.4 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

```text
check_gate sk-zss.4: ok
gates feat/sk-zss.4-prototype-skip-review: ok
```

`gates.json` records exit 0 for all seven commands at that head. No remaining build work.
