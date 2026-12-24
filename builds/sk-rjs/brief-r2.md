# Brief: sk-rjs

## This build
- Ticket: sk-rjs
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/rjs-scores on feat/sk-rjs-scores
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): rjs-scores
- Base: 7743fb0fc7b54e3673247f5bd0f3389e5c830a4c
- Report: ~/dev/utils/skills/builds/sk-rjs/report-r2.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The factory declares how builds are scored (Open Factory Spec scorers and a benchmark). Each closed build's loop record carries its scores, and a small report compares them by harness and model over recent builds, so a model or harness switch is judged on evidence.


## This round
Your PR conflicts with main. Today's merges (PRs 241–245, 248, 251, 252, 254, 258, 259, 262, 264, 265 and 267) changed the same code. Merge `origin/main` into your branch with `git merge origin/main` in the worktree. The coordinator has already fetched it, so don't fetch.

Resolve every conflict so that both sides' behaviour survives. Each side's intent is in its merged PR on GitHub (`gh pr view <n> --repo rpmessner/skills`) and in `builds/<ticket>/report.md` in the main checkout. Where the two sides genuinely contradict, keep main's behaviour, adapt yours on top of it, and say so in the report. Don't drop a test from either side.

Then:
- Commit the merge as its own commit.
- Rerun every gate in your brief's **Done when**, in order, and record them with `closeout.py gate`.
- Write the round report to the path below. List each conflicted file and how you resolved it.

Running siblings are resolving the same kind of conflict: sk-sj4, sk-0kq.8, sk-rjs, sk-cez, sk-uxy, sk-e7g and sk-tyn. Don't wait for them.

## Read first
- `docket show sk-rjs` in the main checkout, and `notes/2026-12-19-research-agent-stack-landscape.md` item 3.
- The Open Factory Spec's scorers and benchmarks: `docs/specs/factory.md` and `docs/specs/foreman-fork/open-factory-spec.md` (what OFS v0.1 says about them), and the JSON Schemas the factory check uses (`scripts/check_factory_schema.py`).
- `factory/factory.yaml`, `scripts/check_factory.py`, `skills/dispatch/scripts/loop_record.py` (stage log, `Fix rounds`, `Model`, `Harness`, Switch lines) and `closeout.py retire`.
- `docs/specs/factory-runner.md` where it plans scores or `agent` lines (decision 37's token measurement), so names line up.


## Tickets
sk-rjs

## Skills
`tdd`. Seams:
- The factory check passes with the declared scorers, and fails on a scorer whose source isn't one the code knows.
- `retire` writes a `- Scores:` line (JSON) to the loop record with each declared score.
- The report over fixture loop records groups scores by harness and model and prints a table.


## Decisions already made
Start with scores the stage log and loop record already support:
- `first_pass_clean`: no fix round before publish.
- `fix_rounds`.
- `minutes_to_publish`: the first `build` stage entry to `publish`.
- `model_switches`: the count of Switch/Fallback model lines.

Cost is left out until token lines exist (runner spec decision 37); list it as declared-but-unsourced only if the schema allows that, otherwise leave it out and say so.

- The report is `skills/dispatch/scripts/scores.py [--last N]`, read-only over `builds/*/loop.md`.
- Use OFS field names where the spec defines them; put anything house-specific under `x-house`.


## Scope and boundaries
Allowed: `factory/factory.yaml` (scorers, benchmark, new keys), `scripts/check_factory*.py` and tests, `loop_record.py`, `closeout.py retire` (the scores line only), the new `scores.py` and its test, and one line in `skills/dispatch/closeout.md`.

Off limits:
- Model choice rules, the stage graph, docket.
- Running siblings: sk-czw and sk-mar (closeout.py approved, tip-merge, gates: keep to retire), sk-uht (factory.yaml approval gates, check_factory.py), sk-lnd. Expect merges in `factory.yaml`, `check_factory.py` and `closeout.py`; use new keys and new functions.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The tests above pass. `scores.py --last 20` runs on this repo's real builds; paste its output.
- Gates:
  - `python3 scripts/check.py`
  - `python3 -m unittest discover -s scripts`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  - `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-rjs --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/rjs-scores. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
