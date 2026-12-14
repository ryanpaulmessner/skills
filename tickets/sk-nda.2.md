---
id: sk-nda.2
title: "Interview rounds held outside chat go to docket as one question record"
type: task
status: closed
priority: 3
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 25. Rule stated once in tight-spec section 3, pointer in flow; grilling left byte-identical. Checked by reading before and after; no fresh-agent runs."
---

Left over from sk-os0 (closed: it targeted foreman board cards). tight-spec asks one question at a time; grilling batches independent questions. When the owner is not in chat, a round of independent questions should reach him as one docket question (kind text or multi), not one record per question. Live interviews stay one question at a time.

Coordinator's recommendation: yes. Confirm with the owner before changing the two skills.

## Acceptance
- [ ] tight-spec and grilling state the same rule, in one place each
- [ ] scripts/check.py passes
