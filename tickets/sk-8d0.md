---
id: sk-8d0
title: "Guards: hooks that protect repos are tested on Claude Code and pi"
type: epic
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "All three children merged (pull requests 26 and 35): pi enforces the branch ticket-id rule, the docket owner rule on bash, edit and write, and lint approval. README updated for readers in pull request 36."
---

## Goal
Every rule the global hooks enforce is covered by a test through the real hook entry point, for both harnesses (Claude Code directly, pi through pi/house-guard), so a rule cannot silently stop working on one of them.

State on 2026-12-13: `node pi/house-guard/test.ts` passes (all ok). Known gaps are the children.

## Done when
Every child is closed and the README's section on checks names the guard tests.
