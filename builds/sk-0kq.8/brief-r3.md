# Brief: sk-0kq.8

## This build
- Ticket: sk-0kq.8
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/0kq8-credit-resume on fix/sk-0kq.8-credit-resume
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): 0kq8-credit-resume
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-0kq.8/report-r3.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When credits run out, dispatch moves builds to the fallback with no hand steps:
- `launch.py resume` skips a recorded model that's marked limited, the way `restart` does.
- `launch.py fallback` accepts a pi build that has already stopped on a limit or credit error.


## This round
Publish merged main (82c2f47, which includes sk-sj4's grant-only launcher, PR 249) into your branch as 613e5d1. Your fallback code no longer works with it.

1. `launch.py` near line 2145: `slot_ask(ticket, 'resume')`. sk-sj4 made `slot_ask(ticket, kind, capacity)` take a third argument. Every other caller passes `capacity`, or `read_capacity(ticket)`.
2. With that fixed (the coordinator tried it, then reverted to keep your worktree clean), 21 `test_launch` fallback tests still fail with:

   ```text
   launch: demo-1: unreadable docket grants; wait for the [docket] Slot granted notice and rerun the same command
   ```

   The fake `docket capacity` in those tests has no `granted` list, and sk-sj4's reader requires one. The failing tests include `test_fallback_waits_for_resume_slot_before_relaunching_stopped_pi`, `…_switching_live_pi`, `…_switches_current_not_launch_model…` and `…_unconfirmed_target…`. Run `test_launch` to see them all.

Make the fallback use sk-sj4's grant reading. A resume needs an unexpired `granted` entry for the ticket and the `resume` job. Fix the fixtures so they grant explicitly, and keep the waiting cases proving that nothing is sent.

Two other failures are main's own: `test_model_fallback…without_x_house_models_block` and `test_closeout…declared_scores_from_the_first_publish`. They're fixed separately by sk-xr6.24, so ignore them. Your gates may show them until that PR merges. Name them in the report.

Commit, rerun the Done when gates with `closeout.py gate`, and report.

## Read first
- `docket show sk-0kq.8` in the main checkout: both live cases from docket's coordinator, 2026-12-19.
- `skills/dispatch/scripts/launch.py`: `resume`, `restart` (how it skips limited models), `fallback` (the "inspect stopped build" refusal).
- `model_fallback.py`: limit marks, how a limit message is recognised, `limited.json`.
- `skills/dispatch/models.md`: Fallback.


## Tickets
sk-0kq.8

## Skills
`tdd`. Seams, with a fake hc and a temporary `limited.json`:
- `resume` on a build whose recorded model is marked limited starts on the next model in the fallback order. It records the switch as a `fallback` event, and starts nothing on the limited model.
- `fallback` on a stopped pi build whose native error matches a known limit or credit message switches the model, continues the build and logs the event. This covers the Anthropic message "Your credit balance is too low to access the Anthropic API".
- `fallback` on a stopped build with any other error still refuses, with today's message.
- `restart`'s behaviour is unchanged.


## Decisions already made
- From sk-sj4 (start only on a live grant, building alongside you): when `fallback` sends a continuation to a live pi, or restarts a stopped one, it first passes the same resume grant check sk-sj4 adds (`slot_ask(ticket, 'resume')`, send only on `granted`). If sk-sj4 has merged, use its helper. Otherwise call `slot_ask` and expect a merge.
- Recognise the limit or credit error with the same matcher `model_fallback.py` already uses to mark models limited. Don't add a second list.
- For a stopped build, `fallback` restarts the session on the new model; it doesn't send to a dead terminal. Use whatever `restart` uses, and keep the worktree and branch.


## Scope and boundaries
Allowed: `launch.py` (`resume` and `fallback` paths), `model_fallback.py` (only to expose the matcher), their tests, and one or two lines in `models.md`.

Off limits:
- the fallback order and policy (sk-v2t)
- `loop_record.py` event fields (sk-xr6.13 is publishing them; use the existing `fallback` event call)

Running siblings, expect merges in `launch.py`:
- sk-xr6.13 (review-start, `round --sent-back`, fallback events)
- sk-xr6.16 (`launch.py worker`)
- sk-czw and sk-lnd


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-0kq.8 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/0kq8-credit-resume. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
