---
id: sk-nda.12
title: "house-guard: pi's file check asks the guard about the destination only (file_write), after dotfiles dot-qgq is installed"
type: bug
status: closed
priority: 1
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 50. node pi/house-guard/test.ts: 217 cases, new prose cases failing first; live.py refuses the go store and allows notes.md. Published and retired with prepare --self and closeout.py."
---

## Incident
2026-12-14: a pi build's edit to skills/tickets/SKILL.md was refused. Root cause from the dotfiles build (dot-qgq): pi/house-guard/check-file.py hands the edit text to docket-owner.py's writes(); 'tickets/' in the path plus the word 'go' in the text reads as a go-mark write. The dotfiles fix (pull request 58 there) adds file_write(path, cwd), which looks at the destination only.

## Build
Small, coordinator-authored (use 'launch.py prepare --self'): in pi/house-guard/check-file.py replace the writes() call with file_write(Path(request['path']), Path(request['cwd'])) exactly as /home/rpmessner/dev/dotfiles/builds/dot-qgq/report.md says under 'Exact adapter edits'; keep the exception handler and fail-closed behaviour; update the module docstring. Add both repro payloads to pi/house-guard/test.ts: the description line naming 'docket questions, steps, go marks' and a text with the owner flag, each to skills/tickets/SKILL.md -> allow; a write into a checkout's questions/ or steps/ -> still refused.

## Acceptance
- [ ] node pi/house-guard/test.ts passes, new cases failing first
- [ ] python3 pi/house-guard/live.py passes
- [ ] The parked sk-nda.10 build (t170) applies its tickets-skill patch with a normal edit

## Notes
Do not start before the dotfiles coordinator (t16s) says dot-qgq is merged and its main checkout updated: a missing file_write fails closed and would block every pi edit.
