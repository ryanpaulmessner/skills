## Summary

This refreshes the SkillOpt research for December. It adds a dated section to `research/skillopt.md`, and the October sections stay as they were.

**Verdict:** keep any paid run deferred, and allow preparation that costs nothing.

| Question | Answer |
| --- | --- |
| Upstream since Oct | `main` 1bbd797 is 128 commits ahead of 1a44050. The release is still v0.2.0, so install from a pinned source commit. |
| Pi / agy as harness | No. Pi's backend passes `--no-extensions`, which turns off house-guard, and agy has no backend at all. |
| Codex | It's a supported target and optimizer. Nobody has checked yet whether house hooks run inside it. |
| Scoreable from our records | Nothing gives valid scores. code-review stays the first candidate, but it needs 12 seeded fixtures (4/4/4). |
| Account | Codex subscription quota, with no API spend. The ceiling is the measured quota for about 20 episodes plus 3 optimizer calls. |
| Re-entry | Only as a reviewed body diff to SKILL.md, with merge provenance kept. check.py has 31 tokens of always-on budget left. |

Blockers before a paid run:
1. a scorer and fixtures
2. proof that hooks run inside the Codex runner
3. the measured Codex quota per episode

Tickets: sk-i4k.1

## Evidence

Research only, so there's nothing to try. Every upstream claim cites `microsoft/SkillOpt` at 1bbd797 through `gh api`, and every record count shows its command. The owner's name, email and private repo names stay out of the doc.

- `python3 scripts/check.py`: 0 errors. Both dispatch unittest runs (current and 3.9): 672 tests, OK.

Not verified: trainer, slow-update and gate behaviour since 1a44050 beyond the config keys. Also not checked: hooks inside Codex exec, and quota per episode.

## Merge Danger

**Door:** two-way

**Blast Radius:** docs

One research document changes. sk-i4k.2, the spec for the first experiment, builds on it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
