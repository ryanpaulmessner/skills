# Brief: sk-vaj

## This build
- Ticket: sk-vaj
- Coordinator: Herdr terminal t2j7
- Worktree: ~/dev/utils/vaj-merge-examples on fix/sk-vaj-merge-examples
- Main checkout (ticket repo): ~/dev/utils/skills
- Build name (launch owner): vaj-merge-examples
- Base: 94d3a91142c8f7700378eef888db4a35d3029191
- Report: ~/dev/utils/skills/builds/sk-vaj/report.md
- Test-session model: anthropic/claude-haiku-5-5

## Goal
`node pi/house-guard/test.ts` passes against today's dotfiles hooks and against dot-qot's, which refuses `gh pr merge --squash`, `--rebase`, `-s` and `-r` with "Use --merge" before any other check.


## Read first
- `docket show sk-vaj` in the main checkout, including the note from dot-qot's build (33 failing lines at :558, :601, :627, :632).
- `pi/house-guard/test.ts` around those lines: the `merge` constant (558), the allowed spellings (601), the block case expecting "Require --match-head-commit" (627) and the block list (632).
- `~/dev/dotfiles/agents/claude-hooks/merge-approval.py` read-only, for today's checks.


## Tickets
sk-vaj

## Skills
No product code. Make each test assert what it meant to test:
- Allowed merges use `--merge` or `-m`, and combined short flags use `-md` in place of `-sd`.
- Block cases that test another reason (missing pin, two PRs, other repo, `--auto`, …) use `--merge` so their reason stays the first refusal.
- Add one block case: `gh pr merge 42 --squash <pin>` is refused. Assert only that it blocks, not the message, so it passes with today's hook (refused for the pin? check) and dot-qot's. If today's hook allows a pinned squash, leave the case out and say so in the report.


## Decisions already made
- Tests only. No change to `index.ts`, `agy-hook.py` or the dotfiles hooks.


## Scope and boundaries
Allowed: `pi/house-guard/test.ts`.

Off limits:
- dotfiles, `index.ts`, `agy-hook.py`.
- Running siblings: sk-a8h (docs), sk-mar (closeout.py). No overlap.


## Browser checks
None.


## Design
None: nothing a user sees changes.


## Done when
- `node pi/house-guard/test.ts` passes. `grep -n -- "--squash\|-sd\b\|--rebase" pi/house-guard/test.ts` shows only an intentional refusal case, if any.
- Gates:
  - `node pi/house-guard/test.ts`
  - `python3 scripts/check.py`
- After the final commit, record the listed gates for the paths you touched: `(cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-vaj --gate '<command>')`. Repeat `--gate` in order, one per command, no secrets. It runs in ~/dev/utils/vaj-merge-examples. Report the exact command list and passing HEAD. If a gate fails, fix it and repeat at the new HEAD.
