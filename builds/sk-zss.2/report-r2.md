# sk-zss.2 — build report

## Changed

- `approved` now takes `type_personal` and `type_prototyping` only from an affirmative docket verdict for the exact PR URL and full head. Both forms still print a standalone head-pinned merge command. Production still waits for Approve; `hand-over` and `queue` still require direct approval.
- `approved <ticket>` saves the latest typed observation in local Git metadata, which is never published. A later successful owner, carried, or records verdict clears it. `retire` posts one **Merged by the personal rule** Inbox notice only after verifying the recorded pull and head merged into the base. The notice gives the link, head and GitHub Revert instructions. A failed send that already filed the notice is safe to retry.
- `closeout.md` states the limit: an owner Approve between `approved` and the standalone merge can still leave a notice because attribution is to the pinned pre-merge verdict, not the guard's later observation.

## Evidence and review

Reviewed `f35b1cf37bee3e612bdf658172aa348388a1b30d...HEAD`; sk-czw was brought in first at `3756367`, and the typed slice was also reviewed separately against that merge.

- **Standards — Ready.** Fixed the model fixture to use the local Git metadata directory and check typed acceptance in both CLI forms (`.claude/skills/verify-merge-approval/check.py:207,321`). The notice steps extend the existing close-out plan; no dispatcher or new stage graph was introduced. No remaining Critical or Important finding.
- **Spec — Ready for revised scope.** CLI tests with real Git and fake gh/docket cover both typed reasons, bad verdicts, a production-style missing verdict, and notices only for the matching merged PR and head. The positive typed cases failed before implementation and passed after. The production refusal still prints the owner instruction without a merge command. `HEAD_MOVES` stays unchanged: decision 10 names build→review and review→publish as the legacy edges. Docket’s current reader prefers head-bound check entries (sk-zss.3), falling back to those two exact edge names; adding correct→review on the writer alone cannot change the verdict.
- **Risk — Ready with documented limit.** Fixed a retry race at `closeout.py:1442–1481`: the docket writer inherits an exclusive notice lock, so a killed retire process cannot leave a writer racing the next retire. Fault-injection test `test_retire_retry_waits_for_the_writer_if_retire_was_killed` failed without the inherited FD (returned 0 while the first writer was still running) and passed when restored. Separate CLI tests cover a write followed by an error, a second retire leaving Inbox unchanged, and refusal to notify before the base contains the head. This proves the retry and head-binding contracts at the CLI seam. The accepted owner-Approve timing limit remains; no Critical or Important findings open.
- `docket check` in the main checkout returned `valid: true`, no errors. No live personal/production/protected-path checks or browser setup: those live checks are the coordinator’s post-merge work. Prototyping stage routing belongs to sk-zss.4 per coordinator; the factory and stage-log model were not changed.

## Final gates

Passing tip: `a5361362009e5ef247df52492dfa4ee3970e1e9c`. Commits: `3756367` (required sibling merge), `b9a8697` (typed permits and notice), `a536136` (retry safety and expanded coverage). Worktree clean; nothing pushed.

From the main checkout, ran the following under `nice -n 19` in labeled Herdr terminal `t4mf`:

```sh
env UV_PYTHON_PREFERENCE=managed nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-zss.2 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'python3 .claude/skills/verify-merge-approval/mutants.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'
```

`UV_PYTHON_PREFERENCE=managed` selects the already installed Python 3.9.25 without downloads. `hc wait t4mf` returned exit 0. Final output:

```text
check_gate sk-zss.2: ok
gates feat/sk-zss.2-typed-merge: ok
```

`builds/sk-zss.2/gates.json` records exit 0 for all five commands at that tip. The preflight verifier terminal `t4m8` and final gate terminal `t4mf` both exited 0. No child agent sessions or previews were started.
