# Brief: sk-xr6.7

## This build
- Ticket: sk-xr6.7
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/xr67-runner-spec on docs/sk-xr6.7-runner-spec
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): xr67-runner-spec
- Base: 7cd1a9cb26ffa07890d5375e8704c8c207ba8095
- Report: ~/dev/utils/skills/builds/sk-xr6.7/report-r2.md
- Test-session model: anthropic/claude-opus-5-5

## Goal
A draft phase-2 spec, ready for the owner to approve: `docs/specs/factory-runner.md` with its design pack `docs/specs/factory-runner.design.md`, written from the owner's ten interview answers recorded on sk-xr6.7. No code, no tickets.


## This round
The owner answered all six Decisions for the owner. Fold each into the spec as a numbered decision marked as the owner's, with its question ID, and remove the **Decisions for the owner** section (leave a one-line pointer saying all were answered). Update anything in the spec, the acceptance checks and the design pack that depends on them.

- D1, sk-q-c404f9d27eae12d2: **A.** Finish in-flight builds on the compiled machine, start no new ones, print one line, and select nothing until a runner with the new pin runs.
- D2, sk-q-46302318f74f1c8b: **A.** `x-house.runner: watch | drive` in the repo's `.factory/imports/house.yaml`, changed by a PR the owner approves; the runner rereads it every poll.
- D3, sk-q-8720a367463d706a: **B.** Phase 2 is done over the repos that aren't parked; form-engine's first runner build becomes its own ticket for when it returns. Update the done bar (Q10 #10) to say so.
- D4, sk-q-b2c2b95c77fbcfac: **A.** The reviewer starts on pi with a strong model at high reasoning, on the metered API; measure tokens per review from the `agent` lines before revisiting.
- D5, sk-q-849f577131bcf441: **A.** A docket Inbox message (`docket message`) plus a line in the runner terminal.
- D6, sk-q-a63ce45e1b0f6714: **A.** Onboard the foreman repo to docket with its own prefix and coordinator, epic linked from sk-xr6. Onboarding needs the owner's approval in that repo's main checkout; say so in the rollout order, before the first runner build ticket (which sk-k6c still blocks).

Then rerun the gate and record it with `closeout.py gate`. If any answer changes a state machine in the pack, rerun TLC for it and update the appendix.

## Read first
- `~/dev/utils/skills/CLAUDE.md`; `docket show sk-xr6.7` (every note: Q1 to Q10 with question IDs, the foreman-survey picks, the issue-chat findings, and the closing note with the tally evidence and gaps) and `docket show sk-xr6` in the main checkout.
- The answered questions themselves: `docket question show <id> --json` for sk-q-1011c4bf1c7618f3, sk-q-bbe08f5f873470ae, sk-q-d8edc104eaf1b61a, sk-q-e55b6ddc56b7aebf, sk-q-51b74b26feda4dd8, sk-q-4895ab736a4a6bf1, sk-q-1c2e20a9e9e018e6, sk-q-f4d219a1113ec930, sk-q-76e3201836b4008a, sk-q-64efa2104e0b3e09 (Q10 lists eleven defaults the owner accepted), and sk-q-7e3bedf127a31a55 (foreman survey picks).
- `docs/specs/factory.md` and `docs/specs/factory.design.md` (the phase-1 spec this extends), `factory/factory.yaml`, `factory/workers/`.
- `~/dev/utils/docket/notes/2026-12-19-research-foreman-feature-survey.md` (read only), items 3, 4 and 9 and the closing lessons.
- `notes/2026-12-19-research-orchestration-efficiency.md`: efficiency options for the runner layer, adopt, trial or skip each.
- `skills/dispatch/SKILL.md`, `closeout.md` and `launch.md`: the steps the runner takes over.
- The `tight-spec`, `design-pack` and `principles` skills (`state-machine-skeleton`).


## Tickets
sk-xr6.7

## Skills
No code. `tight-spec` for decisions plus acceptance checks, `design-pack` for the views: data (stage log, verdict and hold records), state (the runner's per-build machine generated from factory.yaml), flow (runner, agents, docket, Herdr, owner gates). `verify-before-claiming` before reporting. `code-review` Standards then Spec on your diff, in this session.


## Decisions already made
- Every owner answer on sk-xr6.7 is decided. Mark each in the spec as (owner) with its question ID. Mark your own choices (agent call).
- Use the tally evidence and gaps from the closing note as the spec's evidence section: 0 event rows in 275, review time not measured, 42 starts vs 24 ends unsorted, try-it never taken.
- Left to you, as the interview said: the Mix project's folder name, the set and names of new worker files, the verdict and hold record shapes, and how the runner learns of docket events (notices or polling). Decide each with a reason, or list it under Decisions for the owner if it's a real product choice.
- Where the runner lives (owner, sk-q-6ecfcbdaf8207800, superseding Q7's skills folder): in the rpmessner/foreman GitHub repo, written from scratch. No legacy foreman code, except Foreman.Fsm and small helpers if they help; don't spend time reading the foreman codebase. The skills gate doesn't run its tests; the spec says how the runner's own gate and the skills factory check meet. Retiring old foreman (sk-k6c) is separate work.
- The foreman fork's factory spec, design pack and Herdr comparison are in skills now (sk-u5k, PR 228): `docs/specs/foreman-fork/open-factory-spec.md` (decisions 10 to 15), `open-factory-spec.design.md`, `herdr-comparison.md`. Read them and use what applies; they're a record from the old foreman, not decisions for this runner. The TLA+ model files were never committed, so there is no model to reuse. Don't fetch the fork.
- You can't ask the owner. Put each open decision under **Decisions for the owner** with options and a recommendation; the coordinator files them as docket questions.


## Scope and boundaries
Allowed: `docs/specs/factory-runner.md`, `docs/specs/factory-runner.design.md`.

Off limits:
- `skills/`, `factory/`, `pi/`, `catalog.toml`, any code, installs and ticket changes.
- Running siblings: sk-4ue and sk-98x (`skills/dispatch/scripts/`), sk-i4k.6 (`evals/code-review/`, `research/skillopt.md`).
- Keep the owner's name, email, work project names and private repo names out. The repo is public.


## Browser checks
None.


## Design
None: nothing a user sees changes.

## Done when
- The spec covers every owner answer Q1 to Q10 and the survey picks, states the evidence and its gaps, has acceptance checks for the watch, skills and other-repo phases, and lists Decisions for the owner. The pack has data, state and flow views.
- Gates:
  - `python3 scripts/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.7 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/xr67-runner-spec. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
