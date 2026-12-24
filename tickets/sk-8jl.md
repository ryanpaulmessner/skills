---
id: sk-8jl
title: "check.py: a missing source folder should say how to fetch it"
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
close_reason: "PR 121 merged: check.py reports a missing source folder once per source with the fetch command; README install line added."
---

## For you
On a machine that has the skills repo but not every upstream source folder, the gate names the missing folder and the one command that fetches it, instead of a bare "source path missing".

## Why now
2026-12-16, owner on his second machine (sk-g3x): check.py failed with "source path missing for cloudflare:skills/security-audit". The cause was only that the cloudflare-security-audit folder under skill-sources had never been fetched there; the message did not say so and the owner stopped the run sheet at that point.

## Touches
scripts/check.py: when a source path from catalog.toml does not exist, print one line per source with the path and the fetch command built from the repo address and path already in the catalog. Its tests. One README line on setting up a second machine if the README has a setup section.

## Leaves alone
What the gate checks. sync.py.

## How to check
A test with a catalog whose source path is absent shows the fetch line once for that source, not once per skill. Run check.py here: still 0 errors.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
