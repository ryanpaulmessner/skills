---
id: sk-ap4
title: "Restart a build that failed at startup without editing its loop"
type: bug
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
close_reason: "PR 143 merged: launch.py restart retries an untouched build after a failed start, optionally on another model, appending restart lines to the loop; go, start and restart refuse a provider pi lists no models for. 413 tests pass. First real use: restart sk-e21."
---

## For you
A build that fails at startup, before doing anything, can be started again with the launcher, without anyone editing its loop record by hand.

On 2026-12-17 sk-e21 launched on a model pi has no login for on this machine ("No API key found for anthropic"). The session was idle at turn 0; `/model` sent to it was taken as a prompt and failed the same way. I removed the terminal (worktree untouched). Then:
- `launch.py start sk-e21` refuses: "already attempted".
- `launch.py round sk-e21 --from <file>`, the lifecycle's path for a gone terminal, refuses: "inspect mismatched round paths: builds/sk-e21/brief-r2.md, builds/sk-e21/report.md", because round one never wrote a report, so docket's next report path is still report.md.
- Removing the launch lines from loop.md by hand was refused by the session's safety check, correctly: it erases the record of the failed launch.

Fix in `launch.py`: a launched build whose terminal is gone and that never wrote a report can be restarted: by `round` (pairing brief-r2 with the report path docket gives) or by `start` with an explicit flag that records the restart in the loop. It also lets the model be changed for the restart, recorded in the loop, instead of a hand edit (I edited the Model line of sk-e21's loop by hand to openai-codex/gpt-6.3-astra and noted it). Pick one way and say why.

Also: `launch.py go` should refuse a model whose provider pi has no login for on this machine before it starts the terminal (`pi --list-models <provider>` lists none).

## How to check
In a scratch repo: a launch whose fake terminal goes away at turn 0 with no report is restarted with one launcher command, on a different model, and the loop keeps both attempts. `go` with a provider that lists no models refuses before starting anything.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
