## Summary

Pi builds in this repo stop being offered a `beads` skill, a tracker house rules forbid ("Never `bd`").

```diff
-.agents/skills/beads/SKILL.md            # left by `bd init` (24f5432)
-.agents/skills/beads/agents/openai.yaml
```

Tickets: sk-o6g

## Evidence

- **Before:** `git ls-files .agents/skills/beads` lists two files; research sk-52z.3 found Pi loading the skill into every skills build.
  **After:** `git ls-files .agents/skills/beads` prints nothing. `rg -n "\.agents/skills/beads" .` hits only historical build reports. No `beads` link exists in `~/.agents/skills` or Pi's skill folders.
- `python3 scripts/check.py`: 0 errors.

No Try it: nothing a user runs changes. A fresh Pi session wasn't started to see the skill list; the git state is the check.

## Merge Danger

**Door:** two-way

**Blast Radius:** none

Pure deletion; nothing in the house set loads it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
