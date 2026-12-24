# sk-zss.6 — Publish does not invent a review

## What changed

`skills/dispatch/scripts/closeout.py` checks review evidence after the gates, before pushing or logging a review exit. With no review evidence, only a successful routing read returning literal `needs_review: false` can waive review on the non-visible skip path. A withdrawn or unreadable waiver stops publication, including after gates rerun for a moved base. Already logged skip stages are not erased. `launch.py` never falls back to the ordinary review rows when asked to log a skip. Legacy builds without a stage log still publish without stage logging.

Publish accepts either a `review` check with result `pass` and a full head SHA in the current build/round, or an on-graph `review-start` entry still at `review` or `try-it`, with the exact `coordinator started review` reason and `branch HEAD <sha>` evidence. A new build/fix round or a superseding review result or entry stops the search. The evidence head must be the starting branch head or lie on its first-parent path through recognized closeout commits only: a `chore(<ticket>): merge <base> into <branch>` with its second parent on the selected base, or a `docs(<ticket>): publish change documents` commit changing only `builds/<build ticket>/` or `tickets/` paths. This preserves retries after closeout's own merges and document commits without accepting an intervening product commit. Closeout's merges and document commits in the current invocation do not change which starting head it checks.

### Foreman contract

- Exit **1**, first diagnostic: `failed at gates <branch>: no review recorded for this head; run review before publishing`.
- New `factory/factory.yaml` `x-runner` row (spec row 24a): `writing_pr` + `routing_requires_review` (runner, guard `clear`) → `reviewing`, effects `log_review`, `start_reviewer`.
- Use that event if a skip-path writer's routing recheck no longer permits the skip, or if the above diagnostic comes back from publish. Classify it before generic `gate_failed`; the writer is still in `writing_pr` for this result. The two `building / reported` routes remain complementary. Docket routing was not changed.

## Evidence

- **Red:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_closeout.py -k test_publish_stops_when_routing_changes_during_gates` initially returned 0 from publish; the output showed `build -> review`, `review -> publish`, a push and a PR. The scratch gate changed fake docket from a review waiver to requiring review while publish was running. The same CLI test now requires exit 1, the refusal diagnostic, no review transitions, no remote branch and no PR creation.
- A second red test moved the base and withdrew the waiver during its gate rerun. Without the rerun check it pushed; with the check, only the earlier direct `build -> publish` move remains and the remote branch is absent.
- Focused CLI tests passed for failed routing even with `false` on stdout, unknown/non-boolean routing, ordinary prototyping skip, production with a recorded pass or manual `review-start`, closeout-only retries, and refusal of a hand commit that uses the generated docs subject but changes code. Reviewed multi-base retry still logs publish once. Tests run the real CLI with a scratch Git remote and stubbed docket/forge.
- Stage model: 841 distinct no-fault states, 3,151 one-fault states, zero violations; all 20 mutants caught. Factory check: 11 stages, 9 workers, zero errors. Offline `docket check`: valid with no errors; existing workspace warnings only.

## Review findings

- **Standards — Ready.** Routing and the recorded stage select rows in the existing tables. The skip has an explicit no-op row for a retry already in `publish`, not a normal-row fallback. No new record format or persistence. Broader dispatch refactors were out of scope.
- **Spec — Ready.** The guard distinguishes a real prior review from an unreviewed skip and does not require a new manual workflow. Updated older test fixtures to call `review-start` before testing reviewed flows. The first recorded gate exposed five missed fixtures; the focused rerun passed all five, then the final full gates passed. Foreman's executor was outside this checkout's scope; the blueprint and contract are ready for its consumer.
- **Risk — Ready within scope.** Proof level 4: the CLI tests show both outcomes, including a trusted closeout-only history that retries and an identically named docs commit that changes code and is refused. Git recognizes closeout merges by their generated subject and base ancestry; this is not signed provenance. The stage-log model does not cover concurrent procedures, and no live forge publication or Foreman run was attempted. No open Critical or Important findings.

## Final gate

Refreshed base: `6538341aac230397d1986f8af09e4bffe7465e00`. Implementation: `fd39b17a073163be159b9b47dcb39c854e147692`. Passing HEAD: `e6b5493de98c6a74520b518e99a5f521916bda45`. Worktree and `git diff --check` are clean.

`closeout.py gate sk-zss.6` ran from the ticket checkout in Herdr `t62v`. Exact ordered commands recorded with exit 0 in `builds/sk-zss.6/gates.json` at the passing HEAD:

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

Terminal exited 0:

```text
check_gate sk-zss.6: ok
gates fix/sk-zss.6-publish-review-fail-closed: ok
```

Scratch command terminals for coordinator cleanup: `t622` (exited; initial direct invocation discovered no tests), `t623` (stopped after an obsolete fixture run), `t62b` (model and mutants), `t62k` (first gate, details in `gate-fail-1.log`), `t62v` (passing final gate). No child agents, preview, push or PR. No implementation work remains in this build; Foreman wiring and publication are coordinator follow-up.
