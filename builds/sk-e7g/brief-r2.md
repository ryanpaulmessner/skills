# Brief: sk-e7g

## This build
- Ticket: sk-e7g
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/e7g-start-model on fix/sk-e7g-start-model
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): e7g-start-model
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-e7g/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`launch.py start` launches a prepared build on the right model:
- the latest recorded model switch (`Switch model` lines from `loop_record.py update --model`), not the first `Model` field;
- skipping a model that's marked limited (`limited.json`), the same way `restart` and `resume` choose.

A model recovered at startup leaves the stage log at build.


## This round
Your PR conflicts with main. Today's merges (PRs 241–245, 248, 251, 252, 254, 258, 259, 262, 264, 265 and 267) changed the same code. Merge `origin/main` into your branch with `git merge origin/main` in the worktree. The coordinator has already fetched it, so don't fetch.

Resolve every conflict so that both sides' behaviour survives. Each side's intent is in its merged PR on GitHub (`gh pr view <n> --repo rpmessner/skills`) and in `builds/<ticket>/report.md` in the main checkout. Where the two sides genuinely contradict, keep main's behaviour, adapt yours on top of it, and say so in the report. Don't drop a test from either side.

Then:
- Commit the merge as its own commit.
- Rerun every gate in your brief's **Done when**, in order, and record them with `closeout.py gate`.
- Write the round report to the path below. List each conflicted file and how you resolved it.

Running siblings are resolving the same kind of conflict: sk-sj4, sk-0kq.8, sk-rjs, sk-cez, sk-uxy, sk-e7g and sk-tyn. Don't wait for them.

## Read first
- `docket show sk-e7g` in the main checkout, both cases: sk-vk9 started on Haiku despite a switch to Opus, and sk-rjs started on a limited Sonnet.
- `skills/dispatch/scripts/launch.py`: `start`, `recorded_spec`, how `restart` and `resume` pick a model and skip limited ones (sk-0kq.8, PR 250, in review: read it on `fix/sk-0kq.8-credit-resume` if it isn't merged), and `fallback` at the prepare stage.
- `loop_record.py`: `fields`, `apply_restarts`, Switch lines.
- `model_fallback.py`.


## Tickets
sk-e7g

## Skills
`tdd`, with a fake hc and a temporary `limited.json`:
- Prepare on Haiku, record a Switch model to Opus, start: pi's argv carries Opus.
- Prepare on Sonnet, with Sonnet marked limited, start: it starts on the next model in the fallback order, logs a `fallback` event, and doesn't launch Sonnet.
- `fallback` used on a build that failed at startup, with the stage still at prepare, leaves the stage log at build. It logs prepare → build once, or start logs build only after a confirmed launch. The coordinator logged that by hand for sk-rjs.
- Live in-place switches and `restart` are unchanged.


## Decisions already made
- Use one model-choice helper for start, restart and resume. If sk-0kq.8 already added one, use it after merging. This counts as a proven shared pattern, since all three choose a model from the same record and the same limits.


## Scope and boundaries
Allowed: `launch.py` (start's model choice and the stage after a startup fallback), `loop_record.py` only if `fields` needs a latest-switch accessor, tests, and one line in `models.md`.

Off limits: the fallback order (sk-v2t), and limit marks.

Running siblings, expect merges in `launch.py`:
- sk-cez (paths), sk-s7s (build env), sk-qpu, sk-rjs, sk-2vn
- PRs 249 (sk-sj4) and 250 (sk-0kq.8) in review


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The tests above pass.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-e7g --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/e7g-start-model. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
