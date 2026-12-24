# sk-2vn build report

## What changed

- `skills/dispatch/scripts/closeout.py`: `queue` and `queue --gate` print `skip <url>: records only; merge with closeout.py approved --pull <url>` and keep processing the other candidates. Skipped PRs do not contribute to the trial merge. `hand-over` prints the same line without recording a handover or notifying the repo coordinator.
- `skills/dispatch/scripts/test_closeout.py`: CLI regressions cover the skip line, the approved PR's pinned merge command, and the absence of handover side effects. Queue still prints rather than executes merge commands.
- `skills/dispatch/closeout.md`: documents the separate `approved --pull` path and the queue's skip behavior.

## Evidence

- RED: both new CLI tests originally failed with exit `2 != 0` and “owner must press Approve” for the records-only PR. GREEN: after the base merge, those tests plus `test_queue_rechecks_approval_after_gates` and `test_approved_records_only` passed (`Ran 4 tests … OK`). The pre-merge dispatch suite also passed (720 tests).
- Final gates ran sequentially via `closeout.py gate sk-2vn` from the main checkout, in Herdr terminal `t4kn` (finished, exit 0). `builds/sk-2vn/gates.json` records the five commands below, each exit 0, at HEAD `36ec7c70567ea6c69e43a630196af768469e15ba`, against base `8009d69a5ecbed0c1fcb42a31b1a89cdfa0cace2`. The verifier reported no rule breaks and caught every mutant with the PR #247 update. The runner captures successful gate stdout; terminal output:

```text
check_gate sk-2vn: ok
gates fix/sk-2vn-queue-records: ok
```

| Order | Gate command | Exit |
| --- | --- | --- |
| 1 | `python3 .claude/skills/verify-merge-approval/check.py` | 0 |
| 2 | `python3 .claude/skills/verify-merge-approval/mutants.py` | 0 |
| 3 | `python3 scripts/check.py` | 0 |
| 4 | `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` | 0 |
| 5 | `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` | 0 |

## Review findings

- **Standards — ready.** During review, removed a bypass of the existing queue state machine: records-only candidates now use its existing non-ordering transition. No open findings. The diff against merged `origin/main` passed `git diff --check` and is limited to the three scoped files.
- **Spec — ready.** Listing and gated modes skip, the owner-approved PR retains its pinned command, and handover records are untouched for a skip. No change to other verdict outcomes. No open findings.
- **Risk — ready.** The load-bearing fact is that a records-only verdict yields no merge command to queue or handover (level 4: real CLI integration tests with fake GH/docket). The queue excludes the skipped candidate before trial gating. The final recheck still refuses changed approvals after gating rather than emitting a command from a stale trial. The merge resolved `closeout.py` without changing main's `approval_carried`, blocker, or owner-approval behavior. No open findings. Live GitHub merges and browser checks were not run; neither is needed for this build.

## Commits and remaining work

- `2b068885db10bb6c048654f6de0f3ab342c6c482` — records-only queue skip.
- `36ec7c70567ea6c69e43a630196af768469e15ba` — merge cached `origin/main`, resolve `closeout.py` and `closeout.md` conflicts.
- No build work remains. Worktree clean; publication stays with the coordinator. No test-agent terminals were started.
