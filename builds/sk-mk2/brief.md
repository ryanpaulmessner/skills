# Brief: sk-mk2

## This build
- Ticket: sk-mk2
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/mk2-hc-wait on fix/sk-mk2-hc-wait
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): mk2-hc-wait
- Base: 82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b
- Report: ~/dev/utils/skills/builds/sk-mk2/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
`hc-contract.py` gives the same result on every run, so that a failure means a real break in the hc contract. It must not fail on timing in the wait check.


## Read first
- `docket show sk-mk2` in the main checkout.
- `skills/dispatch/scripts/hc-contract.py`: `check()` and its wait step.
- `hc --skill`, `hc wait --help` and `hc --version`. Probe the wait reasons in this version of hc using a throwaway terminal (`hc run` a shell) and record what it prints when output arrives, when the status changes and when it times out. Clean up every terminal you start.


## Tickets
sk-mk2

## Skills
- Use `diagnosing-bugs`. Reproduce the flake first: run `hc-contract.py` in a loop until it fails, and print the reply hc gave.
- Then make the wait deterministic. For example, wait for the reply line to appear, then assert a timeout on a terminal that has gone quiet.
- Change the failure message so it prints hc's actual reply.
- If `hc-contract.py` has a test, extend it with a test for the failure message.


## Decisions already made
Dotfiles' doctor wiring (dot-92g) stays out of this build.


## Scope and boundaries
- **Allowed:** `skills/dispatch/scripts/hc-contract.py` and any test of it.
- **Off limits:** dotfiles and hc itself. If hc's wait behaviour looks wrong, write it up in the report, and the coordinator will route it.
- **Running siblings:** sk-xr6.21, sk-xr6.25, sk-yrv and sk-6us. None of them touch this file.
- **Main's broken tests:** main fails two tests until PR 269 (sk-xr6.24) merges. Cherry-pick 81919a6 (local branch `fix/sk-xr6.24-main-tests`) as its own commit before you record gates.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- 50 consecutive runs of `python3 skills/dispatch/scripts/hc-contract.py` pass. Record the count in the report.
- A deliberately broken wait (one aimed at a finished terminal) fails and names hc's reply.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 skills/dispatch/scripts/hc-contract.py`
  - `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-mk2 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/mk2-hc-wait. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
