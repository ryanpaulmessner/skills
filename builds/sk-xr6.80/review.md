# Review: sk-xr6.80 (head 313dd95, base 39dc0b6; coordinator t5c8, 2026-12-22)

Read: ticket, brief, report, the diff (instruct.py, test_instruct.py, SKILL.md).

## Standards
No findings. `ticket_status` reuses `notes`, `show` and `binding_stops`; no new parsing, no writes.

## Spec
No findings. Seven fields per row in note order; `[]` without instructions; `binding` turns false after a resume is done; prose resume reports `ordinary`, matching the `kind` property as decided. Minor, not blocking: `status` takes an instruction id without `--json` and a ticket id with it; documented in the help and docstring.

## Risk
No findings. Read-only; the human `status` output is unchanged and tested exactly. Touches neither `outcome` nor `release_resumed`, so it does not overlap sk-xr6.76.

Findings: Standards 0/0/0, Spec 0/0/1, Risk 0/0/0. Verdict: publish.
