## Summary

Every ticket the skills file or edit in a docket repo now carries the approval parts that docket's pull request 180 will require. Docket will not install that change until this is merged.

```text
skills/tickets/SKILL.md, new section "Docket approval parts" (the one source of the rule)
  docket new "$title" --body "$proposal", answers under these exact headings, in order, before Notes:
    ## For you   ## Why now   ## Touches   ## Leaves alone
    ## How to check   ## Risk or cost   ## Visual change
  Visual change: one word only
    Yes → visible change, including interface copy; add the design label
    No  → otherwise; no design label
  the explanation of a visible change goes under Touches; extra material under ## Details
  update and reopen need the same parts; read `docket show` first, keep Notes and labels

pointers to that section, no second copy of the list
  dispatch (Next Go), to-tickets, lessons, orient, skills-sync, wayfinder

scripts/sync.py --file-tickets      → files a complete proposal body
test_closeout.py fixture ticket     → created with a complete proposal body
```

## Evidence

- **Before:** docket's 180 build, in a scratch store with a temporary home, refused all three kinds of old body (the sync script's, the close-out test fixture's, one written from the old tickets skill): `docket new: nothing saved. Missing: ## For you, ## Why now, …`.
  **After:** the same build accepted the sync script's four tickets, the fixture, and a visible-change proposal; `docket update --body` following the skill kept Notes and both labels.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 217 tests OK on the branch merged with main (rerun by the coordinator; the build ran 213 against both the installed docket and the 180 build before the merge). `python3 -m unittest discover -s scripts` OK.
- Fresh sessions given only the tickets skill, asked to file one chore and one visible copy change: before, 0 of 5 pairs had the parts. First wording, 0 of 5: all answered "Yes" plus an explanation, which the 180 build rejects. After tightening to one word, 5 of 5 pairs, 10 of 10 bodies. The last batch ran on a newer model setting than the first two, so it is not a controlled comparison.
- `python3 scripts/check.py` → 0 errors; dispatch SKILL.md 9,793 of 9,800 bytes after the merge with the needs_design change.

**Not verified:** the merged branch against the 180 build (the build's runs against it were before the merge with main, which touched other files). Two places left alone on purpose: `skills/to-tickets/references/files.md` line 12 still shows a raw spec example, and `skills/triage/SKILL.md` edits bodies and already defers to the tickets skill.

## Merge Danger

**Door:** two-way

**Blast Radius:** ticket filing

Harmless before docket's change is installed: today's docket accepts the longer body. After it, a ticket filed without the parts is refused with the list of what is missing.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
