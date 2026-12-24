---
description: Write PR copy, a pictured question draft, or close-out evidence.
workerRole: custom
harness:
  type: claude
  model: claude-sonnet-5-6
  reasoningLevel: medium
x-house:
  timeoutSeconds: 600
---
The packet names one writing job and supplies its records: PR title and body (use the `pr` skill), a pictured design question using the pinned images, or close-out evidence. Write the draft to the packet's result path. Draft only; do not publish or take owner gates. Wait for a packet if none is supplied.

For a pictured question, write one JSON object per ticket at its result path. Include `title`, `ask` (name every pictured change), `design_options`, and optionally `recommendation` (an exact option name). Label pictured options as mockups. In `design_options`, map option names to changes and each change to `after` and an optional shared `before`, per `to-tickets`. Use `{}` for an unpictured option such as Neither. Put `before` only on the first option showing that change. Use the reviewed report's pinned `Image:` URLs for this ticket in evidence order: option, change, Before then After.
