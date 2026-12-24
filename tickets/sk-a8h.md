---
id: sk-a8h
title: "Research close-out: send results for owner review instead of closing (docket-u0h)"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #242"
stage: "end"
---

## For you
When a research ticket finishes, the coordinator hands its results to you for review instead of closing it. Your Accept or send-back in docket decides what happens next.

## Why now
Raised by docket's coordinator: docket-u0h (research results come back for review) is built and waits on the owner's design pick, then its PR. Once it merges, `docket close` on a `wayfinder:research` ticket is refused until the owner accepts, so the dispatch and wayfinder steps that close research tickets stop working. Land this after docket-u0h merges; docket's coordinator will say when.

## Touches
- Research close-out (dispatch closeout.md, wayfinder SKILL.md, the research skill where it closes): run `docket review report <id> --note <path>…` and stop. Do not close the ticket.
- Send-back: the build reads the owner's comments with `docket question show <id>`. Each comment names a note and a section. The round brief says to read them that way.
- Accept: the coordinator receives `[docket] <id>: the owner accepted the results · <next>`. Add the line to dispatch's wake table with its action.
- Follow-ups filed from accepted research use `--discovered-from <research id>` and cite note sections as `note#section` in the body or a note. No `derived_from` or `cites` keys.
- go-state.py and its tests, if a research ticket under review needs its own pickup handling.

## Leaves alone
docket itself, and tickets that are not `wayfinder:research`.

## How to check
On a docket with docket-u0h, a test research ticket: close-out runs `docket review report` and leaves the ticket open. A send-back round brief points at `docket question show`. The accept line maps to an action in dispatch. `python3 scripts/check.py` and the dispatch suites pass on both Pythons.

## Risk or cost
Low to medium. Only research tickets change, but every map that uses research depends on this path.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: docket-u0h merged (docket PR 411): 'docket review report' and the Results tab are live. Hold released.
