# sk-eqk — ready for coordinator review

Branch `docs/sk-eqk-report-on-request`, base `8706bd536628df1b4098380d92c62c229132455d`.
- `05f2b5a` carries sk-nda.3 alone per t75; `cmp` matched main.
- `cf75594` adds the weekly opt-in and uses the requested destination.

## Before → after
- `skills/skills-sync/SKILL.md` started with “1. **Report.** Run `scripts/sync.py`.” and “Zero candidates: tell the user, stop.” No offer. Line 13 now precedes that exit: “**Weekly upkeep only.** Before step 1, ask once: ‘Run the weekly intervention report on your session transcripts? If yes, where should I save it?’”
- `skills/analyze-sessions/SKILL.md` previously said “Write the report to `notes/interventions/<YYYY-MM-DD>.md` in the current workspace (ask if it has no `notes/`)”. Lines 39 and 49 now say “Use the destination from Ryan’s weekly upkeep answer.” and “Write the report to the requested destination” / “When it’s ready, send Ryan the path. Do not apply any fix.”

## Standards
Ready. Both skills are `own`. One conditional links to the existing workflow. Front matter unchanged. No findings fixed or open.

## Spec
Ready. Reviewed the three-dot diff: weekly yes + destination reaches extract, stats, interventions and proposals. No, silence or missing destination skips transcript and cache access. Either branch continues sync. Nonweekly sync has no prompt. No findings fixed or open.

## Risk
No shared config, public interface or always-loaded description changed. Python probe resolved the link and compared both front matters to base. `git ls-files '*timer*' '*weekly*'` empty before and after. No findings fixed or open. Declined to test real transcripts or fresh-agent repetitions per brief; verification was docs-only, not a live report run.

## Final gates
- `git diff --check 8706bd536628df1b4098380d92c62c229132455d...HEAD`: exit 0, no output.
- `python3 scripts/check.py`: `68 skills, always-on ~2468/2500 tokens, 0 errors`
- `docket check` in main: `{"valid":true,"errors":[]}`

Remaining: coordinator verification, publication and ticket closure. Pre-existing untracked `.pi/` untouched.
