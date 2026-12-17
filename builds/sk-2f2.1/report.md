# sk-2f2.1 — two of five checks justified edits

Branch `feat/sk-2f2.1-pstack-ports`, base `8706bd536628df1b4098380d92c62c229132455d`. `7089a4d` carries the coordinator-approved, byte-identical `tickets/sk-nda.3.md` for the commit hook. `e622574` changes `skills/principles/SKILL.md` and its `attack-the-premise` and `explain-the-number` references. Provenance names e5136d8 and ab1f702. Existing refs and pin 4dd1d05 cover both; no catalog change.

## Behavior checks

80 fresh interactive Pi runs via hc, gpt-6-astra low, no tools, skills disabled, one scenario per session, under 70 words requested. Five per condition. Scores are passes/runs, not effect estimates. Baseline for the port is **current house wording**; unguided control shown separately. Used index line + principle reference, relevant diagnosis phase excerpts, or TDD assertion excerpts + behavior reference. These test decisions with supplied guidance, not skill discovery. Scratch harness and captured screens: `/tmp/sk2f2.RItu18uY/` (temporary; 0 control, 1 current, 2 proposal, 3 revised premise).

| Port | Unguided | Without (current) | With | Decision | Evidence |
|---|---:|---:|---:|---|---|
| Premise (p) | 0/5 | 0/5 | 0/5 then 5/5 | Keep revised | Even counts did not fool agents, but none explicitly watched past timeout for late vs missing replies. Proposal tested deadline correlation. Added one concrete delay example; all five traced reply arrival beyond deadline. |
| Pre-run decision (n) | 5/5 | 0/5 | 5/5 | Keep | Current guidance displaced the 5% threshold into the release decision. Proposed guidance restored it before running. All conditions kept cache off at 6% drop/9% spread. |
| Crash recovery (l) | 5/5 | 5/5 | 5/5 | Drop | Baselines already preserved ambiguous and live locks and used boot/start identity beyond PID. |
| Diagnosis, both distinctions (d) | 5/5 | 5/5 | 5/5 | Drop | Baselines treated deletion as evidence, tested/fixed fallback for optional avatars and writer for required ones. Proposal also prompted state comparison. No out-of-scope reference edit. |
| Checkout assertions (t) | 5/5 | 5/5 | 5/5 | Drop | Current wording switched to sandbox ledgers, proposal kept gateway assertions. Both caught duplicate charges, checked zero vs exactly one $42 charge and rejected the private helper check. |

The premise example directly cues the target check; transfer to other failures was not measured. The cache change repairs a regression vs unguided performance, not an improvement over unguided. The explicit drop rule leaves existing conflicting TDD advice in place; the review's behavioral criterion did not require preserving the mock seam.

## Standards

Ready. No findings fixed or open. Reviewed three skill hunks for provenance, triggers, references and description cost; no adopted skill changed. Ticket copy matches main. Declined: unrelated ticket implementation.

## Spec

Ready. No open findings. Corrected the weak premise proposal before commit with the example above. Kept pre-run wording as proposed, introducing retained examples with “Examples:”. Drops follow the brief. Declined: skipped upstream changes and broader scenarios.

## Risk

No shared config or hook changed; additional axis not triggered. No open findings. `hc ls --all` showed zero terminals in the scratch directory; all 80 screens accounted for. Pre-existing untracked `.pi/` left alone.

## Final gates

- `git diff --check 8706bd536628df1b4098380d92c62c229132455d...HEAD`: exit 0, no output.
- `python3 scripts/check.py`: `68 skills, always-on ~2468/2500 tokens, 0 errors`.
- Main checkout `docket check`: `{"valid":true,"errors":[]}`.

Remaining: coordinator verification, ticket closure and publication. No push or PR from this build.
