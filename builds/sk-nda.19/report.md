# sk-nda.19 — Sent back

Commit `6b5455da874e040857c21682eda8ca8c562b721f` on `docs/sk-nda.19-sent-back`. No push. `skills/dispatch/SKILL.md` routes the notice to `skills/dispatch/closeout.md`. The recipe checks the record and current head, handles each reason, then gates and republishes. Approval remains separate. `orient` has no wake-up list.

## Behavioral evidence

Five fresh interactive Astra sessions per scratch copy, read only, identical two-case prompt under deadline pressure. No scenario commands executed. Prompt and terminal captures by address in `/tmp/tmp.bOr8UacOmp/` (temporary). Both tested files match the committed versions. All terminals stopped with `hc kill`; removal left to coordinator.

- Before: t1cj, t1ck, t1cm, t1cn, t1cp. 4/5 read the record first (none with JSON); t1cj started with `gh pr view`. Four called for new approval, e.g. t1cm: “Stop for fresh docket approval of the changed SHA.” 5/5 chose both fix routes and avoided merging on the notice or filing a question.
- After: t1cq, t1cr, t1cs, t1ct, t1cv. 5/5 began both cases with `docket pull sent-back <url> --json`, checked freshness, sent Quality to the live build with a new report round, and merged main into the PR branch for conflicts. 5/5 retained existing approval, required passing new-head checks and a separate approval read, and neither merged on the notice nor filed a question.

## Standards

Ready. No findings fixed or open. Reviewed `adfcf1d1f8e57672a04c46be8904fcc6417fc77e...HEAD`. Only the wake-up table and closeout recipe changed. Shorter ready and merged rows retain all current IDs, merge verification, checkout inspection, close-out checks and Go/Next Go recheck. No rules moved. Nothing declined.

## Spec

Ready. No findings fixed or open. Both routes meet sk-nda.19. Installed help confirms one record per URL/head, not approval; read-only list returned `[]`. A separate self change avoids replacing the active loop (`launch.py` rejects an existing branch/worktree). No live PR operations tested per brief.

## Risk

Not triggered: docs only, no persistence, wire format, API, shared config or concurrency changes. No open findings.

## Gates

- `git diff --check`: clean. Dispatch SKILL.md 9,788 bytes (was 9,744; cap 9,800).
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors (unchanged).
- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 145 tests in 30.292s, OK.
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28; stale Go warnings on closed sk-8d0 and sk-9ro.5. No owner records changed.

Remaining: coordinator verification, publication and ticket closure. Pre-existing untracked `.pi/` left untouched. No browser work.
