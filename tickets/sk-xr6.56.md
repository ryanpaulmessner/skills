---
id: sk-xr6.56
title: "A startup fallback after a design round logs no stage, so the log stays at design to the end"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-xr6.49"]
related: []
supersedes: []
discovered_from: sk-xr6.49
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 307 at 7681be3: startup fallback after a design round logs design to build; finding D closed, known-findings empty; seven gates passed at the published head."
stage: "end"
---

## For you
When a real build that follows a design round fails to confirm startup and `launch.py fallback` continues it on another model, its stage log moves on like any other build. Today the fallback logs nothing, because `FACTORY_STEPS` has the startup-fallback row only for a build at prepare. The log stays at design through publish, Approve, merge and retire, and `review-start` refuses the build.

## How to check
- Replay from the stage-log skill: `replay.py prepare "launch design round" prepare "startup fallback" publish published approved merged retired` logs nothing after prepare -> design today; after the fix it logs the build's stages.
- The stage-log check no longer lists the three `log says design` lines; they leave `known-findings.txt`; mutants all caught.
- Found by the owner's model maintenance pass on 2026-12-21 (finding D); introduced by d727811 (sk-e7g).

## Visual change
No
