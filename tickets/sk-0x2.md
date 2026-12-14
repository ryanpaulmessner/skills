---
id: sk-0x2
title: "pr skill: embedded before/after screenshots for UI changes"
type: task
status: closed
priority: 3
parent: sk-2f2
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "Private repo checked 2026-12-14: form-engine (PRIVATE) pull request 51 (fe-djr.13, merged) embeds three captures by full commit SHA on its pr-assets branch; the first file exists at that commit (dark-note-out.png, 92,780 bytes) and GitHub's rendered body carries them as img tags. Fourteen form-engine pull requests carry such embeds. Public half was proven on docket pull request 50. Not done: viewing the page in a signed-in browser."
---

Ryan, 2026-12-13: "I'd like to see more screenshots in PRs, especially when there's UI changes". The pr skill now requires embedded before/after captures for any change the user sees, committed to the branch and embedded by commit SHA.

## Acceptance
- [ ] pr skill states the rule and how to embed
- [ ] The next UI pull request (docket-dnc.30.5) shows embedded captures that render on GitHub; check a private repo too

## Notes
- 2026-12-13 user: Coordinator check 2026-12-13: docket pull request 50 (docket-dnc.30.5, public repo) has six embedded before/after captures by commit SHA on pr-assets; the first URL returns HTTP 200. Lines 1 and the public half of line 2 hold. Left: the same in a private repo; form-engine (private) has no pull request with captures yet.
