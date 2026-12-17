---
id: sk-sah
title: "walkthrough record: a viewport option and a key-press action"
type: feature
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-07
closed: null
close_reason: null
---

Found on 2026-12-04 to 2026-12-07 in foreman builds (sessions navigation, Done strip). walkthrough record always runs at 1440x900, so a phone-width fix cannot be recorded at phone width, and a step cannot press a key (j, k, n, Esc), so keyboard flows are proved by a separate headless script.

## Acceptance
- [ ] record takes a viewport (for example --viewport 390x844) and the result names it.
- [ ] A step can press a key or a key chord, and check runs validate it.
- [ ] The skill text names both.
