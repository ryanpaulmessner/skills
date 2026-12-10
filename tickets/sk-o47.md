---
id: sk-o47
title: "Machine rows in the real tree"
type: task
status: open
priority: 2
parent: null
blocked_by: ["sk-8t6"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-10
closed: null
close_reason: null
---

Spec: docs/specs/open-factory-spec.md in the foreman repo (decision numbers below are from it). Design pack: docs/specs/open-factory-spec.design.md. Branch: build on the long-lived open-factory-spec branch of this repo; the PR base is that branch, with the base exception (decision 1). Decision 18 holds for every ticket: touch no live board data, live foreman.toml, handoff or running session; use a preview board with its own database.

## What to build
Put the machine rows of the stage and epic machines into the blueprint of the skills repo tree, in the x-foreman format that the foreman ticket "Generate the stage and epic machines from a blueprint" fixed, with the states each stage holds (decision 10 table).

## Interfaces
Consumes: the x-foreman machine format and the fixture tree of the foreman generation ticket.

## Acceptance
- [ ] `foreman factory check` (built from the foreman long-lived branch) passes on the real tree, all five steps (spec acceptance check 1).
- [ ] The source generated from the real tree is byte-identical to the generated source committed in the foreman branch.
- [ ] The tree still passes the independent schema validator.

Epic: fm-sb2 in the foreman repo. Also blocked by fm-sb2.2 in the foreman repo (an edge between repos cannot be recorded in the ticket file).
