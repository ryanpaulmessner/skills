# sk-rep report

Changed: wrote `builds/sk-rep/plan.md` in the main skills checkout at the path returned by `docket doc path plan sk-rep`. Claimed sk-rep. No new tickets, commits, test terminals, PRs or code changes. No Try it for a proposal.

Recommendation: one Chat and one coordinator per active repo. Chat owns tickets, notes and questions. The coordinator owns steps and execution. Stable record IDs connect them. The owner picked Inbox in `docket-q-89c27a7be9404517`, so Chat links existing findings rather than making a second feed.

## Standards

Ready. The branch diff and commit list against `408db5840077fcb735f4d3eabf02a51c5c7def43` are empty by design. Reviewed the actual main-checkout document instead. Corrected the brief citation to line 6. The state-machine-skeleton principle put instruction guards and effects in one table, separate from build status. No open findings. No runtime implementation to judge.

## Spec

Ready. Checked the three options, six decisions, owner choice, worked day and proposed follow-ups against sk-rep and the brief. Added the ordinary flow beside the urgent stop. An in-memory check found 17 distinct action rows with one writer and a handoff each. All 19 source references resolved within file bounds. Read the cited logic and the docket-y88 ticket and answered question. No open findings. No UI review applies.

## Risk

Ready as a proposal. Made claim timing and missing-writer recovery explicit. The plan addresses configured-root role confusion, duplicate asks during retirement, missed wakes and a stop racing a remote action. No tracked diff in the build checkout, only the pre-existing untracked `.pi/`. No open document findings. Runtime safety is not established: checked all seven handoff edges against the chart, not a formal model. The brief permits only the plan and report, not scratch model files. Mermaid CLI unavailable, reviewed syntax manually.

## Verification

- Main checkout `docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`
- Final gate `nice -n 19 python3 scripts/check.py` exited 0: `68 skills, always-on ~2469/2500 tokens, 0 errors`

Remaining: coordinator review and owner selection. Follow-up titles are proposals only. No terminal addresses to retire beyond this build.
