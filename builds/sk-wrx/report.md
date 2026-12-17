# sk-wrx — Headless coordinator launcher

Branch `feat/sk-wrx-headless-launcher`, reviewed against `ab98463aa7324bfadedcc13184f771df1303765c`.

- `328f9a0557806f6e005f4a77e7e7d1b5f566f49a` adds the CLI, tests and README line.
- `bb0e4ca4b5819375a8631fdf0f21256beb87a5bb` keeps the coordinator prompt out of launch errors.

`skills/dispatch/scripts/coordinator-start` now supports `--headless --json [--fresh | --resume-from ADDRESS] REPO` or `--global` instead of REPO. Reuses live terminals, applies existing default recovery, rejects stale or unavailable explicit recovery without starting fresh. Uses the same persistent launch, prompts and role/session labels, omitting the window opt-in `herdr.space`. No app calls. Checks the local address, live state, role and resolved launch folder with `hc get` before returning JSON. Matches docket-4bo.13's Rust caller and stand-in.

## Evidence

CLI red first: two failures on unknown flags, then 15 failures including recovery text on stdout and unrecognized explicit resume. A stricter failure test reproduced Python echoing the entire command before the second commit. Green at HEAD: six headless tests, including subcases for both roles and failure paths.

Real run: disposable Git checkout `.sk-wrx-oYSlol/sk-wrx-scratch` in this worktree, real hc with a wrapper adding only `ticket=sk-wrx` and `scratch=1` to run; app call trap untouched. Both launches printed exactly `{"address":"t1th"}`. `hc get t1th --json`: live, cwd that checkout, role coordinator, session `0ea0f4e4-0646-4d0e-bb62-3c79bb9e6cd8`, no space label. Claude reached a permission prompt; I did not answer it. `hc kill t1th` confirmed finished and `die_with_parent:false`. Removed the temporary checkout. Labelled live list empty. **Coordinator to remove finished terminal t1th.**

## Standards

No findings. Scope limited to launcher, its CLI tests and README. One-shot CLI adapter; no new persistent lifecycle. Existing interactive recovery and focus tests pass.

## Spec

One important finding fixed: `start` failure surfaced the full prompt via CalledProcessError instead of a plain diagnostic. Now the regression test requires `coordinator-start: hc run failed: launch failed` and empty stdout, with only one resume attempt. No open findings.

## Risk

No open findings. Wire safety: stdout is emitted only after live identity verification. Level 4 CLI proof: `python3 -m unittest discover -s skills/dispatch/scripts -p test_coordinator_start.py -k headless` → `Ran 6 tests in 2.274s`, `OK`. Includes changed address, state, role and cwd. Real local start/reuse above. As with the caller, failed post-launch verification does not prove no terminal exists; inspect hc before retrying. Declined to judge remote transport, GUI and Claude readiness: not part of the launcher contract. Global and recovery cases used fakes only.

## Try it

From the feature worktree, run `python3 -m unittest discover -s skills/dispatch/scripts -p test_coordinator_start.py -k headless -v` for the safe replay. For a disposable checkout on a test machine, run `skills/dispatch/scripts/coordinator-start --headless --json /path/to/disposable-checkout` twice. Expect the same one-line address both times, no focus change. Check `hc get ADDRESS --json`, then stop only the scratch terminal. No browser, preview unit, database, walkthrough or video applies.

## Final gate

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 201 tests in 69.824s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28. Existing stale go warnings sk-8d0, sk-9ro.5. Worktree commit hook additionally warns about sk-2f2, sk-2f2.2 and sk-i4k.
- `git diff --check ab98463aa7324bfadedcc13184f771df1303765c...HEAD`: clean. Only pre-existing untracked `.pi/` remains.

Ready for coordinator verification and publication. No push, PR or ticket closure by builder.
