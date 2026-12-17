---
id: sk-47l
title: "go-state.py would list a hold linked to a question or step as stale (docket-s1m)"
type: bug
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
close_reason: "Merged in pull request 74: go-state.py treats a hold linked to an open question or step as waiting, flags duplicate holds at once, output unchanged on today's docket. 191 tests. Live check follows docket-s1m's install."
---

Source: docket coordinator t1fx, 2026-12-14. docket-s1m is built, NOT installed. Rules: 'hold ID --waits-on owner' exits 2 when the ticket already has an open question or owner step, and when --reason starts with waits/waiting/blocked/pending. New form: 'hold ID --waits-on <question id|step id> --reason <note>' adds no action, reads waiting_on_you with the ask's text, and ends when the ask closes. JSON: hold objects gain ask_text for linked holds; 'hold --list --json' gains other_open_ask on old owner holds that duplicate another ask (release those after install). Full text: /home/rpmessner/dev/utils/docket/builds/docket-s1m/report.md

Problem here: go-state.py hold_state treats any waits_on that is not 'owner' or 'rescope' as a ticket id, looks it up, and counts an id it cannot find as closed. A hold linked to a question or step id would be listed under stale_holds after an hour and would not count as waiting.

Build:
- go-state.py: a hold whose waits_on is a question or step id (or that carries ask_text) is waiting while that ask is open; never stale for that reason. List a hold carrying other_open_ask under stale_holds at once with the duplicate named, so the coordinator releases it.
- Skill text (dispatch Hold sub-bullets, tickets): mention the linked form only if it earns its bytes; the current rule (no hold beside an ask) stays valid.
- Tolerant of today's docket.

Acceptance: tests with the fake docket for a linked hold (open ask: waiting, not stale; closed ask: stale) and for other_open_ask.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
