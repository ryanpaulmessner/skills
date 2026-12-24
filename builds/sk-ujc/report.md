# sk-ujc report: publish retries once when the base moves during its gates

Complete. Branch `fix/sk-ujc-publish-retry`, worktree `~/dev/utils/ujc-publish-retry`.

## What changed

- `skills/dispatch/scripts/closeout.py`
  - `push`: when the base check finds that only the base branch tip moved (same default and base branch names), and this is `publish`, not yet retried, with no design captures (`a.marked`/`a.pictures`), it sets `a.moved` and raises `BaseMoved` (subclass of `ValueError`). Every other mismatch, and `records`, still raises `base moved; sync and recapture` (now the constant `BASE_MOVED`).
  - `execute`: catches `BaseMoved`, prints `push <branch>: base moved to <sha>; merging it and rerunning the gates`, and splices `merge_moved_base, gates` in before `push`. This works the same way as the existing `check_retire` plan edits. The normal publish output is unchanged.
  - New effect `merge_moved_base`: drops any reused or carried receipt (`a.receipt = None`), sets `a.target` to the new tip and runs the same `chore(<ticket>): merge <base> into <branch>` merge. If the merge fails, it runs `git merge --abort`, confirms HEAD is back at the gated head and stops with `base moved; sync and recapture` plus git's output. The gate pass at the gated head is kept, which matches today's state after a push refusal.
  - `gates`: on the rerun (`a.moved` set) the full gate list runs at the merged head and `gates.json` is written with `tip` set to that head and `base` set to the new tip. It skips `factory_step`, because the build is already logged at `publish`.
  - A second move during the rerun reaches `push` with `a.moved` already set and stops with today's message.
- `skills/dispatch/closeout.md` step 6: one paragraph on the retry and when it still stops.
- `.claude/skills/verify-factory-stage-log/FactoryStageLog.tla`: comment on `PublishPost` only. The rerun happens inside that step and logs nothing. The model logic is unchanged.

Out of scope and unchanged: the gate commands, the Approve rule, `gate_record`/`require_gates`, docket and the dotfiles.

Decision taken in this build: marked (design) publishes still stop on a moved base. Their `Captured: <base> <head>` line and `check_captures` name the old base, and `closeout.md` step 5 already says to recapture when the base moves.

## Evidence

The new tests in `skills/dispatch/scripts/test_closeout.py` use throwaway repos. The gate moves `origin`'s branch with `update-ref` while it runs. All tests were red before the change, except the design one, which records today's behaviour. All are green after it:
- `test_publish_merges_a_base_moved_during_gates_and_reruns_them_once`: the gates run twice. Pushed head is a merge whose second parent is the moved tip. `gates.json` has `tip` set to the pushed head and `base` set to the moved tip, and no `tested` field. One `gh pr create`, and no `sync and recapture` in the output.
- `test_publish_reruns_a_reused_gate_pass_when_the_base_moves`: work-branch repo. A `closeout.py gate` pass is reused. A `post-merge` hook moves `work` after publish's first merge. The rerun runs the gate in full and the record names the pushed head.
- `test_publish_stops_when_the_moved_base_conflicts`: `failed at merge_moved_base main: base moved; sync and recapture`, with git's `CONFLICT` output. No push, no MERGE_HEAD, clean tree, and the gate pass stays at the gated head.
- `test_publish_stops_when_the_base_moves_again_during_the_rerun`: the gates run twice, then `failed at push feat/demo: base moved; sync and recapture`. No push and no PR.
- `test_design_publish_still_stops_on_a_moved_base`: a marked build stops at push with today's message after a single gate run.
- `FactoryStageTest.test_moved_base_retry_logs_publish_once`: the stage log is still `build→review, review→publish, publish→merge-approval`.

Verify skills (run before each commit):
- `verify-merge-approval/check.py`: `check: no rule breaks`. `mutants.py` reports 1 MISSED (`the guard no longer needs approved true and reason owner_approved`: expected text not found in the installed `merge-approval.py`). The same MISSED appears with my change stashed, so it is old drift in the dotfiles hook. See discovered work.
- `verify-factory-stage-log/check.py`: `check: no rule breaks` (NoFaults 282 states, OneFault 1402 states). `mutants.py` exits 0 with no MISSED.

## Review (diff against ae5a2f2, this session, no subagents)

Standards
- Fixed (Important): a merge that failed for a reason other than a conflict, such as a commit-msg hook, reported only the bare message. The stop now includes git's stdout and stderr, and the conflict test asserts that.
- No other findings. The retry is plain data (a plan splice plus one flag), with no new abstraction. Python 3.9 passes.

Spec (sk-ujc and the brief's decisions)
- Merge then one full rerun: met. Conflict stops with today's message: met. A second move stops: met. Gate record names the pushed head: met, and tested. The merge guard and Approve rule are untouched; both verify checks pass.
- The ticket's "rerun only what the merge invalidates" was overridden by the brief's decision to always do a full rerun.

Risk (persistence, concurrency)
- `gates.json`: the rerun goes through the existing `gates()` path, which unlinks the record before running and writes it only after every gate passes. An interrupt between the merge and the gates leaves a record whose `tip` is the old head, and `gate_record` rejects it at the new head. A record never names a head that was not gated.
- Locks: `merge_moved_base` runs under the checkout phase still held from `push`. `gates` releases it as before, and `push` takes it again and checks the base again.
- Open (minor, not fixed): the post-retry message tells the coordinator to "sync and recapture", which for unmarked builds means sync and run publish again. This is the decided wording.

## Remaining work / discovered (for the coordinator to file)

1. `verify-merge-approval/mutants.py` MISSED: the mutant's `old` text no longer matches the installed `~/.claude/hooks/merge-approval.py`. This predates this branch.
2. Friction: in this worktree, `git commit` twice failed straight after `git add`. Once it reported "no changes added", once `index.lock: File exists`. Retrying the same plain command worked both times. Some other process seems to take the worktree index lock around the commit, possibly the pi guard or a status poller. It was not investigated.
3. Expect a merge with sk-4ue (publish base handling). `git merge-tree` against the current origin main `a11e6c2`, which includes sk-98x, is clean.

## Commits

- `8732d4b` fix(sk-ujc): publish merges a base moved during its gates and reruns them once
- `e37a38e` docs(sk-ujc): note the moved-base rerun in the stage-log model's PublishPost

## Final gates

Passing HEAD `e37a38e8d8f47f3b248b20b84602d42f07b4a446`, recorded in `builds/sk-ujc/gates.json`, all exit 0. Command run:

```
(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-ujc --gate-timeout 3000 \
  --gate 'python3 .claude/skills/verify-merge-approval/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 scripts/check.py' \
  --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts')
```
Output: `check_gate sk-ujc: ok` / `gates fix/sk-ujc-publish-retry: ok`. The Python 3 suite ran 722 tests, OK.

No terminals or child sessions were started.
