## Summary

This adds the approved spec for the first SkillOpt experiment, with a design pack beside it.

```text
docs/specs/
├── skillopt-first-experiment.md         # 19 decisions, verdict rule, acceptance checks, owner decisions (resolved), Later
└── skillopt-first-experiment.design.md  # data (fixtures, labels, scores), run state machine, flow with hook points
```

The experiment:
- **Skill:** code-review, the review-giving half. Its catalog mode stays `merge`.
- **Fixtures:** 12 seeded ones, generated under `evals/code-review/`. That's 3 splits of 4, each holding a Standards, a Spec and a Risk defect plus a clean control.
- **Harness:** `codex exec`, on Codex subscription quota, with the optimizer on the same account. There's no dollar spend.
- **Caps:** 30 target attempts and 3 optimizer calls, plus the quota ceiling you set after Phase 0b.
- **Verdict:** go needs a selection gain of at least 0.08, no test item worse, no guardrail violation, and `check.py` passing. A go only opens your review of a diff.

You approved all ten recommendations in docket question sk-q-afb9acc3ce26fd1e (option A). Phase 0a (no spend) goes ahead, and Phase 0b and the run each come back to you.

Tickets: sk-i4k.2

## Evidence

This is a spec, so there's nothing to try. The run state machine (`prepare → baseline → optimize → evaluate → decide`, with a halt from any running state) was checked with the statechart tool. TLC reached 55 states, and TypeOK, NoSpendBeforeApproval, AcceptNeedsCleanRun, AcceptOnlyAfterDecide and NoDeadlock all hold. The model and chart are in `builds/sk-i4k.2/evidence/statechart/`.

- `python3 scripts/check.py`: 0 errors. Both dispatch unittest runs: OK.

Not verified:
- nobody has given the spec a fresh read as a builder would
- the SkillOpt trainer audit (Phase 0a check 5)
- whether hooks run inside `codex exec` (check 7)
- the quota per attempt (check 8)

## Merge Danger

**Door:** two-way

**Blast Radius:** docs

Documents only. Phase 0a tickets follow from it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
