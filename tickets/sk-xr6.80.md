---
id: sk-xr6.80
title: "instruct.py status --json so other tools stop copying the instruction note format"
type: chore
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-22
close_reason: "Merged in PR 335: instruct.py status <ticket> --json lists a ticket's instructions"
stage: "end"
---

## For you

Other tools (Foreman first) read owner instructions through one `instruct.py` JSON command instead of copying its note format, so a change to the note format can't silently break them.

**What happened**

To verify a resume, Foreman's fm-0v5.20 copied `instruct.py`'s `NOTE` regular expression and parses instruction notes out of the ticket body itself (`RepoFacts.instruction_notes/1`). That is a second copy of the wire format. Raised 2026-12-22 by the foreman coordinator (t5cj).

**Wanted**

- `instruct.py status <ticket> --json` prints every instruction on the ticket in note order: `id`, `kind` (`stop`, `resume`, `ordinary`), `status`, `round`, `terminal`, `order`, and whether it currently binds (for stops) or released a stop (for resumes).
- The output is documented next to `instruct.py`'s existing commands and covered by tests, so Foreman can switch to it and drop its copy.

## How to check

- Test with a fake docket: a ticket with a stop, a prose resume and an ordinary instruction prints all three with the fields above, in order; a ticket without instructions prints `[]`.
- Foreman's report or follow-up names the command as its source.

## Visual change

No
