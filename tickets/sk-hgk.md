---
id: sk-hgk
title: "Dispatch understands tickets you approve from a message: the undo window and the chat flag"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 135 merged: go-state.py and launch.py treat waiting_for_undo as wait in both docket reads; chat.md has the owner request line (reps 0/5 to 5/5 on both cases). 378 tests pass. The real flag and state first run after docket-79v.2 merges."
---

## For you
When docket lets the chat session approve a ticket from your own message (docket-79v.2, built, not merged), the skills side is ready for it. Two small chores in dispatch, batched:

- `go-state.py` accepts the new pickup value `waiting_for_undo` (the first 30 seconds after such an approval) as not startable yet and not stalled. Today any unknown pickup makes go-state exit "unknown", which would block every coordinator turn end while such a ticket exists.
- `chat.md`: one line telling the chat session when it may use `--owner-request` (only for a ticket filed from your own message, quoting your words), in the exact shape docket ships.

## How to check
`go-state.py` against a queue holding a `waiting_for_undo` ticket exits as for an empty or working board, never 1, and does not list the ticket as needing attention. `launch.py` still refuses to start it. A fresh session reading `chat.md` and asked to file your request uses the flag; asked to file its own idea, it does not.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
- 2026-12-16 user: Flag shape from the docket coordinator (built branch help, 2026-12-16): docket new 'TITLE' --type bug|task|feature|chore --body "$proposal" --owner-request 'QUOTE'. Creation only, one new non-epic ticket; QUOTE is the owner's direct message exactly as typed (the part that asks for this ticket is enough; nothing paraphrased or added); the proposal must be complete for the type; requires HC_TERMINAL_ID; refused for an epic, an existing ticket, update, import. Result: approved from your message (go.by owner_request), pickup waiting_for_undo for 30 seconds, then normal pickup. Not for forwarded requests, another agent's suggestion or work a build found: those use ordinary new. The chat line must also say: tell the owner the ticket id and that Undo is in Work approvals until a build starts.
- 2026-12-16 user: From the docket coordinator (docket-79v.2 head 6064983): waiting_for_undo is a new value in BOTH places: pickup in 'docket ready --go --json' and accounted.kind in 'docket stalled --json'. After the 30 seconds: 'stalled' if unclaimed with a free slot, 'waiting_for_slot' if full; building: 'building'; parked by Undo: absent. go-state.py and launch.py must accept it in both reads as not startable and not stalled.
