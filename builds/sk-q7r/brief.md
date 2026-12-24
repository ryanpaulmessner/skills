# Brief: sk-q7r

## This build
- Ticket: sk-q7r
- Coordinator: Herdr terminal t5c8
- Worktree: ~/dev/utils/skills-worktrees/sk-q7r-picture-rule on docs/sk-q7r-picture-rule
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): sk-q7r-picture-rule
- Base: a9b49541994a7e335aed367797a8d0818e29dcbd
- Report: ~/dev/utils/skills/builds/sk-q7r/report.md
- Test-session model: openai-codex/gpt-6.2-sol

## Goal
The `tickets` skill tells an agent filing a bug about how something looks to attach pictures with docket's `--picture`, in viewing order, instead of naming a file path in prose the owner can't open from the ticket. Docket added this in docket-1ph.12, merged as docket PR 552 at `48cbad830237637749758d78aaf00fc12147d6c9`.


## Read first
- `docket show sk-q7r` in the main checkout (the rule text is in its body).
- `AGENTS.md` in the worktree.
- `skills/tickets/SKILL.md`, and whatever docket reference it loads (the docket section where `docket new` and the bug body sections are described).
- `skills/to-tickets/SKILL.md`, where it files bugs.
- Docket's CLI at the merged commit, read-only: `git -C ~/dev/utils/docket show 48cbad8 --stat`, then the help text and docs it changed. The installed `docket` binary may predate it (`docket attach` is unknown there today), so take flag names, the `attach` command and the `## Pictures` section name from that commit, not from `--help`.


## Tickets
sk-q7r

## Skills
- Docs only; no tests. Use `writing-for-agents` for the wording.


## Decisions already made
- Add the rule once in the tickets skill's docket section, in the skills' terse style. The rule covers:
  - set Visual change;
  - pass `--picture REF` in viewing order;
  - attach later with `docket attach ID --picture REF`;
  - keep local evidence git-ignored and never upload it;
  - in pr-assets mode, use a same-project URL pinned to a full commit;
  - preserve `## Pictures` when replacing a body.
- `to-tickets` gets a one-line pointer to that rule where it files visual bugs, not a copy.
- Keep the always-on description budget unchanged: don't edit any `description:`.


## Scope and boundaries
- **Allowed:** `skills/tickets/**`, `skills/to-tickets/SKILL.md`.
- **Off limits:** everything else, including the docket repo.
- **Sibling work:** none running.
- **Load:** run gates through `closeout.py gate` in their own Herdr terminal (`hc run --bg`).


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- A reader of the edited sections learns each point in the Decisions list, with flag and section names matching docket at `48cbad8`.
- These gates pass:
  - `python3 scripts/check.py`
  - `python3 .claude/skills/verify-factory-stage-log/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-q7r --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/skills-worktrees/sk-q7r-picture-rule. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
