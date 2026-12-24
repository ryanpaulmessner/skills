## Summary

A build that starts through the startup fallback after a design round now logs `design → build`. Before, that path logged nothing, so the stage log stayed at `design` for the rest of the build: through fix rounds, publish, approval, merge and retire. This was finding D from the stage-log model check.

```diff
 launch.py  FACTORY_STEPS
   ('startup fallback', 'prepare'): ('build',),
+  ('startup fallback', 'design'):  ('build',),
```

- The new row uses the factory edge and `design-question` gate that a confirmed start already uses.
- Model selection and the mockup fallback are unchanged.
- The model check's known-findings list is now empty; finding E was fixed separately in PR 305.
- A new mutant deletes the row and must be caught.

## Evidence

Nothing to try by hand: a stage-log record.

- **Before:** `python3 skills/dispatch/scripts/test_launch.py LaunchTest.test_fallback_after_a_design_round_logs_design_to_build` failed; the last stage was still `('prepare', 'design', 'allowed')`.

  **After:** it passes and asserts the persisted `design → build` transition, its gate and the docket stage.

- `python3 .claude/skills/verify-factory-stage-log/check.py`: zero rule breaks over 841 and 3,151 states, with no known findings left to excuse.
- `python3 .claude/skills/verify-factory-stage-log/mutants.py`: every mutant caught, including the new one (`StartTracked`: build is building, log says design).
- Adjacent cases still hold: an unconfirmed start stays at `prepare`, a normal startup fallback logs `prepare → build` once, and a fallback for an already-running build leaves its stage alone.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

One row in the table every coordinator's `launch.py` uses to log stages; it adds a log line on a path that wrote none.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
