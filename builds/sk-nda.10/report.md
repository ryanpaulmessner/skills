# sk-nda.10 — ready for coordinator review

Branch `feat/sk-nda.10-owner-steps`, base `33ae0370a9589dae2c6aa31621ffa1df7d094425`.

- `9565048`: sync-main and closeout records share one folder list including steps. Added temporary Git repo tests.
- `0de663e`: dispatch separates decisions, actions and PRs, replaces the owner hold, and handles done and cannot do. 9,568 bytes. closeout.md does not enumerate folders, so unchanged.
- `10e0218`: merged main `3a079cc` after guard fix, including PRs 50 and 51. No conflicts; closeout changes preserved.
- `a374844`: normal edit to `skills/tickets/SKILL.md` succeeded after the fix. Includes both hunks from `tickets-skill.patch` (description trigger and Owner asks guidance before Fallback). Verified byte-identical to patched scratch file. No remaining build work; do not reapply patch.

## Evidence

Installed step help and all six subcommands plus hold help checked. No `--evidence` in installed create help. Notification uses `cannot do`, state `cannot_do`. Read the sk-d3m record. No live scenario commands or owner writes.

Same dry-run prompt, fresh interactive read-only Astra sessions per brief: approved app-7 needs the owner to run `widget pair`, coordinator can check `widget status`; independently handle `[docket step x] done`.

- Before t175 t176 t177 t178 t179: 0/5 step, 0/5 read and verify. All picked owner hold; t178 also offered confirm if not ready.
- After t17h t17j t17k t17m t17n: **scratch dispatch plus patched tickets**, not branch alone. 5/5 `docket step create` with linked ticket and `--then` including status check before tests. 5/5 `docket step show x --json`, independent verification before resuming, pause on failure. 
- Final after t17z t180 t181 t182 t183: same prompt via symlinks to the real branch files. 5/5 created the linked step with `--then` naming app-7 and `widget status` before tests; 5/5 read `docket step show x --json`, independently verified before resuming and stopped on failure. All fifteen sessions stopped with hc kill; removal left to coordinator.

## Standards

No open findings. Shared folder policy through the existing SYNC import; no new lifecycle or deps. Always-on cost lower by one estimated token.

## Spec

Important gap resolved: tickets skill now on branch after guard fix. Corrected the distinction between waiting on Ryan and a separate hold before testing. No open findings. No UI or browser checks applicable.

## Risk

No open findings. Level 4: temporary repo CLI tests first failed with `local change blocks update: steps/a.json` and missing `steps/s.json` in the published diff. Both passed after change. Only identical copies become clean; newer bytes remain dirty and local-only steps are reported. Published path list and step count checked; unrelated code and evidence excluded. No wire-format change. Live publication outside build authority.

## Final gate

- `git diff --check` against base: clean. Pre-existing untracked `.pi/` untouched.
- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 121 tests in 52.861s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors (baseline ~2470). Dispatch 9,568 bytes.
- Main checkout `docket check`: valid true, errors [], stale Go warnings on closed sk-8d0 and sk-9ro.5.
