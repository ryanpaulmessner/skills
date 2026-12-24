## Summary

Owner asks: `chat pane (t2b8)` → `skills space, skills-chat tab (tab 2)`.

`skills/tickets/SKILL.md:58` now says: “Name the Herdr space and tab, never the terminal address.”

## Evidence

- **Before:** 0/5 fresh Pi sessions passed. Four included `t2b8` in the instruction and one in `--action`.
- **After:** 5/5 passed the same print-only step prompt. All named the skills space and skills-chat tab without an address. Example: “Open the skills space in Herdr, select the skills-chat tab (skills / 2), and type your reply into the chat session.”
- `hc get` confirmed `where=skills / 2`. `hc --skill` points to `herdr-app --skill` for window layout. `herdr-app ls` showed tab `2` containing terminal `skills-chat`; terminal names need not match tab titles.
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`. Main checkout `docket check`: valid, 0 errors, 28 legacy skipped.
- No Try it: agent guidance only. No owner records filed.

## Merge Danger

**Door:** two-way

**Blast Radius:** small

Guidance only; no runtime enforcement.

Lesson filed by the owner's chat session during the trial day: my step said "talk to the chat pane (t2b8)", and terminal addresses are never shown to you.

**Not verified:** questions and holds share the sentence but were not tested separately. No script check: a pattern for addresses would also match ordinary words such as "tab".

🤖 Generated with [Claude Code](https://claude.com/claude-code)
