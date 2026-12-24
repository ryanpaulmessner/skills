---
id: sk-0kq.8
title: "Credit fallback: resume skips a limited model, and fallback accepts a build stopped on the credit error"
type: bug
status: closed
priority: 1
parent: sk-0kq
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #250: a credit-limited build resumes on a fallback model only after docket grants the resume, through the shared resume path."
stage: "end"
---

## For you
When Anthropic credits run out, dispatch moves builds to the fallback model with no hand steps. Today two paths still need a person: resuming a build reruns its recorded Anthropic model, and fallback refuses a build that already stopped on the credit error.

## Why now
Seen live on 2026-12-19 by docket's coordinator after credits ran out (sk-v2t's fallback). (1) launch.py resume relaunched docket-nwi.13 on its recorded anthropic/claude-opus-5-5 although every anthropic model was marked limited, and it failed at once. (2) launch.py fallback refused the stopped build ('inspect stopped build'); every credit failure arrives that way, since the turn errors and stops. The coordinator switched by hand with /model and loop_record update.

## Touches
skills/dispatch/scripts/launch.py (resume picks the next unlimited model like restart; fallback accepts a stopped pi build whose native error is a known limit or credit message), its tests, models.md.

## Leaves alone
The fallback order and the limit marks themselves; other stop reasons still need inspection.

## How to check
Tests: resume with a recorded model that is marked limited starts on the fallback model and records the switch; fallback on a stopped build whose native error is the credit message switches and continues; fallback on a stopped build with any other error still refuses.

## Risk or cost
Small.

## Visual change
No
