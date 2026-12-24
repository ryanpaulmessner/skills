# sk-c5p build report

## Changed

- `skills/dispatch/scripts/closeout.py`: After opening or reusing the PR, publish checks docket’s ticket JSON before placing each review hold. For a ticket with an open local or cross-repo blocker, it skips the hold and prints one line naming the blockers and saying the PR is the ask. Closed dependencies do not suppress the hold. Other hold refusals still fail at `pull_request`.
- `skills/dispatch/scripts/test_closeout.py`: CLI tests with fake docket and GitHub cover open local and cross-repo blockers, closed dependencies, and an unrelated hold refusal.
- `skills/dispatch/closeout.md`: Step 6 explains the blocked-ticket case. Docket’s hold and merge-order rules are unchanged.

## Evidence

The original CLI regression (`PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_publish_uses_the_pull_request_as_the_ask_for_a_blocked_ticket`) went red with `AssertionError: 1 != 0`, `failed at pull_request`, and `hold requires a ready approved ticket`, after push. After the change, all four focused CLI tests passed. A read-only check of real docket JSON confirmed that `blocked_by` keeps closed dependency IDs and cross-repo statuses appear in `foreign_blockers`. `docket check` returned `valid: true` with an unrelated epic warning.

The ordered gates below were run in the build worktree through main checkout’s `closeout.py gate sk-c5p`. All three recorded exit 0 at `c19d657b2d22c8f87b5f55ffde056e6b959c249d` in `builds/sk-c5p/gates.json`:

1. `python3 scripts/check.py`
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
3. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Final gate output: `check_gate sk-c5p: ok` and `gates fix/sk-c5p-blocked-publish: ok`. Gate terminal `t3v4` exited 0. No fresh agent terminals were started.

## Review notes

- **Standards — Ready:** Reviewed against `3691102b10ef62e909077265bbf85933771043df`. The change adds a guard inside the existing publish step, not a new transition. It uses Python 3.9-compatible code and follows the existing CLI test seam. `git diff --check` passed. No findings.
- **Spec — Ready:** The fake-docket CLI tests prove PR creation and exit 0 with a blocker, one explanatory line, a hold when all dependencies have closed, and a nonzero exit for an unrelated refusal. No findings. Docket’s merge implementation is out of scope.
- **Risk — Ready:** The existing lock still covers the hold decision, and the only new reason to skip an absent hold is a known non-closed dependency. The four CLI tests exercise that distinction (proof level 4). Docket still controls merge order. A blocker change between reads and the hold can still produce a real refusal; it is intentionally not swallowed. No live PR was published or merged by this build.

## Commits and handoff

- `bb717839b84c411d6c48f52a0e04743bbed98944` — blocked publish fix, CLI regression tests, and docs.
- `c19d657b2d22c8f87b5f55ffde056e6b959c249d` — cherry-pick of the applicable model-fallback hunk from `81919a6`. The score-test hunk conflicted because the pinned base has no `test_retire_records_declared_scores_from_the_first_publish`; the conflict was resolved without importing that unrelated test.

Worktree is clean. No implementation work remains; publication is with the coordinator.
