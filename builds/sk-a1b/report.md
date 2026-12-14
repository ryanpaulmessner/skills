# sk-a1b report

Implemented uncommitted in `feat/try-it-closeout`. **Round 1 resolves both review gaps inside the skills; see the final section below.** No commits, pushes, ticket edits, real approval asks, config changes or preview starts/stops.

## Changed

- `skills/dispatch/SKILL.md`: builder-owned `try-it-<ticket>` preview, walkthrough/seed/recording handoff, post-commit try-it review before push, outcome handling, CLI install chore, explicit exception and cleanup lifetime.
- `skills/foreman/SKILL.md`: review flags, push exception, screenshot/live answer labels.
- `skills/orient/SKILL.md`: read-only stale scan and removal recommendation.
- `preview-cleanup.py`: exact-owner removal preserved; `--list-stale` resolves ticket prefixes through `foreman doc path report`, then reads status from the owning checkout and board stage. Lists closed/abandoned/post-PR previews; failed or unavailable reads return unknown without removing anything.
- Added cleanup lifecycle/stale-scan tests and a brief-slot contract test. Updated `test_pi_wait.py` to expose the installed md5sum/gmd5sum in its isolated test PATH on macOS.

## Evidence

Final command (temporary files stay within the permitted build directory; Git ceiling prevents non-repo fixtures inheriting the enclosing checkout):

```sh
TMPDIR=/Users/ryanmessner/dev/utils/skills/builds/sk-a1b/evidence/tmp \
GIT_CEILING_DIRECTORIES=/Users/ryanmessner/dev/utils/skills/builds/sk-a1b/evidence/tmp \
python3 -m unittest discover -s skills/dispatch/scripts
```

`evidence/tests-final.log`: **66 tests, 0 failures, OK**.

`/opt/homebrew/bin/python3 scripts/check.py`: **67 skills, always-on ~2499/2500 tokens, 0 errors** (`evidence/check-final.log`). `git diff --check`: passed.

Initial stale-scan test failed because the flag was absent; implementation passed. Three mutations (wrong owner selection, missing closed detection, swallowed read failure) were rejected; see `evidence/mutations.log`. Initial full-suite failures exposed macOS PATH/temp-path assumptions. One later run hit the existing timing-sensitive `test_done_beats_idle`; the final full run passed.

Acceptance check 8 used the permitted stubbed devserve lifecycle: build cleanup preserves the try-it preview, explicit try-it cleanup removes it. No real URL/window-lifetime claim. Skill baseline was the missing handoff/gate in the old text; forms used were required slots and conditional recipes. Fresh-context behavioral repetitions were not run.

## Review and follow-up

Standards, then Spec reviewed against `0ed745c44be2cce37afc36e91c9d4d0e27151288`, including uncommitted/new files; see `review.md`. Standards: no findings. Spec: lifetime and handoff gaps fixed; two Important upstream gaps remain:

1. **Push completion is unavailable through overlay reads.** `AgentCommands` show returns stage/history, not requests; push completion does not change stage. Committed previews therefore return unknown, exit 1. Foreman needs a completed-push read contract before this requirement can be finished.
2. **Post-commit changes is refused.** `Foreman.Stage` permits request_changes only from in_review. The required Found a problem loop needs a committed → building transition. Guidance reports refusal rather than fabricating events.

The initial recommendation to change Foreman is superseded by Round 1 below. No tickets were created or closed. Existing untracked `.pi/` was left untouched.

## Round 1

Both findings are resolved without changing Foreman:

- Stale listing keeps committed previews with exit 0 and no unknown warning. Closed/abandoned tickets and board stages pr_open, merged and done remain stale; pr_open is sufficient evidence of publication. Unreadable ticket/stage responses still produce unknown. Updated orient to match.
- Dispatch and foreman now route post-commit Found a problem through pane input (dispatch step 5), not `changes`. The builder fixes and writes a report; the coordinator re-runs review/gates, makes an authorized commit and sends `foreman commit <id> --sha <new-sha>`, staying committed. Then it records/reviews the new preview on a new card. Report/review in this round are artifacts/checks, not board-stage events. Removed the refusal/blocker guidance; recording failures use the same correction loop.

Verification: the new committed-preview regression failed first with exit 1, then passed with exit 0 and no output or removal. Added unreadable-overlay and empty-stage checks. Final full-suite run, using the same TMPDIR/Git ceiling command above: **67 tests, 0 failures**, `evidence/tests-r1-final.log`. The first run reproduced the existing `test_done_beats_idle` timing flake (`evidence/tests-r1.log`); the fresh full rerun passed. Catalog gate: **67 skills, always-on ~2499/2500 tokens, 0 errors**, `evidence/check-r1.log`. `git diff --check` passed.

Reviewed Standards, then Spec against the Round 1 request: no open findings in this round. No live preview/board actions were exercised. The earlier two upstream-blocker conclusions are withdrawn.

Lesson: I treated unavailable push details and a disallowed transition as upstream requirements instead of using the permitted stage policy and pane-only correction flow. Prevention: committed retention is covered by a regression test (rung 2), and post-commit orchestration is explicit in the skills (rung 3). No lesson ticket was filed, per the build's no-ticket-creation rule.
