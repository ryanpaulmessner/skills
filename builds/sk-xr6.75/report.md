# sk-xr6.75 build report

## Changed

- `skills/dispatch/scripts/closeout.py`: `tip-merge` and `regate` use `chore(<ticket>): merge <base> into <branch>`; `queue --gate` uses `chore(<ticket>): trial merge <head short> into <base>`. All merge commit producers use one formatter. Publish behavior and the review guard are unchanged. Git hooks still run.
- `tip-merge` prints the output of a non-conflict merge refusal without sending a fix round. It checks the index before aborting a pending merge: a real `commit-msg` refusal can leave `MERGE_HEAD` just like a conflict. Conflicts and failing gates still send a round.
- `skills/dispatch/scripts/test_closeout.py` covers those paths at the CLI with real Git repositories and hooks. `skills/dispatch/closeout.md` documents the refusal behavior.

## Evidence

- RED: `cd skills/dispatch/scripts && nice -n 19 python3 -m unittest test_closeout.CloseoutTest.test_tip_merge_pushes_one_merge_after_gating_its_head` failed with `git merge failed`, `expected a conventional commit subject`, and an attempted fix round. Before their fixes, the same CLI fixtures showed `regate` rejected by the strict hook, `queue --gate` reporting the candidate `breaks`, and an always-rejecting hook sending a fix round.
- Review mutation: an otherwise conventional `tip-merge` subject with the wrong branch passed the hook but made `test_tip_merged_head_can_publish_without_another_review` fail with `no review recorded for this head`. Reverted before commit.
- GREEN: 10 focused CLI tests passed, including exact subjects, refusal without a round or changes to refs/receipt, conflict and gate-failure rounds, and republishing the same tip-merged head without another review. `git diff --check` passed; `docket check` reported valid with unrelated existing warnings.

## Review findings

Reviewed `4ab2ad2f613cb61d29cd84bf83f20599a81c0fa2...HEAD` in order:

- **Standards — Ready.** No findings. One subject formatter, existing trial and gate lifecycle retained, and tests observe CLI outcomes, Git commits, and persisted state. Out of scope: unrelated `closeout.py` paths.
- **Spec — Ready.** No findings. Git leaves `MERGE_HEAD` for the rejecting hook on this host, so the unresolved index (not the presence of `MERGE_HEAD`) determines whether a failure goes back as a conflict. No changes to `launch.py` or docket. Out of scope: routing hook refusals for `regate` and `queue` differently from their existing failure paths.
- **Risk — Ready with one minor diagnostic limitation.** A non-conflict Git error from another source could also get the hook-refusal headline (`gate_tip_merge`); Git's original output is still included and no PR ref or gate receipt changes. The safety fact is proven at level 4: the real rejecting-hook test leaves both refs, the receipt, and the worktree list unchanged and does not request a fix-round slot; the real conflict test still sends one. The publish test and its wrong-subject mutation prove the merge subject remains compatible with the unchanged review guard. The actual dotfiles `cog` hook was not run; the fixture substitutes a strict conventional-message hook.

## Final gate

Passing HEAD: `4da40f35934f43a46dadd22726d739993589d1fd`, clean worktree. Gate terminal `t6m0` exited 0. No test sessions were started.

Ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.75` from the main checkout with these `--gate` arguments, in order:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

```text
check_gate sk-xr6.75: ok
gates fix/sk-xr6.75-merge-subject: ok
```

`builds/sk-xr6.75/gates.json` records exit 0 for all seven gates at that HEAD. No build work remains; publication is with the coordinator.
