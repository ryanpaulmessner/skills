---
id: sk-xr6.45
title: "Answerer worker has no result contract the runner can read"
type: feature
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 292 at c07d3df: answerer result format in the worker file and runner spec, and validate_result.py answerer; five gates passed at the published head. Foreman takes it at a pin bump for rows 15-16."
stage: "end"
---

## For you
The factory runner can tell what an answerer did: answered from a cited source, or filed a docket question for you. Runner rows 14 to 16 can then run in foreman.

## Why now
2026-12-21, foreman coordinator, from the fm-0v5.8 build (runner rows 14-16). factory/workers/answerer/worker.md gives no machine-readable result format, and validate_result.py has only verdict and recovery modes. The runner cannot tell a cited answer from a filed docket question ID. Foreman keeps rows 15 and 16 unavailable until this lands.

## Touches
factory/workers/answerer/worker.md: a result format the runner reads, naming either the cited answer or the docket question ID it filed. skills/dispatch/scripts/validate_result.py: an answerer mode that checks it. Tests. Take the exact contract from builds/fm-0v5.8/report.md in the foreman checkout once that build reports; the brief must quote it.

## Leaves alone
The verdict and recovery result formats. Foreman's runner.

## How to check
A CLI test: validate_result.py accepts a cited-answer result and a filed-question result in the answerer mode and refuses one that is neither. check_factory passes.

## Risk or cost
Small. Blocked on the contract in foreman's fm-0v5.8 report.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: hold released. Foreman's report is in (~/dev/utils/foreman/builds/fm-0v5.8/report.md, 'What blocks the build' item 1 and 'Contracts checked'). It gives no contract to copy: skills designs the answerer result format. The brief quotes those two sections.
- 2026-12-21 user: 2026-12-21 coordinator t5c8: foreman's requested result shape is in the brief's decisions: {outcome: answered, answer, citation} or {outcome: owner, question_id}; the answerer files a text-kind question.
