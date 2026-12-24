## Summary

`coordinator-start --pair` → start or reuse both roles → return both addresses headlessly, or focus chat and name tabs `coordinator` and `chat`.

- Headless: `coordinator-start <repo> --pair --headless --json` prints `{"coordinator":{"address":…,"role":"coordinator"},"chat":{"address":…,"role":"owner-chat"}}`; without `--pair` the old `{"address":…}`.
- Focus: `--pair --focus --expect <coordinator>` checks the coordinator, starts chat in its space if missing and focuses chat.
- Tabs: renamed `coordinator` and `chat`, at start and on reuse. A plain shell beside the session is allowed; a plain shell beside the session. a tab shared with another agent or an unverifiable terminal is skipped.

## Evidence

- **Before:** `test_pair_names_chat_beside_plain_shell` failed on 2858c15: no rename for `tab-t10`.
- **After:** both new CLI tests passed. A shell allows renaming; non-null app, role, ticket and failed neighbor lookup each prevent it without failing the command.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` with worktree TMPDIR: Ran 396 tests in 212.515s, OK. `docket check` valid, 0 errors. `git diff --check` clean.
- Read-only: `herdr-app ls` showed tab `skills-coordinator` with terminal `skills`, and tab `skills-chat` with terminal `skills-chat` and t2bc (`app: null`). `hc get t2bc --json` showed no role or ticket. `herdr-app --skill` says unnamed tabs appear in `ls` by position even when the bar shows a program or session title. `commands` says clearing a tab name restores its number. These are named tabs, not display fallbacks. Neither source records whether a person or automation set them.
- Run for real by the coordinator from this branch on the live skills space: `--pair --focus --expect t75` started nothing, renamed the tabs `skills-coordinator` → `coordinator` and `skills-chat` → `chat` (the chat tab also holds a plain shell), and made chat the active tab. `--pair --headless --json` printed `{"coordinator":{"address":"t75","role":"coordinator"},"chat":{"address":"t2b8","role":"owner-chat"}}` and started nothing.

## Merge Danger

**Door:** two-way

Reverting code does not restore prior tab names; they can be reset with `tab.rename`.

**Blast Radius:** medium

Pairing replaces existing explicit names on eligible tabs, not just numeric defaults. Layout inspection and rename are separate operations; a concurrent pane move could change occupancy between them.

**Not verified:** that focus brings the skills space to the front of the window. Right after the run the window showed a space on the Mac; the focus call itself is unchanged from main and returned success, so you may simply have switched back. A real start of a missing chat by Focus has also not run here, because chat was already live.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
