## Summary

`coordinator-start --pair` → start or reuse both roles → return both addresses headlessly, or focus chat and name tabs `coordinator` and `chat`.

Round 2 (f52e3328f215a56e1fbff953c8c57df251eefd05, after 2858c15): allow a plain shell beside the session. Skip tabs shared with another agent or an unverified terminal.

## Evidence

- **Before:** `test_pair_names_chat_beside_plain_shell` failed on 2858c15: no rename for `tab-t10`.
- **After:** both new CLI tests passed. A shell allows renaming; non-null app, role, ticket and failed neighbor lookup each prevent it without failing the command.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` with worktree TMPDIR: Ran 396 tests in 212.515s, OK. `docket check` valid, 0 errors. `git diff --check` clean.
- Read-only: `herdr-app ls` showed tab `skills-coordinator` with terminal `skills`, and tab `skills-chat` with terminal `skills-chat` and t2bc (`app: null`). `hc get t2bc --json` showed no role or ticket. `herdr-app --skill` says unnamed tabs appear in `ls` by position even when the bar shows a program or session title. `commands` says clearing a tab name restores its number. These are named tabs, not display fallbacks. Neither source records whether a person or automation set them.
- No live Try it: the brief protects both real sessions. Tests used fake hc and herdr-app; no scratch terminals started.

## Merge Danger

**Door:** two-way. Reverting code does not restore prior tab names; they can be reset with `tab.rename`.

**Blast Radius:** repo sessions. Pairing replaces existing explicit names on eligible tabs, not just numeric defaults. Layout inspection and rename are separate operations; a concurrent pane move could change occupancy between them.

## Review notes

Reviewed 4ec5b6ca62d0305541caf038ec5976da68e8c831...f52e332 in session.

- Standards: existing pair plan retained; neighbor checks isolated in `plain_shell`. No open findings.
- Spec: fixed the Important split-tab finding. Both paired roles in one tab remain excluded. No other open findings.
- Risk: failed lookups skip naming rather than presume a shell. CLI coverage confirms paired JSON, single-role compatibility, duplicate refusal and repeat focus. Live rename and simultaneous pane changes not exercised. Docket integration is outside this build.