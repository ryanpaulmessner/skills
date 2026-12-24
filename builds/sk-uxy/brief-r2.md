# Brief: sk-uxy

## This build
- Ticket: sk-uxy
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/uxy-model-try-it on fix/sk-uxy-model-try-it
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): uxy-model-try-it
- Base: 178f10dbea0a016088b58b4fd1da929d0f98ab14
- Report: ~/dev/utils/skills/builds/sk-uxy/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The stage-log model checker covers the try-it stage, and fix rounds sent while a build sits in try-it, like every other stage.


## This round
Your PR conflicts with main. Today's merges (PRs 241–245, 248, 251, 252, 254, 258, 259, 262, 264, 265 and 267) changed the same code. Merge `origin/main` into your branch with `git merge origin/main` in the worktree. The coordinator has already fetched it, so don't fetch.

Resolve every conflict so that both sides' behaviour survives. Each side's intent is in its merged PR on GitHub (`gh pr view <n> --repo rpmessner/skills`) and in `builds/<ticket>/report.md` in the main checkout. Where the two sides genuinely contradict, keep main's behaviour, adapt yours on top of it, and say so in the report. Don't drop a test from either side.

Then:
- Commit the merge as its own commit.
- Rerun every gate in your brief's **Done when**, in order, and record them with `closeout.py gate`.
- Write the round report to the path below. List each conflicted file and how you resolved it.

Running siblings are resolving the same kind of conflict: sk-sj4, sk-0kq.8, sk-rjs, sk-cez, sk-uxy, sk-e7g and sk-tyn. Don't wait for them.

## Read first
- `docket show sk-uxy` in the main checkout.
- `.claude/skills/verify-factory-stage-log/`: `SKILL.md`, `FactoryStageLog.tla`, `tables.py` (how it renders tables from `launch.py` and `factory/factory.yaml`), `check.py`, `mutants.py` and `known-findings.txt`.
- `factory/factory.yaml`: the try-it stage and its edges.
- `skills/dispatch/scripts/launch.py`: `FACTORY_STEPS`, especially `('round', 'try-it')`, plus the publish-visible rows.


## Tickets
sk-uxy

## Skills
Mutant first: add a mutant that drops the `('round', 'try-it')` row, and show today's model misses it. Then add the try-it state and its moves to the model, and show `check.py` passes and `mutants.py` catches the new mutant along with the existing ones. Paste both runs.


## Decisions already made
- This is a model-only change. If the model finds a real break in `launch.py`, list it in `known-findings.txt` with an explanation, report it, and don't fix it here.
- Keep TLC run time reasonable: say the state counts before and after.


## Scope and boundaries
Allowed: `.claude/skills/verify-factory-stage-log/` (the model, `tables.py`, `mutants.py`, `known-findings.txt`, `SKILL.md` if its coverage list changes).

Off limits: `launch.py`, `closeout.py` and `factory.yaml`.

Running siblings that also touch the model, expect small merges:
- sk-e7g (startup fallback step)
- sk-xr6.19 (stage retry)
- sk-0kq.9 (prepare → end, publishing now)


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- `check.py` covers try-it paths, and `mutants.py` catches a dropped try-it row.
- Gates:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 .claude/skills/verify-factory-stage-log/mutants.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-uxy --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/uxy-model-try-it. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
