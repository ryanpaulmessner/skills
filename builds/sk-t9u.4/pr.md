## Summary

The dispatch skill's always-loaded file is half the size, and each phase's rules live in a file the coordinator reads when that phase starts.

```diff
 skills/dispatch/
-├── SKILL.md            # 20,482 bytes: everything
+├── SKILL.md            #  9,736 bytes: opening rules, state machine, Go queue, Owner asks, Wake-ups, four pointers
+├── launch.md           # discovery, prepare and brief, launch
+├── closeout.md         # close out, publish, retire, records
+├── models.md           # billing and fallback, pinning, switching
+├── recovery.md         # coordinator restart, a build stopped without a report
 ├── brief-template.md
 └── scripts/
```

The pointers are keyed to what the coordinator sees: a `[docket] ready:` line means read `launch.md`; a `[<ticket> report]` message, approval or merge means read `closeout.md`. "Never push a default branch" and "never file a question to merge or approve a pull request" stay in the always-loaded file. Text was moved, not rewritten; links in flow, tickets, implement, orient and finishing-a-development-branch follow the moves.

Also: `closeout.py publish` and `retire` for a ticket with no build now say `no build recorded for <ticket>: nothing to publish or retire` instead of printing a raw file error.

## Try it

From the skills checkout after merge:

```sh
wc -c skills/dispatch/*.md
python3 skills/dispatch/scripts/closeout.py retire sk-0x2 --close test
```

You should see `SKILL.md` at 9,736 bytes beside the four phase files, then the "no build recorded for sk-0x2" refusal with nothing changed.

## Evidence

- **Before:** after a context summary the coordinator kept only a cut-off copy of this skill and acted from it several times on 2026-12-13. Five fresh sessions given only the old `SKILL.md`: 0 of 5 named a file to read on a ready line or a report message (there was none to name).
  **After:** 5 of 5 named `launch.md` for the ready line and `closeout.md` for the report message; 5 of 5 before and after file no question to get a pull request approved.
- No rule lost: the report's ledger maps every non-blank line of the old file to its new place; five lines changed only a link, a "below", or a name.
- Found live and fixed in this branch: this build was the first launched by `launch.py` and closed out by `closeout.py`, and publish refused because one writes the loop record field `Tickets` and the other read `Ticket`. A test now builds its loop record with `launch.py prepare` itself, then publishes and retires from it; a missing field refuses by name.
- The missing-record test failed first for both commands with the raw error, then passed. 101 dispatch script tests and `python3 scripts/check.py` (token budget unchanged) were rerun by `closeout.py publish` on the merged branch before it opened this pull request.

**Not verified:** the sessions measure which file a coordinator says it will read, not a real context summary or the phase being carried out. The size target in the brief was 8,000 bytes; the rules that bind every turn come to 9,123 bytes alone, so the file is 9,736 and no rule was cut to fit.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

A coordinator that does not follow a pointer now lacks that phase's rules, where before it had them (if its copy was whole). Running coordinators keep the old text until they reload the skill.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
