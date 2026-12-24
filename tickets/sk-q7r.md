---
id: sk-q7r
title: "tickets skill: attach pictures to visual bugs with docket --picture"
type: chore
status: closed
priority: 3
parent: null
blocked_by: ["docket-1ph.12"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-22
closed: 2026-12-23
close_reason: "Merged in PR 347 at 5fb6b25; regated and approved at 5bda247"
stage: "end"
---

## For you

Bugs about how something looks get filed with the pictures attached, in the order you should see them, instead of a file path mentioned in prose that you can't open from the ticket.

**What changed in docket**

docket-1ph.12 (built, publishing on 2026-12-22) adds `docket new --picture REF` and `docket attach ID --picture REF`. Its proposed filing rule, from the docket coordinator (t5cg):

> When filing a bug about how the product looks, set Visual change correctly. Capture the defect when possible and pass `--picture REF` in the order you want the reviewer to see the pictures. A path in prose is not an attachment. If a capture is not available yet, file the bug and use `docket attach ID --picture REF` later. Keep local evidence in the host checkout's git-ignored evidence and never upload it. In pr-assets mode, use a same-project URL pinned to a full commit. Preserve `## Pictures` when replacing a ticket body.

**Wanted**

- Add the rule to the `tickets` skill's docket section (where `docket new` and the bug body sections are described) and point `to-tickets` at it where it files visual bugs, in the skills' terse style. Check the exact flag names and `## Pictures` section name against the installed docket's `--help` after docket-1ph.12 lands.

## How to check

- `python3 scripts/check.py` passes (description budget unchanged).
- Read the edited sections: a reader filing a visual bug learns to set Visual change, attach captures with `--picture` in order, attach later with `docket attach`, keep local evidence git-ignored and unuploaded, and keep `## Pictures` when replacing a body.

## Visual change

No

## Notes
- 2026-12-22 docket: Backlog: Created without an approved epic
