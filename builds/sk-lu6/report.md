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

**Blast Radius:** narrow

Guidance only; no runtime enforcement.

## Review notes

- Reviewed `ed5dc05da25c0d7263a336c56d0f1c351d5e8cfc...c836c60091c92635dea53ad0aa5a4949d779493b`.
- Standards: no findings. One sentence in the existing owner-ask rule; no description or dispatch changes.
- Spec: no findings. The replacement format passed all five reps. Questions and holds share the rule but were not separately exercised. No evidence that follow-up needed an address.
- Risk: no persistence, wire, API, config or concurrency changes.
- Proposal only: an `ask.py` instruction check for `t[0-9a-z]+` would catch the original `(t2b8)` but also ordinary words like `the` and `tab`. It would miss the address in `--action` if restricted to the positional instruction. Prefer matching known addresses if adding enforcement.
- Stopped scratch sessions: before `t2bm t2bn t2bp t2bq t2br`; after `t2bs t2bt t2bv t2bw t2bx`. Removal left to coordinator.
- Commit hook warned about unrelated sk-ihy and sk-rsv (no Go, claimed without running work). No ticket changes.

Ready: the tested step now points to a visible location.
