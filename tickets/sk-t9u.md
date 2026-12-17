---
id: sk-t9u
title: "Coordinator loop: launch, close-out and record keeping are commands, not hand-typed steps"
type: epic
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "All five children closed (pull requests 40 to 45). A build is launched with launch.py and closed out with closeout.py (both used for real on sk-t9u.4), sync-main.py levels the main checkout, and dispatch SKILL.md is 9,736 bytes with four phase files. README updated in pull request 46 (Find a build names the commands; Publish names the approval screen)."
---

## Goal
A coordinator's own loop is cheap and hard to get wrong. Today (2026-12-13) this repo's coordinator closed out about twenty builds by hand: each launch was a hand-written brief and each close-out about a dozen typed steps, and the hand-rolled parts are where its mistakes came from. Found by self-hosting the skills; every child names the incident it comes from.

Close the epic when a build can be launched and closed out with one command each and the dispatch skill is short enough to stay loaded.
