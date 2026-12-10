---
id: sk-8t6
title: "The factory tree, without machine rows"
type: task
status: open
priority: 2
parent: null
blocked_by: []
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
The Open Factory Spec v0.1 tree at the root of the skills repo (decisions 2, 3, 5, 6, 9, 16): factory.yaml with schemaVersion 0.1, the name, codeForges, every repository that has a GitHub owner and name with its x-foreman rules (board key, ticket prefix, ticket store, default kind, merge policy, merge base, try-it paths, document layout, copied from the foreman.toml of today, read-only), secret names only, and workerDefaults (harness pi with the build default model of today, the runner, the usage-limit fallback pairs under x-foreman). Four worker files: foreman (workerRole foreman), coordinator, builder, reviewer, with the prompts decision 5 describes; the coordinator prompt ends with the line of decision 6. One runner file for the Mac. The blueprint graph of decision 10: root scope and the deliver scope, the stages, the spec edges listed there, the gates with their card kinds, and a prompt file under stages/ for each stage that is not a nested scope, which names the skill that does the stage and its inputs and outputs. No machine rows yet (ticket 4).

## Interfaces
Produces: the tree that the check command (ticket 2), the config loader (ticket 5) and the worker resolve command (ticket 6) read. Repository entries keep the board keys of today.

## Acceptance
- [ ] An independent JSON Schema 2020-12 validator, given Warp's schema files at the pinned commit, reports no error for factory.yaml, each worker.md frontmatter and the runner file (spec acceptance check 2). The coordinator runs it from a throwaway environment.
- [ ] Exactly one worker has workerRole foreman; no worker declares spawnableBy; every stage name is unique and none is start, end or foreman; end is reachable from start in both scopes; the root foreman staffs no stage of the deliver scope.
- [ ] No secret value and no path to a secret value is in the tree. brand-cms is not listed.
- [ ] Every repository key, prefix and rule equals the value in the live foreman.toml (a table in the report shows both).
- [ ] No existing skill file moves or changes.

Epic: fm-sb2 in the foreman repo.
