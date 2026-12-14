# sk-fol.1 report, round 2

Commit: `b3b525a` (`Clarify native dispatch startup checks (sk-fol.1)`), on `feat/sk-fol.1-dispatch-hc`, following `c9b10b4`.

## Review findings addressed

All edits are in `skills/dispatch/SKILL.md`.

- Removed the template-only first-message field and screen-based delivery test. The brief is a pi argument. Startup now requires native `hc get` state within 60 seconds: live and either working or turn >= 1. Exit or expiration without confirmation is failed. The launch rows in the state table use the same conditions.
- Launch model selection now explicitly uses `--model`; inability to select the policy-required model that way on this host means stop and ask Ryan. Removed the unspecified first-turn mechanism. Existing-session switching and Bifrost pinning instructions remain.
- Coordinator cleanup describes the intended working path. Removed the transient hook-blocker note, retaining the rule to report refusals and never work around them.
- Terminal address is recorded after launch, not during preparation.
- Done-without-report guard now says “unless both a report message has arrived and the report file exists.”
- Defined `$D` once for script commands; removed the unresolved skill-directory placeholder.
- Removed probe history and dated/historical notes from the skill body.
- Named `die_with_parent: false` and distinguished `hc get` label output from `hc ls` label filtering.

## Verification

- `python3 scripts/check.py`: **68 skills, always-on ~2477/2500 tokens, 0 errors**.
- `python3 -m unittest discover -s skills/dispatch/scripts -p test_try_it_brief.py`: **1 test passed**.
- `foreman check`: **tickets valid** (also passed in commit hook).
- `git diff --check`: passed.
- Focused documentation assertions passed: all 13 state-table rows retained; required native-state fields, 60-second bound, report conjunction, defined script path and hook-refusal rule present. Removed clauses/placeholders and retired transport/service instructions absent.
- `hc get t6` this round showed `state: live`, `status.state: working`, `turn: 1`, `reported: true`, `die_with_parent: false`, parent `t1`, and the expected labels/cwd. This confirms the field shape, not a fresh startup/deadline test.

Self-review, sequentially: Standards found no remaining scope or instruction violations; Spec checked every round-1 finding against the diff. No remaining documentation findings identified. Runtime cases below were not judged as passing.

## Still unverified / coordinator follow-up

**The exact `env FOREMAN_SESSION=… pi --model …` agent launch remains unverified.** The earlier shell probe proved environment propagation, labels and cwd only. The watched E2E must confirm that this wrapper records the agent correctly in `hc get`, reports native status/turn, and preserves preview ownership. This build itself was launched as direct pi without that wrapper. No further child was launched.

The E2E must also exercise startup success/failure within the stated deadline, report/question flow, model selection, and terminal/space cleanup. No model switch, limit or restart was exercised here.

The earlier hook refusal remains a report-level blocker; I did not retry terminal removal or fix the hook. Finished scratch terminal `t7` was left to the coordinator as instructed. Root AGENTS.md and hook changes remain outside this build.

## Correction follow-up

The first version applied template delivery metadata to a non-template launch; the generic manual made the check look applicable. Round 2 replaces it with native state for the actual launch form. The Bifrost and cleanup changes supersede the coordinator's earlier calls recorded in report 1.

Proposed check for coordinator ticketing (build sessions do not create tickets):

- check: repo documentation-contract test, `skills/dispatch/scripts/test_dispatch_contract.py`.
- blocks: requiring `first_message.sent` in dispatch while its launch recipe is direct pi and templates are forbidden.
- passes: direct pi launch checked through live/working-or-advanced-turn native state, with a bounded startup deadline.

No test file or ticket was added in this focused revision. Existing ticket `sk-k9j` already records the historical Bifrost override issue; the watched host/model check remains necessary rather than treating this wording as proof.

## Handoff

No push, PR or merge. Only the skill was committed. The pre-existing untracked `.pi/` directory was left untouched. The root AGENTS.md proposal remains in report 1. Acceptance and ticket closure remain with the coordinator.
