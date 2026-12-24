## Summary

The phase-2 spec for the factory runner, a program that takes over the coordinator's mechanical steps (select, launch, review, publish) from the factory's machines, and its design pack. It's written from the owner's ten interview answers and six later decisions.

```text
docs/specs/
├── factory-runner.md          # 39 decisions, 23 acceptance checks, rollout watch → skills → other repos
└── factory-runner.design.md   # Data, State (two model-checked machines), Flows; full TLA+ in the appendix
```

Key decisions:
- **Code:** the runner lives in the `rpmessner/foreman` repo, written from scratch except `Foreman.Fsm`.
- **Rollout:** each repo starts in `watch` and moves to `drive` only through a PR you approve (decision 35).
- **Factory changes:** when `factory.yaml` changes under the runner, builds in flight finish and nothing new starts (34).
- **Done bar:** it covers the repos that aren't parked (36).
- **Reviewer:** it runs on Pi at high reasoning on the metered API, with tokens measured (37).
- **Notices:** they reach your docket Inbox (38).
- **Tickets:** the foreman repo is onboarded to docket for its tickets (39).

Tickets: sk-xr6.7

## Evidence

- Every answer cites its question: interview Q1 to Q10 and decisions D1 to D6 (34 to 39).
- TLC: the per-build machine has 1,046 states with all six rules holding, and six mutants each break their rule. The per-repo machine has 40 states with both rules holding. The model files are in the pack's appendix, and rerunning them from there gives the same results.
- Evidence from phase 1: the closing note's tally, plus a dated recount of 687 stage-log rows, none off the graph.
- `python3 scripts/check.py`: 0 errors. No owner name or home paths in either file.

No Try it: a spec to read and approve.

## Merge Danger

**Door:** two-way

**Blast Radius:** docs only

Merging approves the spec. Build tickets come after, through to-tickets. Foreman's docket onboarding (your approval, in that repo) and sk-k6c come before the first one.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
