## Summary

A recovery result that resumes a build at `writing_design_question` or `filing_design_question` is now accepted. `validate_result.py` kept its own hand-written list of runner states and missed those two, so a recovery agent's valid answer for a build stopped while writing or filing its design question was refused with `resume_at must name a runner state`.

```diff
 validate_result.py   recovery result, outcome resume
-  resume_at checked against a hand-written RUNNER_STATES list
+  resume_at checked against the states declared in factory/factory.yaml → x-runner
+                                  (initial, stages, interrupts, end_states)
```

- Compared on this repo's manifest, the new set is the old list plus exactly `filing_design_question` and `writing_design_question`; nothing is dropped.
- It reuses the YAML reader the validator already imports, so no new dependency; the manifest is found relative to the script, not the working directory.
- Verdicts, answerer results and other recovery outcomes do not read the manifest. Transition guards stay with the runner.

## Evidence

Nothing to try by hand: a recovery agent's output check.

- **Before:** `python3 -m unittest discover -s skills/dispatch/scripts -p test_validate_result.py -k test_resumes_at_filing_design_question` failed with `resume_at must name a runner state`.

  **After:** all 14 tests in `test_validate_result.py` pass, run from outside the checkout. A drift test renames a state in a copy of the manifest and checks the new name is accepted and the old one refused.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Every recovery result is checked by this validator; it now accepts two more states and stays in step with the manifest from here on.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
