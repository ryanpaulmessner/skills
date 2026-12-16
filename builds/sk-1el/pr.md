## Summary

The design gate now reads docket's own design approval record. A ticket labelled `design` can launch and publish only on the owner's pick of a pictured option on a docket design question, checked through docket's derived `design_approved` answer. This replaces the generic question that sk-77y used while docket's record did not exist.

```text
ticket changes what a user sees  → label `design`
  docket question new --kind design, named options, --design-options JSON
  (option → change name → image URLs on the repo's pr-assets branch), one --evidence per image
  the owner's pick of a pictured option is the approval; there is no separate Accept

brief  ## Design
  None: nothing a user sees changes
     or one line per design ticket:
  TICKET QUESTION PROPOSAL OPTION

launch.py start / prepare --self --design …        (and again at closeout.py publish)
  design label without a line, or a line without the label      → refused
  docket question show QUESTION --json must give: this ticket, kind design, answered,
    pick [OPTION], design_approved true, proposal and approved_option equal to the line
  anything else, or unreadable                                   → refused
  old form "Approved: <question id>"                             → refused, names the new form

closeout.py publish, design builds only
  Summary needs Tickets:, Design: and Visual change: lines
  Evidence needs a "Change | Before | After" table, one embedded image per cell,
    a row for each change the picked option selects, images pinned to a commit
  the approval is read again after the gates, just before pushing and posting
```

## Evidence

- **Before:** 19 launch cases and 2 publish cases failed against the new contract (a `None` brief with a design ticket even created a worktree).
  **After:** `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → 212 tests OK on the branch merged with main (rerun by the coordinator).
- Against the installed docket, in a scratch store: a real design question and a design-labelled ticket have exactly the fields the check reads; the launch check refused the real unanswered question and a design ticket with no brief line.
- Fresh planning sessions asked to make a small visible change buildable: before, 0 of 5 labelled the ticket and asked a pictured design question; after, 5 of 5.
- Review rounds: a third-party Markdown parser was removed (standard library only, tests run without site packages); merged with the approval-record cutover on main, close-out code from the approval check to the end identical to main.
- `python3 scripts/check.py` → 68 skills, 0 errors; dispatch SKILL.md 9,763 of 9,800 bytes.

**Not verified:** the approved path against the real docket. It needs your pick on a design card, which arrives with docket pull request 179; agents cannot answer questions. The ticket's end-to-end acceptance (one real visible change taken through the whole path) stays open after this merges.

## Merge Danger

**Door:** two-way

**Blast Radius:** design builds

After this merges, a ticket labelled `design` cannot launch until you have picked an option on its design question. Until docket pull request 179 is merged and installed there is no card in the window to pick on, so in that gap design tickets wait. Builds that change nothing a user sees are unaffected. No design ticket is in flight in this repo today.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
