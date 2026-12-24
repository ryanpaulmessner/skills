## What changed

- `factory/workers/builder/worker.md:12`: Start on the brief’s base and cached `origin` refs, which are current at launch. Builds can’t fetch and don’t ask whether the tip moved; the coordinator sends “tip moved” or a merge round when the base changes.
- `skills/dispatch/launch.md:27`: Tells the coordinator to send that notice. This is beside base preparation, away from the sibling’s parallel-launch edits. No credential or docket changes.

## Evidence

First-turn requests to confirm the integration revision fell from **1/3 to 0/3**. All three patched Sol sessions read the task and delivered the requested review on their first turn. The baseline session that asked also completed its review, but conditioned use on confirmation. The before/after test changed only the builder rule; the sample brief did not name the expected answer. See [method and counts](evidence/drill.md), [sample brief](evidence/sample-brief.md), [baseline replies](evidence/before.md), and [patched replies](evidence/after.md). This was a read-only first-turn drill, not a live base movement or authenticated launch test.

I stopped the six test sessions (`t3w2`, `t3w3`, `t3w4`, `t3w6`, `t3w7`, `t3w9`). Gate terminal `t3ww` exited normally. I did not remove any terminals.

## Review findings

- **Standards — Ready; no findings.** Reviewed `82c2f470fbc7cfda7088d7bba3d2c1c4e6a0656b...HEAD`. The standing rule lives in the builder body; the launch note is for the coordinator. No duplicate launch mechanism or unrelated changes. The prerequisite fixture changes are isolated in their own commit.
- **Spec — Ready; no findings.** Both roles have the required instruction; the controlled drill went from one confirmation request to none. No visible behavior, credential isolation or ticket changes. The drill doesn’t establish the rate on live builds.
- **Risk — Ready; no findings.** This is a shared prompt change, not launch logic. A local probe called the production `model_fallback.house()` and `worker_body()` and printed: `Factory worker metadata loads; launcher worker_body() contains exactly one new base rule.` The new line lands in the prompt body without disturbing worker metadata. This did not test later notice delivery.

No work remains for this ticket. Separate follow-up candidate from the sample review: `skills/dispatch/launch.md` says to wait for the terminal to finish or disappear, while `skills/dispatch/closeout.md` describes a fix round on a live terminal. Clarifying that the work turn, not necessarily the terminal, must finish would reduce ambiguity. Left unchanged.

## Commits and final gates

- `5bb7485` — prerequisite cherry-pick of `81919a6` (sk-xr6.24 / PR 269 test fixtures), as requested.
- `d09404f8dba1189e43f8bde046e9650aa2e522f8` — sk-xr6.25 rule and coordinator note; passing HEAD. Worktree clean.

Recorded in [gates.json](gates.json) against the passing HEAD, in order:

1. `python3 scripts/check.py` — exit 0.
2. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — exit 0.

The first wrapper invocation hit the shell tool’s 300-second timeout and left no receipt. The persistent retry ran `nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.25 --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts'` from `~/dev/utils/skills`; it exited 0 with `check_gate sk-xr6.25: ok` and `gates fix/sk-xr6.25-no-tip-ask: ok`. `docket check` was valid with no errors (unrelated closed-children warning for sk-i4k).
