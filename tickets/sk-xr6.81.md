---
id: sk-xr6.81
title: "Design-round pictures can publish fixture text that names the owner"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-22
close_reason: "Merged in PR 336: public pictures refuse sources that name the owner (DISPATCH_OWNER_NAMES, local only)"
stage: "end"
---

## For you

Design-round pictures can't be published to the public `pr-assets` branch while their fixture text still names you; the publish step refuses and says which file and line.

**What happened**

2026-12-22, docket-c9s.7: the design mockups' fixture text attributed a request to the owner by real first name ("Raised by <owner> in owner chat"). The docket coordinator (t5cg) caught it by eye before pushing to the public `pr-assets` branch; nothing enforced it. Filed in docket by mistake as docket-c9s.8 and moved here.

**Wanted**

- The design-round picture publish path (`file-design-question.py`, and `closeout.py` where it pushes to `pr-assets`) reads the round's prototype fixture text and report before pushing and refuses if any contains a configured owner name.
- The owner names come from local, untracked config (for example a file under `~/.config/` or an environment variable), never from a tracked file; with no config the check says it is unconfigured rather than passing silently.
- The refusal names the file and line and says to use a placeholder name.

## How to check

- Tests configure a made-up owner name (for example "Alex", never the real one): fixture text `Raised by Alex in owner chat` is refused, naming the file; `Raised by Sam in owner chat` passes; no config gives the unconfigured message.
- `git grep` in this repo finds no real owner name added by the change.

## Visual change

No
