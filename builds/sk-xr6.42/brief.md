# Brief: sk-xr6.42

## This build
- Ticket: sk-xr6.42
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/sk-xr6.42-approved-pull-row on fix/sk-xr6.42-approved-pull-row
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-xr6.42-approved-pull-row
- Base: feb7effbe938b9d728ebf6ef6da21c8ce18900d8
- Report: ~/dev/utils/skills/builds/sk-xr6.42/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
Whichever form of `closeout.py approved` the coordinator runs for a build's pull request, the build's loop records the approval at the PR head. Today `approved --pull <url>` checks docket's Approve and prints the pinned merge, but writes no `merge-approval -> integrate` stage row and no typed-verdict receipt; only `approved <ticket>` does. On 2026-12-20 six builds were merged that way: retire wrote a catch-up row with no head, and foreman's watcher, with no approved head, disagreed.


## Read first
- `docket show sk-xr6.42` in the main checkout.
- `AGENTS.md` in the worktree.
- `skills/dispatch/scripts/closeout.py`: `approved` and its helpers (`pull_target` near line 1149, `build_pull` near line 1243, `require_approval`, and where the ticket form logs the stage row and receipt, around lines 1276-1330).
- `skills/dispatch/closeout.md` step 6: which form of `approved` is named for solo builds, records-only pulls, hand-over and queue.
- `.claude/skills/verify-merge-approval/SKILL.md`: the pinned approval contract you must keep.


## Tickets
sk-xr6.42

## Skills
- Use `tdd` at the CLI seam: real git, fake `gh` and fake docket, as the existing `approved` tests in `test_closeout.py` do.
- First test red: `approved --pull <url>` on the open PR of a recorded build (its branch matches a `builds/<ticket>/loop.md` in this checkout) must leave the approval stage row with `URL at head` evidence, the same row the ticket form writes.
- Use the repo skill `verify-merge-approval` before committing, and `verify-factory-stage-log` since the stage log's writers change.


## Decisions already made
- Preferred: when the URL is a recorded build's PR, `--pull` resolves the ticket and takes the same code path as `approved <ticket>`, so one path writes the row and the receipt. If that cannot be done without changing `require_approval` or the merge guard, refuse instead with the exact `closeout.py approved <ticket>` command. Say in the report which you chose and why.
- `--pull` is unchanged for a PR with no build record (records-only pulls that `queue` and `hand-over` skip).
- `require_approval` and the merge guard are not changed.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/closeout.py` (`approved` and its direct helpers), its tests, and the lines of `skills/dispatch/closeout.md` step 6 that say which form to run when.
- **Off limits:** `require_approval`, the merge guard hook in dotfiles, docket, `launch.py`.
- **Sibling builds** also touch `closeout.py` and are waiting to publish: sk-xr6.35 (retire --spec-epic), sk-xr6.38 (pull pin on the publish row), sk-xr6.40 (gate supervisor), sk-77o (push lock wait), sk-xr6.27 (documents error). Keep your diff inside `approved` so the merges stay trivial. sk-xr6.41 runs beside you in `launch.py`.
- **Known red on the base:** two tests fail on main today and are fixed by sk-xr6.43's open pull request, which you cannot fetch: `test_go_after_pick_names_the_retire_command_then_launches` and `test_retire_keeps_a_live_answered_design_round` in `test_closeout.py`. Do not fix or touch them. If they are the only failures, say so in the report with the exact output; `closeout.py gate` will refuse to write a receipt, and the coordinator reruns the gates after the fix merges.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- A CLI test with real git and fake gh and docket shows `approved --pull` on a recorded build's PR yields the approval stage row with `URL at head` evidence (or the refusal naming the ticket command), and `--pull` on a PR without a build is unchanged.
- These gates pass, apart from the two known base failures named above:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-merge-approval/check.py`
  - `python3 .claude/skills/verify-merge-approval/mutants.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/mutants.py`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.42 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/sk-xr6.42-approved-pull-row. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
