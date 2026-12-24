# sk-xr6.62 build report

## Changed

- `skills/dispatch/scripts/closeout.py`: unmarked publishes absorb up to three base-tip moves by default (`--max-base-moves N`). Each retry merges the new tip, discards any carried pass, and runs all gates at the resulting head before checking the base again. A conflict, captured evidence, changed base branch, or exhausted limit still stops publication. A base-move refusal says how many moves were absorbed and prints the shell-quoted rerun command.
- `skills/dispatch/scripts/test_closeout.py`: the fake remote advances `main` twice during one publish. The test checks both merge parents, the three tested heads, the pushed head's receipt, and one PR creation. The configured-cap test stops after one absorbed move without pushing or posting, and checks the rerun arguments. The stage-log test now covers two retries and one transition into publish.
- `skills/dispatch/closeout.md`: documents the retry and refusal paths.

**Decision:** Re-merge and re-gate, rather than deliberately push a behind head. A clean merge alone does not show the gates pass on the integration. The bounded retry publishes the tested merge head and keeps the receipt true without waiting indefinitely. The approval procedure and merge guard are unchanged.

## Evidence

- Red: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_publish_opens_a_pull_after_two_base_moves` failed on the brief base with exit 1 at the second `push`, `base moved; sync and recapture`. The same test passed with the fix. Changing the cap comparison from `>=` to `>` made the configured-cap test fail because the publish pushed and opened a PR when it should have stopped. The mutation was reverted.
- Seven focused tests passed on the merged tree, including both gate-timeout tests, the two-move regression, cap, conflict, marked evidence, and stage-log checks.
- `docket check` returned `valid: true`, with existing warnings unrelated to the patch. The pre-commit factory model reported only known findings and caught all its mutants.

## Review findings

- **Standards:** No open findings. Reuses the existing publish plan's retry path; the successful-move count bounds it without adding a parallel workflow. `git diff --check` passed. No formatter or unrelated cleanup.
- **Spec:** No open findings. The two-move CLI test proves push and PR creation; the cap and marked/conflict tests prove refusal behavior. Actual publishing to GitHub was not attempted in the build session.
- **Risk:** No open Critical or Important findings. The safety fact is that the exact head pushed after retries was run through the gates and is the tip in `gates.json` (CLI test against a real local bare remote and fake forge). The stage-log test proves each retry records its own gate pass without repeating the publish transition. `approved`, `gate_record`, `require_gates`, and docket were not edited by the ticket patch. The existing window between the last base check and the push remains; this does not change the approved-head checks.

## Commits and final gates

- Patch: `b9955ec8287b2919735a30924bee9fe232f65d7a`.
- Passing HEAD: `75f7ab4b95deba53e977be5d7720a82978dc7c1f`, after the coordinator-authorized local merge of `818a10657465267ff57a506b2e801d77805d2bb3`. The only conflict was in the publish docs; kept the new retry text and main's interrupted-gates section.
- The first attempt could not acquire the main checkout lock. The retry on the pre-merge head failed two pre-existing gate-timeout assertions under the main checkout's subreaper (`builds/sk-xr6.62/gate-fail-1.log`). The pinned base's timeout tests passed in a standalone run without that outer gate supervisor. Merging main brought in its supervisor fix without changing this ticket's patch scope.
- Final `closeout.py gate sk-xr6.62` in Herdr `t5zf` exited 0 and printed `check_gate sk-xr6.62: ok` and `gates fix/sk-xr6.62-publish-base-moves: ok`. `builds/sk-xr6.62/gates.json` pins the passing HEAD and records exit 0 for these exact commands in order:

```sh
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

No remaining build work. Worktree clean; coordinator owns publication. Finished scratch terminals: `t5yb` (pre-commit checks), `t5yk` (lock refusal), `t5yn` (pre-merge gates), `t5zd` (baseline probe), `t5zf` (passing gates).
