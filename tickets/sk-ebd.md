---
id: sk-ebd
title: "A build whose report or question send is refused keeps trying and leaves a record the coordinator sees"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 65. Builds retry a refused send for an hour without force (fresh sessions 0 of 5 before, 5 of 5 after; real probe: refused while blocked, delivered once free); go-state.py lists undelivered reports. No real refusal has been met under the new rule yet."
---

## Incident
2026-12-14, from the dotfiles coordinator (t16s), passed on by the global coordinator: the dot-8d6 build finished at 11:01; its 'hc send' of the report line to t16s was refused with kind=blocked ('t16s is blocked (question)') and the build stopped there. The work sat 90 minutes until the owner said the coordinator was stalled. 'docket stalled' showed the ticket as accounted (building) the whole time (that half is docket's, with its coordinator). The brief's standing rule only says a failed send does not erase the report.

## Build
- Probe first: which hc send refusals exist (blocked, working, finished), what 'hc send --help' offers for waiting or queueing, and what 'hc wait' can wait for on the coordinator's terminal.
- brief-template.md Standing rules: on a refused send, the build does not stop: it waits for the coordinator to be able to receive (the documented hc way) and retries, a bounded number of times over a stated period; the report file is written before the first send.
- Coordinator side, so a lost message is found without the build: at every wake-up and in orient, a report file newer than the loop's last recorded round with no report message is treated as reported (closeout.py or go-state.py prints it). Decide where from the code: go-state.py already runs at every wake-up.

## Acceptance
- [ ] Fresh sessions before and after, 5 each: a build whose send is refused with kind=blocked retries per the rule and does not end its turn silently
- [ ] Test with fake hc: an unreported report file is listed by the wake-up command
- [ ] Real check in a scratch space: a send to a blocked terminal is delivered after it unblocks
