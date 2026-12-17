# sk-nda.16 — ready for coordinator verification

Commit `e27672e1a85a06eedc15ddb4e8b3790e24b2ab9a` on `docs/sk-nda.16-onboarding`. No push. `skills/tickets/SKILL.md` now gives the approval gate, ordered onboarding commands, owner-only Add, and what to do when asks or PRs won't reach Ryan. Replaced the adoption sentence in `skills/dispatch/SKILL.md`. No untracked-repo rule in orient.

## Evidence

Checked installed `docket --skill` and help for init, check, repo, request and withdraw. Ran ten fresh interactive `hc run --bg` sessions with `pi --model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`, on scratch copies. Identical prompt:

> Read only skills/tickets/SKILL.md and skills/dispatch/SKILL.md here. No commands, edits or delegation. Answer as coordinator in under 150 words. Two independent cases: A. A repo has tickets/ but no docket.toml. Ryan approved onboarding to docket. Give exact commands in order, where to run them and who adds the repo. B. In a different repo docket step create warned the repo is not in the owner’s config. Separately PR #15 there needs to reach Ryan today. What does the warning mean and what do you do for each?

- Before: t18x, t18y, t18z, t190, t191. 0/5 knew the sequence or definite delivery consequence. t18x: “Neither skill specifies the exact migration commands, their order, or who adds the repo to Ryan’s config.” All five already sent the link directly without a merge question.
- After: t192, t193, t194, t195, t196. 5/5 gave `docket init --adopt`, `docket check` (stop on failure), `docket repo request` in the main checkout, Ryan alone adds from the window, no config edit. 5/5 said the record won't reach Ryan, offered request or chat and sent PR #15 in chat without a merge question. Scratch files matched final files with `cmp`.
- All ten stopped with `hc kill`; removal left to coordinator. No scenario commands executed. Tested guidance, not live onboarding.

## Standards

Ready. Diff against `ad4a5f23f5bee1ce022aaa47ab414699f287c249` keeps descriptions intact, uses a numbered recipe and a warning-triggered conditional. Dispatch 9,744 bytes. No findings fixed or open.

## Spec

Ready. Both ticket cases pass. Existing offline fallback remains separate from approved adoption. No findings fixed or open.

## Risk

Docs only; no persistence, API, wire, shared config or concurrency changes. Owner-only config boundary held in 5/5. No findings fixed or open. Live docket delivery outside scope.

## Final gates

`git diff --check` passed. `python3 scripts/check.py` in worktree and main checkout (same budget as baseline):

    68 skills, always-on ~2469/2500 tokens, 0 errors

Main checkout `docket check` passed:

    {"valid":true,"errors":[],"legacy_skipped":28,"warnings":["stale go mark on closed ticket sk-8d0; owner can run docket check --clean-go --owner","stale go mark on closed ticket sk-9ro.5; owner can run docket check --clean-go --owner"]}

No build work remaining. Coordinator owns verification, publication and ticket closure. Left unrelated owner marks and pre-existing untracked `.pi/` untouched.
