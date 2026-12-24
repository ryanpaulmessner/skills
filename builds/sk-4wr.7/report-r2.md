# sk-4wr.7 — round 2

`5c239a7f432ba553aa9f64d2c08487028612243a` on `feat/sk-4wr.7-closeout-scripts` follows `73d496e` and `ac22813`. Reviewed the combined diff against `3cf1a5554677fbb079008be4f261988574206150` in this session.

When only the base moves, `approved` now directs the coordinator to `closeout.py regate <ticket>`. It checks the open PR against origin, merges the fetched base into the unchanged head in a temporary detached worktree, and replays recorded commands or the supplied `--gate` list. Success records base, unchanged tip, trial tree ID and results. Run `approved` again to get the pinned command. Step 6 of `skills/dispatch/closeout.md` documents the flow.

## Standards

Fixed Important: older PRs no longer need a new publish just because `gates.json` is absent. The refusal names `regate <ticket> --gate '<command>'`; supplying all checks creates the receipt. Extended PLANS with check_regate → regate and shared publish’s gate runner. No owner_ask changes. No open findings.

## Spec

Fixed Important: a moved base no longer costs another Approve. A scratch publish followed by a base change, refusal, successful trial and approval printed the original pinned head. The test read both changes from the saved tree ID and checked the remote branch and local worktree list were unchanged. A changed head still requires publication even with explicit replacement gates. Conflict and failed-command tests verify the publish-again instruction. The trial removes the old record before starting so even a failed rerun at the same base cannot leave a green receipt. Failed gates retain their numbered log. No open findings.

## Risk

Fixed: a failing post-checkout hook left a registered worktree after `git worktree add` exited nonzero. Reproduced with a scratch Git hook; moved add inside the cleanup guard. Level 4 evidence: scratch tests compare `git worktree list --porcelain` before and after success, checkout failure, conflict, and a failed command that dirties the tree. Forced removal targets only the trial under the newly created private temporary directory. No open Critical or Important findings. Tests use fake forge and approval responses; live GitHub, actual merges and deployments are outside the brief. As before, the coordinator supplies the complete gate list and runs the printed command alone immediately after approval verification.

## Final gate output

- `nice -n 19 python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 324 tests in 135.038s` — `OK`
- `nice -n 19 uv run --python 3.9 --no-project python scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 324 tests in 127.007s` — `OK`
- `python -I skills/dispatch/scripts/closeout.py regate --help` passed on both. Combined `git diff --check` clean. Main `docket check` valid, 0 errors, 28 legacy skipped; unrelated claimed-with-nothing-running warnings for sk-4wr.2 and sk-8jl.

No child terminals. Only pre-existing untracked `.pi/` remains. No push, PR, merge or ticket status change. Remaining work: coordinator review, publication and ticket disposition. No user-facing work.
