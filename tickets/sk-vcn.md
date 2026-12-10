---
id: sk-vcn
title: "design-pack: prove every Mermaid block draws in the board Mermaid before the pack is shown"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-10
closed: 2026-12-10
close_reason: "check-mermaid.cjs added and made a hard gate in the design-pack skill; it found both faults in the Open Factory pack and passes 8 of 8 after the fix"
---

Found 2026-12-10. A design pack for the Open Factory Spec draft froze Ryan's Firefox tab on the board. Two faults, both in blocks the Mermaid CLI (12.2.0) accepted: a tilde in an erDiagram attribute comment hangs the board Mermaid 11.4.1, and a second colon in a stateDiagram-v2 transition label is a parse error there. The skill told the author to mark a changed column with a tilde, and let the author read a block for syntax when the CLI could not run.

Change: scripts/check-mermaid.cjs draws each block headless with the board Mermaid build and a time limit for each block. The skill makes exit 0 a hard gate, removes the read-it-again fallback, and replaces the tilde mark with the words changed column.

Evidence: the checker reported HANG on the erDiagram and a parse error on the state chart of the first pack, and 8 of 8 ok after the fix.
