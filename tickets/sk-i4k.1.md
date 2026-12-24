---
id: sk-i4k.1
title: "Research pass: SkillOpt on the house skills, refreshed for December"
type: task
status: closed
priority: 2
parent: sk-i4k
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-19
close_reason: "Merged in PR 201: research/skillopt.md refresh 2026-12-19. Verdict: paid run stays deferred; first experiment is code-review on 12 seeded fixtures via codex_exec on Codex quota, after scorer/fixtures, a Codex hook proof and a measured quota."
stage: "end"
---

## For you
A fresh research pass on using SkillOpt (microsoft/skillopt) to optimize the house skills. It ends with an updated research/skillopt.md and a clear go or no-go for a first one-skill run. Nothing is trained and no paid run happens in this ticket.

## Why now
Owner chat, 2026-12-18. The last pass (research/skillopt.md, 2026-10-18, SkillOpt source 1a44050, PyPI 0.2.0) is two months old, and the epic (sk-i4k) was deferred on 2026-12-13 as research only. Since then our side has changed. Builds run in agy, Pi and Claude Code on several accounts (map sk-0kq). There is a lesson-ticket stream with recorded corrections. Build reports and loop records now exist for 100+ builds.

## Touches
- research/skillopt.md, revised in place with a dated section, or a new dated report linked from it (per the `research` skill).
- Re-check against the current upstream source and release: what changed since 1a44050 and 0.2.0, whether agy, Pi or Codex can now be rollout harnesses with house hooks on, and gating and cost defaults.
- Which house skills now have a scoreable outcome from records we already keep: lesson tickets, review findings in build reports, fix-round counts in loop records, and gate failures. code-review was the earlier pick; confirm or replace it.
- Cost on today's accounts: which subscription or API account would pay for rollouts and the optimizer. Line this up with map sk-0kq, "Which accounts we have, what each costs, and the order to spend them".
- How an optimized SKILL.md re-enters the repo: a reviewed diff through check.py and catalog provenance, never auto-applied. How adapted or merged skills keep upstream sync working.

## Leaves alone
Skill files, catalog.toml and any paid run. No installs outside a scratch environment, no pushes.

## How to check
The report cites the upstream commit and release it read, answers each question above with evidence or an explicit unknown, and ends with a recommendation: a first experiment with its skill, dataset source, harness, account and spend ceiling, or a reason to stay deferred.

## Risk or cost
Small: reading and writing only.

## Visual change
No
