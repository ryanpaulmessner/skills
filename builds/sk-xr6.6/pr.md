## Summary

This adds a project-local verify skill, `verify-factory-stage-log`. It's a TLA+ model, checked with TLC, of one ticket's builds moving through the dispatch procedures. It checks that every stage dispatch logs is an edge in `factory/factory.yaml`, and that each procedure leaves the log at the stage it put the build in.

```text
.claude/skills/verify-factory-stage-log/
├── SKILL.md              # when to run it, the rules, how to read a NEW finding
├── check.py              # runs TLC on NoFaults and OneFault; KNOWN / NEW / GONE
├── tables.py             # writes FactoryTables.tla from factory.yaml and FACTORY_STEPS
├── FactoryStageLog.tla   # the procedures, written by hand from launch.py and closeout.py
├── known-findings.txt    # the three findings below
├── mutants.py            # breaks the code once per rule; each must be caught
└── replay.py, view.ts    # replay a path on the real code; show it as a chart
docket.toml               # allow .claude/skills/**/*.md
```

The session built this when you started `create-formal-verification-skill` (owner step sk-s-0db8acd545dec280). Per your answer sk-q-0a5c823a822094b8 (option A), it closes sk-xr6.6. The Approve-on-current-head check it doesn't cover is now sk-xr6.11.

Tickets: sk-xr6.6

## Try it

From the repo root:

```bash
python3 .claude/skills/verify-factory-stage-log/check.py
```

You should see a list of `KNOWN` lines and then `check: only the known findings`, in a few seconds. A `NEW` line means a change broke a rule.

## Evidence

- `check.py` in this branch ends with `check: only the known findings` (358 and 1,716 states).
- `mutants.py`: every rule catches its break. For example, `caught PublishTracked: FACTORY_STEPS loses ('publish', 'build')`, and the same for AwaitingTracked, ApprovedTracked, MergedTracked and EndTracked.
- Known findings, filed under sk-xr6:
  - sk-xr6.8: a republish or send-back after approval leaves the log at integrate. This needs a factory decision.
  - sk-xr6.9: a fix round between publish's gates and its PR isn't logged.
  - sk-xr6.10: one failed log write silences the rest of the log.
- `python3 scripts/check.py` and both dispatch unittest runs pass (gated at publish).

Not covered, listed in SKILL.md: docket's stage against the log, two procedures running at once, events and resume, the other state tables, and whether an approval is real (sk-xr6.11).

## Merge Danger

**Door:** two-way

**Blast Radius:** none

It adds a tool and one docket layout path. No dispatch behaviour changes.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
