---
id: sk-h4j
title: "launch.py fallback misses a wrapped or trailing-hint 429"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-vce"]
supersedes: []
discovered_from: sk-mav
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR #167 merged: launch.py fallback reads the limit from hc native error msg when the build is in error, and skips Pi /bug hint on the screen path; tests on the exact sk-mav 429 screen and the Codex form. Live check pending the next real Pi limit."
kind: break_fix
---

## For you
`launch.py fallback` recognises a real usage-limit refusal even when Pi prints a hint line after it or wraps a long error over two lines, so a build moves to the next model without the coordinator typing `/model` by hand.

## Why now
2026-12-17, sk-mav's first turn. Pi showed `Error: 429 You've reached your monthly Google AI Ultra allowance in third-party apps. … Learn more:` / `https://ai.dev/connect` / `If this looks like a pi bug, use /bug to send a report to the developers.` `launch.py fallback sk-mav` answered "no current provider limit error; inspect terminal". `model_fallback.refusal()` reads only the last body line, which was Pi's `/bug` hint, and a wrapped error splits across lines anyway. Also, while the build was in `error`, `hc read` gave only the footer ("history is not scrolled in this state"), so the error may not be on the screen the detector reads at all. The coordinator switched the model by hand with `hc keys`. Loop friction: a lesson for sk-vce's detector.

## Touches
`skills/dispatch/scripts/model_fallback.py` (`screen`, `refusal`) and its tests: join wrapped error lines, skip Pi's trailing `/bug` hint, and get the error text when the build is in the `error` state (`hc read` scrollback, or hc's status `msg`, which carried the full 429 text). Keep the guards against quoted examples and prompts.

## Leaves alone
The fallback list, limit marks and the switch itself.

## How to check
Unit tests on the exact screen above (hint line, wrapped URL) and on the Codex single-line form `Error: Codex error: The usage limit has been reached`; a quoted example is still refused. Live: the next real limit moves the build with `launch.py fallback`.

## Risk or cost
Low. Detection only.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 user: Coordinator self build (launch.py go --self) in ~/dev/utils/fallback-detect, branch fix/sk-h4j-limit-detect, commit acaccd6; gates running, then publish.
