---
name: research
description: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
---

<!-- house: adapt; from: mattpocock:skills/engineering/research@49dd158 -->

Spin up a **background agent** to do the research, so you keep working while it reads.

Its job:

1. Investigate the question against **primary sources** (official docs, source code, specs, first-party APIs), not a secondary write-up of them. Follow every claim back to the source that owns it.
2. Write the findings to a single Markdown file, citing each claim's source.
3. Select `$TICKETS` per the `tickets` skill. Save ticket findings to `$($TICKETS doc path report <id> --next)`, or unticketed findings to `$($TICKETS doc path note research <slug>)`. Give the agent the resolved absolute path.
4. A `wayfinder:research` ticket is not closed when its findings are written. The reporting build runs `docket review report <id> --note <path>` and the owner's Accept closes it (`dispatch` → `closeout.md`, **Research results**).
