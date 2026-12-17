# sk-nda.17 — ready for coordinator verification

Branch `feat/sk-nda.17-focus-expect`, commits `3bca904` and `3397b85`. Only `skills/dispatch/scripts/coordinator-start` and `test_coordinator_start.py` changed. No push, PR, terminal launches or cleanup. Pre-existing untracked `.pi/` untouched.

`--focus --expect ADDRESS REPO` selects the exact live address in the role-filtered list for the main checkout, calls agent.focus directly and prints success only after focus succeeds. It exits before the launch path. Missing --focus is argparse exit 2. Legacy start/reuse and background fallback are unchanged.

## Evidence

Red first: usage failed with unknown option; absent, finished, wrong repo and wrong role triggered fake launches; a replacement was accepted; matching second address was initially refused. App errors produced 2/3 lines, core failure/null row 2/10 lines. All now pass, with no hc run allowed in any --expect invocation. Legacy behavior was already green; a temporary mutation of the base launch/reuse messages failed all three strengthened output checks.

Real `skills/dispatch/scripts/coordinator-start --focus --expect t0zzz /home/rpmessner/dev/utils/skills`: exit 1, empty stdout, one stderr line `coordinator-start: t0zzz is not a live coordinator for skills`. `hc ls --label role=coordinator` addresses before and after: `[t16s, t17q, t75]` both times.

## Standards

Against `56a414a7e5466a8742f565b36473595ded13cf25`: minor duplicated log reset in test loops moved to launch helper. No open findings. Ready.

## Spec

No open findings. Exact stdout and app-unavailable behavior covered; real positive focus and installation notification reserved for coordinator by brief. Ready for that check.

## Risk

Important, fixed: `existing()` initially leaked hc diagnostics and `.get` on null caused a traceback. Captured stderr in expect mode and used checked indexing. No open findings. Safety fact: failed selection never falls through to launch or retargets another coordinator (level 4 CLI tests, real negative check above). If a terminal exits between lookup and focus, the app call can fail; only that address is retried. No shared config or persistence changes. Ready.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 134 tests in 28.736s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `git diff --check 56a414a7e5466a8742f565b36473595ded13cf25...HEAD`: clean.
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28; existing stale go warnings sk-8d0 and sk-9ro.5.

## Try it

Coordinator only, from the build worktree: `skills/dispatch/scripts/coordinator-start --focus --expect t75 /home/rpmessner/dev/utils/skills` should focus t75 and print `skills: focused t75`. CLI only, no preview or walkthrough. Coordinator owns ticket close, publication and telling docket coordinator t1 the ticket id and when merged/main synced.
