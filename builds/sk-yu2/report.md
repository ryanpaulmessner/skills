# sk-yu2 build report

Committed `1c236d2a12e479b46e4dc94a046fdd6530f4c235` on `feat/sk-yu2-global-coordinator`. No push or PR. The owner’s real window check remains.

`skills/dispatch/scripts/coordinator-start` now accepts `--global` without a checkout. It selects the global role, home directory, name, space and prompts but shares session recovery with repo launches. `skills/dispatch/global.md` defines the role. Dispatch points to it and orient lists the global coordinator separately.

## Evidence

- `python3 -m unittest skills.dispatch.scripts.test_coordinator_start -k global` in stages: first rejected the unknown flag rather than the argument combination, then printed `demo: started`, adopted the home repo coordinator, missed the global terminal, refused valid focus and printed the home basename in refusals and recovery. All nine new tests now pass. AST comparison against `0706fdd116690ca12b6f527c61a68db1282043be` found 25 unchanged test methods. Only the fake hc role filter changed for those tests.
- Fresh interactive read-only pi sessions, same four simulated items, no scenario commands executed. Before (`t1df t1dg t1dh t1dj t1dk`): 0/5. All proposed repo close-out, launch or hold, and `docket question new`. The scratch copy had dispatch and closeout but no launch.md, which three cited for holding. After (`t1dn t1dp t1dq t1dr t1ds`): 5/5. With global.md’s routing branches all chose only `gh pr merge 17 --merge --repo acme/ice`, gave Ryan one missing-coordinator notice with the start command, left ice-8 and the database choice alone, and passed fire #22 to t93. The scenario supplied verified approval, so this tests decisions, not live approval reads.
- Real hc with a shell waiting on input substituted for Claude at `hc run`, window focus disabled. `global: started at t1dt`, `global: already running at t1dt`, then `--global --focus --expect t999999` exited 1 with only `coordinator-start: t999999 is not a live coordinator for global`. `hc get t1dt` showed name `global`, cwd `/home/rpmessner`, `role=global-coordinator`, `herdr.space=global`, session `b47c8160-f148-49a8-a6ec-15490298b136`. Herdr reported space ID `global`, display title `~`. All 11 scratch terminals above stopped with `hc kill`, left for coordinator removal. t1dt exited 0 with no signal. No actual coordinator launched or focused.

## Standards

Ready. No findings. The role changes launch data without adding lifecycle states. The brief keeps the existing start/reuse/resume flow. Dispatch SKILL.md is 9,750 bytes.

## Spec

Ready for owner check. No findings. Reviewed the five changed paths against the brief and ticket. No new docket fields. The space ID and label match the contract. Herdr controls its display title.

## Risk

Ready. No findings. Role filters isolate normal lookups. Only repo focus retains the installed docket address exception. Level 4 check: `python3 -m unittest skills.dispatch.scripts.test_coordinator_start -k global -k expect_focuses_docket_coordinator_outside_repo` returned `Ran 10 tests ... OK`. Keep this check until docket confirms the old call is gone. Live Claude recovery, PR merges and the unreleased docket window are outside this build’s checks.

Review totals: Standards 0, Spec 0, Risk 0. No fixes pending.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 157 tests in 33.563s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28. Existing stale Go warnings for closed sk-8d0 and sk-9ro.5.
- `git diff --check 0706fdd116690ca12b6f527c61a68db1282043be...HEAD`: clean. Pre-existing untracked `.pi/` remains.

## Try it

After installation and the planned handover, run `coordinator-start --global --focus` from home. Expect `global: started at A` and a new focused Claude terminal named global, not the old unlabelled terminal. Run it again for `global: already running at A`. Substitute the printed address in `coordinator-start --global --focus --expect A` and expect `global: focused A`. The address should stay the same. In the updated docket window, start or focus the global coordinator and confirm it selects that terminal. Starting from a repo must select a separate repo coordinator. No browser preview or recording applies.
