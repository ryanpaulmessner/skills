---
id: sk-v9n
title: "Launch scripts and the dispatch skill use workers"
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
Decisions 7 and 17. The launch scripts of the dispatch skill take a worker name, call `foreman factory resolve worker`, start the harness and model it gives, and put the worker prompt in front of the brief. The brief template loses the parts that moved to the builder prompt (who the session is, the fixed rules, the build loop, the report format) and keeps the task parts. The dispatch skill's lines that name the default build model and the fallback models point at the tree. An explicit model for one launch still works and is passed to the dispatch event with the worker name. No other skill changes.

## Interfaces
Consumes: the resolve command and the dispatch worker field of the foreman ticket "Sessions are launched for a worker"; the worker files of the tree.

## Acceptance
- [ ] The launch script tests show: a build launched for worker builder gets the model from the tree and the builder prompt before the brief (spec acceptance check 8); an explicit model wins for that launch.
- [ ] A launch with no worker name works as on main.
- [ ] scripts/check.py of the skills repo passes for the changed files.

Epic: fm-sb2 in the foreman repo. Also blocked by fm-sb2.4 in the foreman repo (an edge between repos cannot be recorded in the ticket file).
