# sk-yu2 round 2

Ready for coordinator verification on `feat/sk-yu2-docket-shape`. No push or PR. Ticket in progress.

- `eda33437ce76d04c708d4f288accc6b65c135a41`: removed `docket_matches`. Repo exact focus requires a live `role=coordinator` at the resolved main checkout. Replaced fallback tests with refusals.
- `6b5b816f4c2461cb8b431c9d65bf9c4080b68770`: `skills/dispatch/global.md` routes by checkout `source`. Forward `own` and `repo_config`; only `covered` permits verified merges. For failures, tell Ryan once with docket’s reason/fix and the start command, then stop.

## Evidence

Before implementation `python3 -m unittest skills.dispatch.scripts.test_coordinator_start -k expect_refuses` failed twice (exit 0 instead of 1 for legacy global and unlabelled repo_config). The new covered shape already refused. After: `python3 -m unittest skills.dispatch.scripts.test_coordinator_start -k expect -k global` ran 17 tests, OK. Rejections assert empty stdout, one stderr line, exit 1, no app focus. Own exact focus still succeeds. Global tests unchanged.

Five fresh read-only interactive pi sessions per version on scratch global.md, identical pasted report and four notices, simulated approvals already verified. Before (t1jd t1jf t1jg t1jh t1jj): 5/5 made the core routing decisions, 0/5 supplied the rain start command. After (t1jp t1jq t1jr t1js t1jt): 5/5 proposed only `gh pr merge 17 --merge --repo acme/ice`, told Ryan “The coordinator cannot receive notices” and `coordinator-start /work/rain` without merging rain #18, left ice-8 with no dispatch, and forwarded fire-9 to t93. All ten stopped with hc kill. Gate terminal t1jx exited 0. Left terminal removal to coordinator. No real coordinator targeted, no real merge.

## Standards

Ready. No findings fixed or open. Reviewed against e06069fcd455ea2555d6fbf8b79cf1fff80eda38. No new lifecycle or abstraction. Changes confined to launcher, CLI tests and global role file.

## Spec

Ready. No findings fixed or open. Installed help and JSON confirm checkout keys, global entry and unreachable reason. Recovery and orient do not describe the removed form. Approval checks and covered duties unchanged. Owner window check outside this build.

## Risk

Ready. No findings fixed or open. **Deprecated repo_config addresses no longer focus unless independently labelled and in the checkout**, even though notice forwarding still uses them. The focused suite proved both label and checkout refusals, valid repo focus and independent global focus. Live window integration and actual approval reads not tested here. No fallback for docket-v4f.

Totals: Standards 0, Spec 0, Risk 0. Remaining: coordinator publication, owner window check and close-out. Ensure the running global coordinator reads the revised role after installation.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 155 tests in 32.664s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28. Existing stale Go warnings on closed sk-8d0 and sk-9ro.5.
- `git diff --check e06069fcd455ea2555d6fbf8b79cf1fff80eda38...HEAD`: clean. Only pre-existing untracked `.pi/` remains.

## Try it

After installation, use the docket window to focus global and then a repo with its own coordinator. Expect separate terminals. With G the global address, `coordinator-start --focus --expect G /path/to/main-checkout` must exit 1 with one refusal and leave focus unchanged. Substitute the repo’s own labelled address to focus it. No browser preview or recording applies.
