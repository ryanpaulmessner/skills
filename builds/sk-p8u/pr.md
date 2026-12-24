## Summary

Every build launch now goes through `launch.py` and keeps its own Herdr space (`herdr.space=<build name>`). This stops builds started by hand from opening as tabs in the coordinator's space or disappearing from the sidebar. `launch.py` already did this. This PR states it in the skills, covers it with tests, and gives orient and recovery a way to spot and fix a build that is missing its space.

```diff
 dispatch/launch.md    every launch, relaunch, resume, fix round or harness change → launch.py only
 dispatch/recovery.md  Build started by hand (missing herdr.space):
+  untouched at base, no report → stop, launch.py restart <ticket> [--model …]
+  has commits, dirty tree or report → after its turn ends, stop, launch.py resume <ticket>; else ask Ryan
 dispatch/models.md    /model is Pi-only; harness change (Pi ↔ agy:) → restart for untouched builds, else ask Ryan
 orient/SKILL.md       flag a live ticket= build with no herdr.space under Needs you
 test_launch.py        herdr.space and --cwd on start, restart and round, Pi and agy
```

Tickets: sk-p8u

## Evidence

Nothing to try by hand: skill text plus tests for behaviour `launch.py` already has.

- **Before:** live writing-for-agents Pi sessions on `anthropic/claude-sonnet-5-5`:
  - Relaunching 14 builds plus one build started by hand without its space: 2/5 handled it. Three left the hand-started build running or planned to fix its label later.
  - With the round 1 text, a hand-started build with commits and a dirty tree: the sessions found no documented `resume`.
  **After:** 5/5 on all three cases:
  - The 14 untouched builds: `restart --model agy:…`.
  - The working hand-started build: wait for its turn to end, then `resume`.
  - A Pi build with commits that needs a harness change: ask Ryan.
- Mutation check: removing the `herdr.space` label from `launch.py` makes the 4 new label tests fail. They pass again once it is restored.
- Gates: `python3 scripts/check.py` (0 errors), and dispatch unittests on the default Python and on Python 3.9: all pass.

## Merge Danger

**Door:** two-way

Skill text and tests. No production code changed.

**Blast Radius:** small

It changes coordinator guidance for launches and recovery in every repo, and orient may now list builds that are missing their space.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
