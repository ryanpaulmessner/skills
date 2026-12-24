# Brief: sk-xr6.75

## This build
- Ticket: sk-xr6.75
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-xr6.75-merge-subject on fix/sk-xr6.75-merge-subject
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.75-merge-subject
- Base: 4ab2ad2f613cb61d29cd84bf83f20599a81c0fa2
- Report: ~/dev/utils/skills/builds/sk-xr6.75/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`closeout.py` merges with an explicit conventional subject everywhere, so repos whose `commit-msg` hook enforces conventional commits (dotfiles runs `cog verify` through lefthook) no longer refuse the merge. On 2026-12-22, dotfiles PR 154 (dot-1d0): `tip-merge` committed Git's default `Merge commit '<sha>' into HEAD`, the hook refused it, and `tip-merge` sent the build a fix round although the merged tree passed both gates.


## Read first
- `docket show sk-xr6.75` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `merge_moved_base` (~785, the subject publish already uses: `chore(<ticket>): merge <base> into <branch>`), `gate_tip_merge` (~2470), `tip_merge_round` and `TipMergeFailure`, `regate` (~2521), `trial_merge` (~2578) and `queue`, `trial_tree`.
- `review_covers_start` (~1095): since PR 320 publish accepts a reviewed head followed only by merges whose subject is exactly `chore(<ticket>): merge <base> into <branch>`.
- `skills/dispatch/closeout.md` → Base moved while the PR is open.


## Tickets
sk-xr6.75

## Skills
- Use `tdd` at the CLI seam: real Git fixtures in `test_closeout.py` with fake docket, gh and hc as existing tip-merge, regate and queue tests do.
- First test red: the fixture installs a `commit-msg` hook (in the fixture repo's hooks dir) that rejects any message not matching `^[a-z]+\([^)]+\): `; `tip-merge` succeeds and the merge commit's subject is `chore(<ticket>): merge <base> into <branch>`. Today it fails with `git merge failed` and sends a fix round.


## Decisions already made
- `gate_tip_merge`, `regate` and `trial_merge` all pass `-m` with a conventional subject. Use `merge_moved_base`'s subject for the branch-side merges (`tip-merge`, `regate`) so `review_covers_start` keeps covering a tip-merged head; for the queue's trial merge of a PR head into the base use `chore(<ticket>): trial merge <head short> into <base>`.
- Put the subject in one helper used by all sites rather than three string literals.
- When `git merge` fails with no `MERGE_HEAD` and no conflict (the commit itself was refused, for example by a hook), report it as `merge commit refused by a hook` with the hook's output and do not send a fix round. A real conflict still sends the fix round as today.
- Never pass `--no-verify`: the repo's hooks still run.


## Scope and boundaries
- **Allowed:** `closeout.py` (the three merge sites, the failure classification in `gate_tip_merge`/`tip_merge_round`), `test_closeout.py`, `closeout.md` → Base moved while the PR is open (one sentence on hook refusals).
- **Off limits:** `merge_moved_base`'s behaviour, the publish review guard, `launch.py`, docket.
- **Sibling work:** open PRs and queued publishes touch `closeout.py` retire (sk-xr6.35, sk-xr6.71, sk-xr6.30), the research edge (sk-xr6.21) and the gate supervisor (sk-xr6.72, in a fix round now). Keep your diff to the merge sites.
- **Load:** desktop load has been around 30. Run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`) and wait on it; one full suite at a time; focused tests with `nice -n 19`.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- Tests: with the strict hook, `tip-merge`, `regate` and `queue --gate` succeed with the subjects above; with a hook that rejects every message, `tip-merge` reports the hook refusal and sends no fix round; a real conflict still sends the fix round; a tip-merged head still publishes without a new review (`review_covers_start`).
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.75 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-xr6.75-merge-subject. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
