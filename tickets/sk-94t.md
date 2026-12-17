---
id: sk-94t
title: "Run scripts/check.py as a pre-commit hook; it fails today"
type: task
status: open
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-04
closed: null
close_reason: null
---

From the IHS workspace text audit (work-wjv, 2026-12-04; ~/dev/work/epics/agent-text-audit/classify-skills-process.md). Agent finding, not re-checked by the coordinator: check.py reports skills/security-audit has no catalog entry and the always-on budget is about 2594 tokens against 2500; no pre-commit hook runs it; with the default python3 (3.9) it stops on tomllib. Also count the linked IHS skills (verify has a 715-character description) in the budget.
