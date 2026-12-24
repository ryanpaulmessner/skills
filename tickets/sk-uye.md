---
id: sk-uye
title: "Code-review eval: 3 HookProof tests fail on Python 3.9"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-i4k.6
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #259"
stage: "end"
---

## For you
The code-review eval tests pass on Python 3.9 as well as the current Python, like the rest of the house scripts.

## Why now
Found by sk-i4k.6: under `uv run --python 3.9 --no-project python -m unittest discover -s evals/code-review`, 3 HookProof tests fail, also at base ae5a2f2, so it predates that branch. The edit-hook verdicts differ there.

## Touches
evals/code-review/runner.py or test_runner.py (HookProof), whichever is wrong on 3.9; add the 3.9 run to the eval's gate list in its README.

## Leaves alone
The hooks themselves (dotfiles), unless the cause is there; then report it.

## How to check
The command above passes, and so does the current-Python run.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
