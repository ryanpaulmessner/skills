---
id: sk-te6
title: "Publish check and to-tickets accept docket's named before/after design options"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 99 (10e96cc); check.py clean and 244 dispatch tests pass on merged main."
---

## For you
Design questions can be filed with one shared Before picture per change and one After per option (docket's new grid card), and a build made from such a pick still publishes. Today our publish check would refuse it.

## Why now
Docket coordinator t1fx, 2026-12-15: docket-u7y (your pick 'Grid') is about to be published. It changes 'question new --kind design --design-options' from a list of picture URLs per change to named sides: {"Blue":{"badge":{"before":"OLD","after":"BLUE"}},"Red":{"badge":{"after":"RED"}},"Neither":{}}. Old lists keep working, so nothing breaks at docket's merge, but closeout.py check_captures requires a non-empty list per change and would refuse the first build whose question uses the new form. I asked t1fx to keep filing lists until this is merged.

## Touches
- skills/dispatch/scripts/closeout.py check_captures (the design_options loop): accept per change either a non-empty list of URLs (old) or an object with required 'after' and optional 'before', both non-empty strings, no other keys; one question never mixes forms; an option may be empty only when it is not the approved one (as today)
- skills/dispatch/scripts/test_closeout.py, test_launch.py fixtures: both forms
- skills/to-tickets/SKILL.md step 2 and its reference: file the new form: the optional before once per change (on the first option), each option's required after, never copy the Before; new screen omits before; same fixture, state, width and capture path on both sides; 16-picture cap and one origin unchanged. Remove the instruction to copy Befores.
- skills/tight-spec, skills/pr, skills/dispatch/closeout.md step 3 and the design round brief text: only where they state the old list form
- Check whether the design round's '[ticket images]' report format and 'closeout.py retire --design-round' image proof depend on the list form

## Leaves alone
The design gate's rules (label, live pick, proposal id). Answered questions in the old form: they keep publishing.

## How to check
- Tests, failing first: a pick filed in the new form publishes; a change with no 'after', an unknown key, a non-string, or mixed forms in one question is refused; old-form tests unchanged.
- A scratch-store check of the exact JSON against docket's build of docket-u7y if t1fx provides the binary (scratch repo, temporary HOME only).
- unittest discover and scripts/check.py pass.

## Risk or cost
If this lands late, the first new-form design build cannot publish. If the two forms are read loosely, a question with a missing After could pass.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
