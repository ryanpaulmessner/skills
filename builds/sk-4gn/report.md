# sk-4gn — build report

Commit `857422fde6def3c103dbbb7c02da947dfdafac37` on `fix/sk-4gn-keep-needs-ask`. No push. No test terminals started. Pre-existing untracked `.pi/` untouched.

`retire --keep` now requires one owner step, question or non-closed ticket dependency. Each owner ask prints its ID before the hold. Retries reuse matching open asks. A matching reason alone no longer preserves a stale hold. Updated CLI help, Try it and step 8 in `skills/dispatch/closeout.md`.

## Evidence and gates

- Red: fake-docket CLI reproduced bare keep exiting 0; new flags were unrecognized (13 failures including subtests). Green: `python3 -m unittest discover -s skills/dispatch/scripts` → Ran 165 tests in 47.757s, OK. Includes failed hold, ID recovery and retry, choice/confirm, PR refusal, stale hold replacement and invalid dependency cases.
- `python3 scripts/check.py` → 68 skills, always-on ~2469/2500 tokens, 0 errors. `git diff --check` clean.
- Main `docket check` → valid true, errors [], legacy_skipped 28; stale go warnings for closed sk-8d0 and sk-9ro.5. The worktree commit hook also warned about marks for sk-2f2, sk-2f2.2 and sk-i4k. No marks changed.

## Standards

Ready. No findings. Retains the existing retire plan and CLI seam. Only the three permitted files changed against `88af1fb7966c221837c4541ff8b7aa72f90d1299`.

## Spec

Ready for coordinator trial. No open code findings. Verified one-line refusal before docket calls, help, both owner forms and dependency holds. The live owner screen is reserved for coordinator acceptance.

## Risk

No blocking findings. Ran the committed `owner_ask` against real scratch docket data twice per form: reused xx-s-f0dd03421c3744b8, xx-q-f2b7ccc559f09309 and xx-q-f35e95434eadc2ec. The scratch ticket was unapproved, so real hold refused as expected; fake docket verified hold arguments and failure handling. Retry matching assumes a single coordinator, not concurrent retire invocations. No real repo asks or holds created. No browser work applies.

## Try it

`python3 skills/dispatch/scripts/closeout.py retire sk-4gn --keep 'trial'` → one line naming --step, --question and --waits-on, exit 2. `retire --help` lists all three.

Remaining: coordinator only, after merge, run the real `retire sk-4gn --keep 'owner trial' --step 'Run the copied command and confirm exit 2 with all three forms named.' --copy "python3 skills/dispatch/scripts/closeout.py retire sk-4gn --keep trial"`. Verify the printed ID appears on the owner screen and the hold has `waits_on: owner`. Ticket left in progress.
