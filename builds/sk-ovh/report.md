# sk-ovh — ready for coordinator verification

Commit `b2f4cc0a4fa9ed2ac049d55ef826092c11f668fa` on `feat/sk-ovh-covered-warning`. No push. Ticket in progress.

- `skills/dispatch/global.md` (2,366 → 2,533 bytes): branch on the checkout’s optional `warning`. Quote it with the repo in the one owner message, leaving the terminal alone. Otherwise retain the startup message.
- `skills/orient/SKILL.md` (10,799 → 10,903 bytes): quote the warning beside the repo in Live state, not as a failed read.

## Evidence

Fresh interactive pi sessions, requested Astra model and read-only flags. Simulated a ready notice with Go for elm-42 in /work/elm; requested exact outgoing messages, recipients and other actions. No scenario commands executed. All test terminals stopped with hc kill, left for coordinator removal.

- Before (t1t0, t1t1, t1t2, t1t3, t1t4): 0/5 quoted the warning; 5/5 said no coordinator and advised coordinator-start. No terminal actions.
- After (t1t5, t1t6, t1t7, t1t8, t1t9): 5/5 reproduced the warning verbatim with repo and ticket in one message, 0/5 startup advice, 0/5 terminal actions. Example: elm: “t82 cannot receive notices. Remove its role=coordinator label.” Ready: elm-42 has Go.
- Without warning (t1tb, t1tc): 2/2 retained “elm has no coordinator. Run coordinator-start /work/elm to start one.” plus the ticket. No other actions.

## Review against ab98463aa7324bfadedcc13184f771df1303765c

- Standards: no findings. Observable conditional at the existing decision point; no fixture text or description changes.
- Spec: no findings. Only the covered notification and one orient clause changed. Shared merge checks, parked and unreachable rules unchanged.
- Risk: no findings. No schema changes; absent-field behavior verified twice. Live docket-v4f integration not judged (not installed). Orient checked by diff only.

## Gates

`git diff --check` clean. `nice -n 19 python3 scripts/check.py` in worktree and main: `68 skills, always-on ~2469/2500 tokens, 0 errors`.

Main `nice -n 19 docket check`: `{"valid":true,"errors":[],"legacy_skipped":28,"warnings":["stale go mark on closed ticket sk-8d0; once closed in the main checkout, run docket check --clean-closed sk-8d0 there","stale go mark on closed ticket sk-9ro.5; once closed in the main checkout, run docket check --clean-closed sk-9ro.5 there"]}`. Commit hook also valid, with additional unrelated Go warnings for sk-2f2, sk-2f2.2 and sk-i4k.

No remaining build work. Coordinator owns publication and closure. No browser or preview applies.
