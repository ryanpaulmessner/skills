## Summary

`launch.py start` uses the model the build was last switched to, and skips a model marked out of credit, picking the next one listed. After a fallback at startup, the stage log records the move into build. Today, a build prepared on Sonnet starts on Sonnet even after a switch was recorded, or after Sonnet was marked limited. That's how sk-rjs failed at startup on 2026-12-19.

```diff
 launch.py
+  available_model(): latest recorded switch, else factory policy; a limited model → the next listed fallback
   start, restart, resume → available_model()
     explicit go --model still overrides a limit for that launch
     resume keeps the same session and harness
+  fallback from prepare, once startup is confirmed → logs prepare → build (or → design for a mockup)
 FactoryStageLog.tla + mutants.py
+  startup-fallback move; mutant: the row dropped → StartTracked catches it
 models.md                 one line on start's choice
```

Tickets: sk-e7g

## Evidence

- **Before:** four CLI tests with fake Herdr and a temporary `limited.json` each failed:
  - a Haiku-prepared build ignored a recorded Opus switch
  - a limited Sonnet launched anyway
  - a recovered startup logged no `prepare → build`
  - resume used a limited pin
- **After:**
  - all four pass, along with the existing switch, restart and `go --model` override tests
  - the stage-log model finds no rule breaks in 288 states with no faults and 1414 states with one fault
  - `mutants.py` catches the dropped startup row
- The first full gate found one regression, which was fixed before the report: unswitched prepares stopped following a later factory builder change.
- Gates at 32fba0f: `scripts/check.py`, the verify-factory-stage-log check and `mutants.py`, and the dispatch suite on both Pythons, all pass.

**Overlaps PR 250 (sk-0kq.8)** in resume and fallback. Whichever merges second keeps PR 250's `resume_session` and finished-Pi recovery, routes resume's choice through `available_model`, and logs the same startup step. That combined head will be gated at merge.

## Merge Danger

**Door:** two-way

**Blast Radius:** build start

Only builds with a recorded switch or a limited model start differently.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
