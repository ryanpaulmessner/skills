---
id: sk-nda.3
title: "Rename the preview-owner variable FOREMAN_SESSION"
type: task
status: closed
priority: 3
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 32. DEVSERVE_OWNER wins, FOREMAN_SESSION still accepted, then the OS user; real previews with new-only and legacy-only variables got the right owners; real-service suite 46/46 on the merged branch; the live try-it preview unchanged."
---

Owner, 2026-12-13 (question sk-q-ef8118ccd17f23e0): the foreman skill is renamed to 'tickets' in sk-nda.1; FOREMAN_SESSION keeps its name for now and its rename is filed separately. This is that ticket.

FOREMAN_SESSION sets a devserve preview's owner. It is read by skills/devserve/scripts/devserve and its tests, set in every dispatch launch command and brief, and used in try-it owners (try-it-<ticket>).

## What to build
A new name (for example DEVSERVE_OWNER); devserve reads the new name and still accepts the old one, with the new one winning; dispatch, devserve docs and tests use the new name.

## Acceptance
- [ ] A preview started with only the new variable, and one with only the old, both show the right owner in devserve ls
- [ ] rg FOREMAN_SESSION in skills shows only the fallback read and its test
- [ ] Unit and real-service devserve suites pass
