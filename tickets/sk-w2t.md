---
id: sk-w2t
title: "Lighter rules for small changes: one report, gates by what changed, batched chores, smaller trials"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 131 merged: small change defined in dispatch; a small build reports in the pull request body shape; builds gate by touched path and skip Python 3.9; small same-area chores may batch; reference text gets one lookup check of five. Reps 0/5 to 5/5 on both behaviour rules."
---

## For you
Small changes cost less: the build's report for a small change is the pull request body, builds run only the gates for what they touched, small chores in the same area ship as one ticket and one pull request, and a one-line reference change gets one lookup check, not ten test sessions.

## Why now
You answered docket-q-b7a29bbe65677737 on 2026-12-16 with all nine cuts from the bureaucracy check. Numbers below are from the docket coordinator's list of what is ours to build.

## Touches
- (4) dispatch brief template and close-out text: for a small change the build drafts `pr.md` and that is its report; the coordinator edits it, not rewrites it.
- (9) brief template: builds gate by touched path and skip the Python 3.9 run; publish still runs everything.
- (7) dispatch and tickets skills: the coordinator may batch small same-area chores into one ticket and one pull request.
- (10) `writing-for-agents` and its testing reference: the ten-session trial is for behaviour rules; reference text gets one lookup check of five.

## Leaves alone
Coordinator review before publish; briefs with the decisions written in; the full gate in publish; trials for behaviour rules.

## How to check
The next small build after this merges hands back a `pr.md` and no separate 60-line report, having run only the gates for its paths. "Small" has a written, checkable definition (a proposal: one area, under about 100 changed lines, no shared script behaviour).

## Risk or cost
Small. The risk is "small" stretching to cover changes that deserved a full report; the definition is the guard.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
