# sk-1el round 3 — main merge

Local merge `e90abfe7b172776159131e419e8d426ad3930e4e` (parents `dae448f` and main `d310159`). No push, PR, real questions or scratch terminals.

- Resolved `skills/dispatch/closeout.md` with main’s live approval and retirement wording plus the marked capture and body rules. In `scripts/test_closeout.py`, kept both gh repo view forms (`url` and `nameWithOwner`) and confirmed the merged fake serves both pull records and ticket design records.
- Read the auto-merged `closeout.py` publication, approval and retirement paths. Marked publish still checks live picks at preflight, before push and before PR create/edit, validates declarations and captures and posts the checked snapshot. The block from `publication_design` to before `owner_line` is byte-identical to round 2. From `unique_keys` through EOF the file is byte-identical to main: `approved <ticket>` and `approved --pull URL` check `docket pull show URL --json`; no history fallback, chat override or retirement approval read. The other question commands handle keep-open asks only. Dispatch and tickets SKILL.md and go-state.py match main.
- Read installed `docket question new --help` and `docket --skill` → Ticket design proposals. Aligned `to-tickets` with reader upgrades, single GitHub origin, exact creation flags, commit format, evidence order and replacement via `--supersedes QUESTION` after withdrawing an unanswered proposal. No other scope changes.

## Gates

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 212 tests in 76.614s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 docket check` in main: valid, 0 errors, 28 legacy skipped; unrelated warning `sk-xp7: claimed, nothing running`.
- `git diff --check main...HEAD` clean. Only pre-existing untracked `.pi/`. Bytes: dispatch SKILL.md 9763/9800; closeout.md 7521; closeout.py 34983; test_closeout.py 49666; to-tickets SKILL.md 8263.

No open merge findings. Installed help verified, not a real owner pick or end-to-end handoff. Integration and publication remain with the coordinator.
