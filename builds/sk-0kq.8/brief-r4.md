# Brief: sk-0kq.8

## This build
- Ticket: sk-0kq.8
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/0kq8-credit-resume on fix/sk-0kq.8-credit-resume
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): 0kq8-credit-resume
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-0kq.8/report-r4.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When credits run out, dispatch moves builds to the fallback with no hand steps:
- `launch.py resume` skips a recorded model that's marked limited, the way `restart` does.
- `launch.py fallback` accepts a pi build that has already stopped on a limit or credit error.


## This round
Merge main (now f35b1cf or later; fetch is not available, so use the cached origin/main) into your branch. Main now has sk-e7g (PR 261, "start honours a recorded switch and skips limited models"). It conflicts with your work in two places. The coordinator tried the merge and then aborted it, so your worktree is clean.

1. **`skills/dispatch/scripts/launch.py`, the resume path (around line 2055).**
   - You moved the session relaunch into `resume_session(...)`, and pick a target only when the recorded model is in `fallback.limits()`.
   - sk-e7g kept the relaunch inline, and changed three things:
     - picks the target with its new `available_model(ticket, recorded, prefer=prefer, harness=harness)`;
     - after `record_terminal`, writes `note(record, 'Fallback', switched)` and `note(record, 'Fallback model', model_name)`;
     - calls `factory_event(ticket, 'fallback', reason='recorded model is limited', evidence=switched)` once the resume is confirmed.

   Keep your `resume_session` structure. Use `available_model` for the choice, and keep sk-e7g's notes and its fallback event. Don't record them twice when your fallback path also records a switch.
2. **`skills/dispatch/models.md`, the "Usage limit in a running build" bullet.** Keep both sides' additions: your stopped-Pi bullet, and main's wording.

Run every test from both sides. Then commit the merge as its own commit, `chore(sk-0kq.8): merge main into fix/sk-0kq.8-credit-resume`, plus a fix commit if one is needed.

Record the gates with `closeout.py gate`, run in its own Herdr terminal (`hc run --bg`) and waited on there:
- `python3 scripts/check.py`
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Then report.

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
