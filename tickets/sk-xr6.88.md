---
id: sk-xr6.88
title: "design-images refuses a live build's mockups filed as the design question"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-23
closed: 2026-12-23
close_reason: "Merged in PR 348 at 5d5924d; regated and approved at 44d3084"
stage: "end"
---

`closeout.py design-images` refuses any build that isn't a mockups-only design round (`check_design_images`: `require(a.mockups, 'design-images needs a mockups-only design round')`). But `launch.md` → **Visible after launch** lets a running build's own mockups become the design question. Docket requires pinned pr-assets URLs for `--kind design`, so that route has no supported way to pin its pictures. On 2026-12-23, for docket-xg4.42, the docket coordinator committed six PNGs to `pr-assets` and pushed by hand (docket-assets 52c0c7ee).

## For you

Nothing to do. When a build turns out to change something you see and you pick "mockups from this build" as the design question, the coordinator can publish those pictures with the normal command. No hand-pushed picture commits.

## How to check

- `cd skills/dispatch/scripts && python3 -m unittest test_closeout -k design_images`. A build recorded with the "mockups from this build" pick from `launch.py design`, with its PNGs under `.pi/design/<ticket>/…` at its committed head, publishes pinned `Image:` URLs exactly as a mockups-only round does.
- A build without that recorded pick is still refused, with a message naming the pick it needs.
- The owner-name and base-ancestry checks still apply.

## Visual change

No
