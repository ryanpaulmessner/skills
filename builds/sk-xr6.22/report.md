# sk-xr6.22 build report

## What changed

- `skills/dispatch/scripts/closeout.py`: Ticketed `approved` and `regate` refuse a reused receipt with different `tested` and `tip` commits but no `documents` field. Both name the recovery command: `closeout.py regate <ticket> --gate '<command>'` for every check. Explicit `regate --gate` replaces only that legacy format after checking the current PR head. No legacy gate command or inferred document path counts as passing.
- The saved foreman receipt came from pre-sk-mar publish. Current publish already records exact document paths after a no-op base merge, so the writer did not change. `approved --pull` did not change either.
- `skills/dispatch/scripts/test_closeout.py` covers the real-Git no-op publish and recovery using fake docket and GitHub. The `ExactGates` model checks that even a same-tree reuse with a different commit needs a `documents` field (an empty list suffices), and catches removing that check.

## Evidence

- RED: `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.test_legacy_reused_receipt_requires_explicit_regate` reproduced the generic `invalid gates or changed head` refusal from both commands. The explicit `--gate` retry also exited 2.
- GREEN: Five focused CLI tests passed. They cover recovery, the no-op publish and pinned merge, rerunning gates when the base moves, rejecting differences outside the recorded paths, and rejecting a changed head. The positive no-op case passed before and after the change.
- The first full suite ran 856 tests and failed only the two known sk-xr6.24 tests. The authorized `81919a6` cherry-pick fixed both; the two focused tests and both final suites then passed. `docket check` returned `valid: true`, with an existing warning about epic `sk-i4k`.

## Review findings

- **Standards:** No open findings. The receipt check stays in the validator and recovery stays in the existing `regate` preflight. No extra workflow or hook change.
- **Spec:** No open findings. The legacy format gets an actionable refusal; current no-op publish receipts, exact-path validation, and `approved --pull` keep their existing behavior.
- **Risk:** No open code findings. Real-Git CLI tests show that explicit recovery reruns the supplied checks on a trial tree and keeps the pin. An out-of-path diff and a stale head still refuse explicit `regate`. The original live PR was not changed or re-run.

## Commits and gates

- `03c1e53` — sk-xr6.22 fix and coverage.
- `fe7e3ea` — authorized sk-xr6.24 prerequisite, cherry-picked from `81919a6`.

At passing HEAD `fe7e3ea5d32aa79c5668f8453f283538a99692d1`, the main-checkout `closeout.py gate sk-xr6.22` run recorded the following commands in order, each with exit 0:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-merge-approval/check.py`
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Output: `check_gate sk-xr6.22: ok` and `gates fix/sk-xr6.22-reuse-receipt: ok`. Receipt: `~/dev/utils/skills/builds/sk-xr6.22/gates.json`.

`python3 .claude/skills/verify-merge-approval/mutants.py` caught all ExactGates mutants. It exited 1 only because three existing mutation anchors no longer match the installed hook: ApprovedMerge's approved/reason check and ExactRecord's records-only timestamp and `valid_approved_at` checks. See `builds/sk-xr6.22/gate-fail-1.log`. On the coordinator's instruction, the receipt omits this command. The coordinator will rerun it after bringing in sk-czw (PR 247, commit `79090ef`), which refreshes those anchors.

Finished scratch command terminals: `t3sr` (preflight), `t3tk` (first receipt attempt), `t3tp` (recorded four-gate run). No child test agents or previews were started.
