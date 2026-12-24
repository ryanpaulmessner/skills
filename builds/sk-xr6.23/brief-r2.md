# Brief: sk-xr6.23

## This build
- Ticket: sk-xr6.23
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/xr6-23-merge-order on feat/sk-xr6.23-merge-order
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr6-23-merge-order
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-xr6.23/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When several open PRs change the same dispatch scripts, the coordinator resolves each conflict once, not once per merge, and the owner approves each PR once. The ticket body offers three options: publish order, merge train, or a shared integration branch. Pick one and justify it with a drill.


## This round
Owner decision on docket question sk-q-d5881c54732cc7b1: **regate before merge only; keep publishing in parallel.** Rework the guidance to that, and bring the branch up to date with main.

- Remove the **Publish order** rule (holding a shared-path build until an earlier PR merges or closes) from `closeout.md` step 6 and the Sent back entry, and remove the `launch.md` **Run in parallel** pointer to it. Parallel publishing stays as `SKILL.md`'s **Run in parallel** says today.
- Keep the regate rule: before `approved`, if the current remote base differs from the `gates.json` base or is unknown, run `closeout.py regate <ticket>`, even when Git would merge cleanly; repeat if the base moves again before merge. Fit it to main's current `approved`/merge text.
- Keep the PR #269 cherry-pick (`93e84c8`) only if its fixture fixes are still needed on current main; if main already has them, drop it and say so.
- Merge local main (39de35c or later) first; `closeout.md` conflicts. Keep everything main added.
- Re-run the guidance pressure test only for the regate rule (five fresh sessions after), and update the report: what changed this round, the new pressure-test result, and that the publish-order replay is now background, not the rule.


## Read first
- `docket show sk-xr6.23` in the main checkout.
- `skills/dispatch/launch.md` 'Run in parallel'.
- `skills/dispatch/closeout.md` step 6 and Sent back.
- `skills/dispatch/scripts/go-state.py`, and `closeout.py`'s `publish` and `approved`.
- Today's evidence: `gh pr list --repo rpmessner/skills --state all --limit 40 --json number,title,files,mergedAt` (read-only). There are about 30 PRs between 241 and 269, and the docket send-backs show which conflicted.
- sk-xr6.24 (PR 269) is today's other cost: separate gates passing, then failing once merged together. Say whether your rule also catches that.


## Tickets
sk-xr6.23

## Skills
`writing-for-agents` for the guidance lines. Write a drill: a script or test fixture that replays today's PR set (files per PR, approval order) under today's rule and under yours, and counts conflict resolutions. Put any helper you add to `go-state.py` or `closeout.py` behind a CLI test.


## Decisions already made
- Docket's approval rules stay as they are. Approve is still needed after any conflict resolution; `approval_carried` already covers clean base merges.
- The guidance is two or three lines.


## Scope and boundaries
- **Allowed:** `skills/dispatch/launch.md`, `skills/dispatch/closeout.md`, and a small helper in `go-state.py` or `closeout.py` with its test if the rule needs one. Put the drill under `skills/dispatch/scripts/` as a test, or under `builds/sk-xr6.23/` as evidence.
- **Off limits:** docket.
- **Siblings running:** sk-c5p (t3ty), sk-xr6.22 (t3sc) and sk-xr6.21 (t3vb), plus several publishing PRs that touch `closeout.md` and `closeout.py`. Expect small conflicts; the coordinator resolves them at publish.
- **Main's broken tests:** main fails two tests until PR 269 (sk-xr6.24) merges: `test_model_fallback…without_x_house_models_block` and `test_closeout…declared_scores_from_the_first_publish`. Before you record gates, cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The merge is committed, the worktree is clean, and these gates pass on the final head, recorded with `closeout.py gate` in its own Herdr terminal:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.23 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr6-23-merge-order. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
