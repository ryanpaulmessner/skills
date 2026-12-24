# Brief: sk-wn3

## This build
- Ticket: sk-wn3
- Coordinator: Herdr terminal t4dx
- Worktree: ~/dev/utils/wn3-design-pack-mockups on fix/sk-wn3-design-pack-mockups
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): wn3-design-pack-mockups
- Base: 498a41ffc0e6eb25a355b615c928dbaaec40a7c2
- Report: ~/dev/utils/skills/builds/sk-wn3/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
When a design pack has structure or navigation options to put to the owner, each option comes with its own rough mockup, as a pictured choice. Words-only structure questions get misread. This is the owner's correction of 2026-12-20, relayed by docket-chat. It's recorded in docket's ticket docket-fbu, which also has docket's matching check.

`design-pack`'s step 4 today says "ask the user in chat to run `/information-architecture` before the mockups". That contradicts the correction. Rewrite the step; don't append a note.


## Read first
- `docket show sk-wn3` in the main checkout.
- `skills/design-pack/SKILL.md`: the whole skill, then step 4 and its last bullet (lines 88–93).
- `skills/flow/SKILL.md` line 42: the `information-architecture`* routing. Check it doesn't contradict the new step.
- The `writing-for-agents` skill and its `references/testing-skills.md`: the baseline and after drill.
- Docket's ticket, read-only: `cd ~/dev/utils/docket && docket show docket-fbu`. It has background and docket's check.


## Tickets
sk-wn3

## Skills
- Use `writing-for-agents`. This is a behavior rule, so start with a baseline:
  - Run fresh read-only sessions (use `codex exec` or `pi -p`, with no MCP servers, from a scratch copy).
  - Give each session a small spec that adds a page and a new navigation section, plus the current `design-pack` skill.
  - Record whether each plans a words-only structure question.
- After the rewrite, repeat with the new text. Each session should plan one rough mockup per structure or navigation option before asking, and none should plan a words-only structure question.
- Report the counts for both runs, with three to five sessions each.


## Decisions already made
- Every structure or navigation option put to the owner has its own rough mockup.
- If the information-architecture step stays, the agent runs it on its own side, and it feeds those mockups. It's never a words-only question to the owner.
- The rewrite replaces the step. It isn't an appended note.
- Repo rules on mockups don't change, and neither does docket's check.
- Keep always-on cost low. The skill description changes only if its trigger changes.


## Scope and boundaries
- **Allowed:** `skills/design-pack/SKILL.md`, and the one `flow` line if it contradicts the new step.
- **Off limits:** docket.
- Put the drill transcripts in `builds/sk-wn3/evidence/` in the main checkout, redacted of home paths.
- **Gates:** run `closeout.py gate` in its own Herdr terminal (`hc run --bg`) and wait on that terminal.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- The drill shows the change in behavior.
- This gate passes: `python3 scripts/check.py`.
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-wn3 --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/wn3-design-pack-mockups. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
