---
id: sk-xr6.86
title: "instruct.py status --json can't show whether a resume came after its stop finished"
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
close_reason: "Merged in PR 345 at dd8a04d; regated and approved at 512cad6"
stage: "end"
---

## For you

Foreman can check from `instruct.py`'s JSON alone that a resume came after its stop finished, so it can drop its own copy of the instruction note format.

**What happened**

Found 2026-12-22 by foreman's adoption build fm-0v5.23, reported by the foreman coordinator (t5cj); probe output in `~/dev/utils/foreman/builds/fm-0v5.23/report.md`. `instruct.py status <ticket> --json` (sk-xr6.80, PR 335) prints each instruction's `order`, the index of its latest note. Foreman's owner-resume guard (fm-0v5.20) requires the resume's creation note to come after the stop's latest note. A resume created after its stop completed and one created before it print byte-identical JSON (both in `acting` and in `done`), because the row order and `order` can't recover when a row was created.

**Wanted**

- Each row also carries `created_order`: the zero-based index of its creation note in the same note numbering as `order`. `order` stays as it is.
- Document it in `instruct.py`'s docstring with the other fields.

## How to check

- Test with a fake docket: a stop, its done outcome, then a resume prints `resume.created_order > stop.order`; a resume created before the stop's done outcome prints `resume.created_order < stop.order`; the two JSON outputs differ.
- The existing `status --json` tests still pass with the new field.

## Visual change

No
