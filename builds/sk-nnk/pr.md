## Summary

- `prepare → fill → start` becomes `launch.py go <ticket> --name <build> --branch <branch> --model <model> --from <fills-file>`. The separate commands remain available for recovery.
- `round → refill every heading → start` becomes `launch.py round <ticket> --from <findings-file>`. Supply `## This round` and only the fills that change. The next brief keeps the previous fills and gets fresh coordinator and report paths.

## Evidence

- **Before:** CLI tests rejected `go` and `round --from` as unknown. **After:** a scratch launch returned `t9`; an incomplete fill stopped before capacity checks and recovered via `fill` and `start`. A findings-only round reached the fake idle terminal. Round 3 replaced Goal and Done when without duplicating boilerplate. Missing findings left the loop and brief paths unchanged.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. Dispatch SKILL.md: 8,599 bytes.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 357 tests in 162.797s, OK.
- `docket check`: valid, no errors, 28 legacy skipped; unrelated warning `sk-4wr.8: claimed, nothing running`.
- No visual change or live Try it: the tests use scratch Git repositories and fake hc/docket commands, not real builds.

## Merge Danger

**Door:** two-way

**Blast Radius:** medium

All coordinators use this launcher. The old commands still work, and no loop format changed. After an attempted launch, inspect the loop before retrying.

**Not verified:** a real launch with `go`; the first real use will be the next build. `launch.md` still describes the separate steps and is updated with the other rule changes (sk-w2t).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
