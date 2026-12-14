# sk-nda.18 — ready for coordinator verification

Commit `19ec53d922b58d385aee27371e2beee460c49ced` on `feat/sk-nda.18-expect-global`. Only `skills/dispatch/scripts/coordinator-start` and `test_coordinator_start.py` changed. No push, real focus, coordinator launch or test terminals.

`--expect` checks Docket’s exact main-checkout key and address. A match removes the role and cwd restrictions, not the exact live `hc` address requirement. Otherwise the original labelled lookup applies. Non-expect calls skip Docket.

## Evidence

`python3 -m unittest discover -s skills/dispatch/scripts -p test_coordinator_start.py -k docket` first failed for all four sources with `1 != 0 : coordinator-start: t4 is not a live coordinator for demo`. Missing, failed, junk and wrong-shape replies then failed against the initial lookup before fallback handling. Refusals already enforced by the baseline were not red on that baseline: temporary mutations skipping hc, matching another checkout or ignoring the address each produced `AssertionError: 0 != 1`. Final launcher suite: 18 tests OK. The shared command helper asserts no `hc run` for every `--expect` invocation.

## Standards
Ready. No findings fixed or open against `f18a19e5de9fc7cbcf8412984f1686d87b772bc1`. Stateless CLI adapter, isolated PATH, no new dependencies. Declined: none.

## Spec
Ready for live check. No code findings fixed or open. The second ticket note’s OR rule holds even when Docket names a different terminal and the requested terminal is the labelled local coordinator. Declined: real gw2 check and installation notification belong to the coordinator.

## Risk
Ready. No findings fixed or open. Level 4 proof: the CLI tests reject a finished or replaced reported address without focus or launch, and preserve the selected repo’s success line. Read-only `docket coordinator --json` confirmed gw2 → global t1 and form-engine → agent t8r. Declined: live window integration per brief. No persistence or config writes.

## Final gates
- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 138 tests in 40.123s — OK
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28; existing stale go warnings on closed sk-8d0 and sk-9ro.5.
- `git diff --check f18a19e5de9fc7cbcf8412984f1686d87b772bc1...HEAD`: clean.

## Try it
Coordinator only: reconfirm the current gw2 address with `docket coordinator --json`. If still t1, run `skills/dispatch/scripts/coordinator-start --focus --expect t1 /home/rpmessner/dev/games/gw2` from this branch. Expect focus on t1 and `gw2: focused t1`. No preview or recording applies. Coordinator owns publication, installation, notifying the Docket coordinator and closing the ticket.
