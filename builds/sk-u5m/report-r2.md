# sk-u5m round 2 — Ready

Commit aaf6f5b on top of 034d564 and 2f61b0b. Fixed the Important review finding: go-state excludes tickets with an open question or open step even without a hold. Existing holds still apply. No closeout changes this round.

Red: all four reports surfaced and both simulated list failures returned 4 instead of 1. Green: only the answered-question and done-step tickets surfaced. Either failed read exits 1 without JSON. The fake rejects duplicate reads. Live run from main: unreported [], board empty (exit 4).

## Review
- Standards: reused the existing list reader and error handling. No findings.
- Spec: open-ask exclusion fixed, one read per list, all 18 go-state tests pass. No open findings.
- Risk: no schema or persistence changes. Integration note for sk-1kz: round 1's test_no_pr_keep_at_base asserts the old owner hold. When combining branches, update that assertion alongside the other keep tests and reconcile step 8 with the new rule.

## Final gates (nice -n 19)
- python3 -m unittest discover -s skills/dispatch/scripts: Ran 178 tests in 58.573s, OK.
- python3 scripts/check.py: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main docket check: valid true, errors [], legacy_skipped 28. Warnings: stale go marks sk-8d0 and sk-9ro.5; sk-iby and sk-v52 claimed, nothing running.
- git diff --check clean against 70a7b251; only untracked .pi/. No scratch terminals or browser work.

Coordinator owns publication and real retirement. No remaining round 2 work.
