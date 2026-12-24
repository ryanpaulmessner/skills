---
id: sk-o6g
title: "Remove the tracked beads skill that Pi offers every skills build"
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
close_reason: "Merged in PR 220: removed the tracked .agents/skills/beads left by bd init; Pi builds no longer see a beads skill"
stage: "end"
---

## For you
Every skills build lists a `beads` skill in its prompt, even though house rules say "Never `bd`". Removing it stops builds from being offered a tracker they must not use.

## Why now
Research sk-52z.3 (builds/sk-52z.3/report.md) found `.agents/skills/beads` tracked in this repo. Pi loads it into every skills build: 552 characters, read twice across about 700 builds.

## Touches
`.agents/skills/beads/` (git-tracked in this repo). Decide in the build whether to delete it or keep it out of Pi's skill list.

## Leaves alone
House skills under `skills/`, `catalog.toml`, the global `~/.agents/skills` links, and other repos.

## How to check
`git ls-files .agents/skills/beads` prints nothing, or a fresh Pi session in this repo no longer lists `beads` among its skills.

## Risk or cost
Low. Nothing in the house set depends on `bd`.

## Visual change
No

## Details
Found by the Pi harness map sk-52z (starting-context research, sk-52z.3).

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
