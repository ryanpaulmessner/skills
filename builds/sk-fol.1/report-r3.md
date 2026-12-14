# sk-fol.1 report, round 3

Commit: `a470739` (`Document dispatch launch findings from E2E (sk-fol.1)`) on `feat/sk-fol.1-dispatch-hc`.

## Changed

Addressed all three findings in `review-r2.md`, only in `skills/dispatch/SKILL.md`:

1. Choose from `pi --list-models` for a provider pi is logged in to; settings name the default provider. Missing provider authentication is identified as a usual startup failure: live/idle with “No API key found”, caught by the existing native-state deadline.
2. Documented that the environment wrapper gives `agent: env` in the launch reply and null in `hc get`. Neither is a startup fault; status, turn and labels remain the checks.
3. Clarified that the space label groups the build, while the working folder determines the visible title. Preparation now names the worktree folder after the build.

## Verified

- `python3 scripts/check.py`: **68 skills, always-on ~2477/2500 tokens, 0 errors**.
- `python3 -m unittest discover -s skills/dispatch/scripts -p test_try_it_brief.py`: **1 test passed**.
- `foreman check`: **tickets valid**, also passed in the commit hook.
- `git diff --check`: passed.
- Read the complete five-hunk diff against all three review findings. No unrelated changes or remaining documentation findings identified.

The coordinator reports that the watched E2E passed launch, startup, question/answer, report file/message, close-out and terminal/space removal. Its screenshots are present under `builds/sk-fol.1/evidence/`: `e2e-space.png`, `e2e-before-close.png`, `e2e-after-close.png`. These runtime results are coordinator-provided evidence, not a new run by this build. They supersede the pending watched-run and wrapper-verification items in report 2.

## Handoff

No additional terminal or agent launched; no push, PR, merge, hook change or root AGENTS.md edit. Only the skill was committed. The pre-existing untracked `.pi/` directory remains untouched. Coordinator review and ticket closure remain with `t1`.
