# sk-0va — repeat records publication

Commit `eb09b016cf1f8a96e392a96b156b631847c2451a` on `fix/sk-0va-records-again`. No push or PR. Only `skills/dispatch/scripts/{closeout.py,test_closeout.py}` changed.

`records` now checks local and origin branches in order. It advances to `-2`, `-3`, etc. only after a same-repo PR merged into the selected base and every existing tip is an ancestor of the fetched base. Otherwise it names the branch and refuses before creating a worktree. Numbering preserves prior branches, including intentionally retained remote copies.

## Evidence

Scratch Git repos, real CLI, fake gh. Red: five repeat-run tests failed on the original implementation. A merged local branch gave `inspect existing branch chore/x-1-records`; remote-only open, closed and wrong-base branches were reused. The numbered unmerged-tip scenario initially stopped at the first branch. A sixth test showed a same-name fork PR could pass the initial fix. Green: all 11 records tests passed, including repeated publication on work rather than main, preservation of local and origin tips, and refusal when only the remote numbered tip was unmerged.

## Standards

Ready. No findings. Branch selection stays in the existing records preflight; no changes to shared push, publish or retire. Python 3.9 verified.

## Spec

Ready. No missing criteria against sk-0va and the brief. Verified the selected work base, numbered successors and named refusals. No branch deletion.

## Risk

Fixed: a fork PR could be mistaken for proof of merge; `records_branch` now requires `isCrossRepository` false. No open findings. The repeat-run CLI test compares both prior refs before and after each publication and checks each successor's parent. Declined to judge concurrent writers after preflight (existing single-writer workflow). No live GitHub publication attempted.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 267 tests in 119.721s, OK.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 267 tests in 114.126s, OK.
- Same Python 3.9 command with `-s scripts`: Ran 5 tests in 0.222s, OK.
- `git diff 77e3ec486f0461efccde83e93416ef52a3081d03...HEAD --check`: clean. Main checkout `docket check`: valid, 0 errors, 28 legacy skipped.

Remaining: coordinator publication and ticket closure. No child terminals started. Pre-existing untracked `.pi/` untouched.
