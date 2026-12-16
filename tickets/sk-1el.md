---
id: sk-1el
title: "Design gate reads docket's design approval record (kind design, design_approved) instead of a generic question"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 86 at head 2b887a4: launch and publish read docket's design record (label design, pick, design_approved). 212 tests; read side checked against installed docket. The end-to-end proof on a real visible change is ticket sk-2ig."
---

Follow-up to sk-77y (skills pull request 80), which gates on a generic docket question (accept or pick, with image evidence) because docket's design record did not exist yet. Docket's contract is now settled (owner decisions docket-q-2c85ae0b49d79ae0, -5903725c0b2f9a77, -2480f20d3e3b24cc): section 'Contract for the launcher' in docket docs/specs/design-approval.md (branch origin/feat/docket-86l-design-approval-spec, docket pull request 167). NOT built in docket yet: docket-n63 (read), docket-kln (pick on card), docket-2jf (dispatch), docket-gkh (contract test with skills), docket-1cb (pull card refusal), docket-nf6 (real handoff).

Contract in short:
- Tickets that change what a user sees carry the label 'design'.
- Brief '## Design' has one line 'TICKET QUESTION PROPOSAL OPTION' per marked ticket, or 'None: nothing a user sees changes' for wholly unmarked work.
- The question is created with --kind design, named options, --design-options JSON (option -> change names -> image URLs) and --evidence per image; images live on the repo's pr-assets branch at https://github.com/OWNER/REPO/blob/FULL_COMMIT/TICKET/NAME/FILE.png?raw=true.
- Immediately before launch AND publication: docket question show QUESTION --json; require exit 0, exact id and ticket, kind design, status answered, answer {pick:[OPTION]} and derived design_approved true, proposal (64 lowercase hex) and approved_option matching the brief. A pick of a pictured option is the approval; no separate Accept. Never trust raw history or a saved verdict.
- At publication also check 'Tickets:', 'Design:' and 'Visual change:' in Summary and embedded Before/After pairs for each selected change in Evidence.

Build (after docket-n63 and docket-kln are installed; code against fixtures earlier only if the owner wants it sooner): swap check_approval in launch.py and check_captures in closeout.py to this record; launch.py reads ticket labels and refuses a 'design' ticket with no line and a 'None' brief containing a marked ticket; brief template, launch.md, to-tickets and pr text updated to the contract's words; take part in docket-gkh's contract test.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
- 2026-12-14 user: Carried over from sk-77y: its end-to-end acceptance is still unproven (one real user-visible change taken through the whole path, with the owner answering on images and the pull request showing them). Prove it here, with docket-nf6's real handoff.
- 2026-12-14 user: Contract check against installed docket (docket-n63, 2026-12-14), in a scratch store with its own HOME and XDG dirs: ticket show --json gives flat id and labels; a kind design question shows flat id, ticket, kind, status, answer, design_approved, proposal (64 hex), approved_option, design_options, as the fixtures assume. The branch's check_approval refused the real unanswered question ('no matching current approval') and a design-labelled ticket with no line. NOT checked: the approved path, which needs the owner's pick (docket-kln); agents cannot answer. Also seen: design questions require the repo to have one GitHub origin.
