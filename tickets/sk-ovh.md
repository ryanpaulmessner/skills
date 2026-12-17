---
id: sk-ovh
title: "global.md: quote docket's 'warning' on a covered repo whose coordinator cannot receive notices (docket-v4f)"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 76 at head 78b4e99: global.md quotes docket's warning for a covered repo, orient shows it in Live state. Fresh sessions 5 of 5 quote it. Live check follows docket-v4f's install."
---

Source: docket coordinator t1fx, 2026-12-14. docket-v4f is in pull request 156, not installed. Only JSON addition: an optional checkout-level 'warning' string on a covered route when the repo's sole role=coordinator terminal cannot receive notices, e.g. {"source":"covered","global_address":"t1","warning":"t5 cannot receive notices. Remove its role=coordinator label."}. No 'address' in that case; ordinary coverage omits 'warning'. Today such a repo reads 'unreachable'.

Build: skills/dispatch/global.md covered branch: when 'warning' is present, the one message to the owner quotes it instead of '<repo> has no coordinator'; never remove the label yourself; the merge rule for a verified approved pull request is unchanged. orient: show the warning beside the repo. Fresh-session test 5 before / 5 after. Harmless on today's docket.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
