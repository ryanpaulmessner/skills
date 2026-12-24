# Review: sk-xr6.86 (head 87fe7be, base 9f532f2; coordinator t5c8, 2026-12-23)

Small. Read: ticket, brief, report, the diff (instruct.py, test_instruct.py).

## Standards
No findings. One field set by the existing parser at the creation note.

## Spec
No findings. Each `status --json` row carries `created_order` in the same note numbering as `order`; `order` is unchanged. The test that went red with identical JSON now shows `created_order` 3 > 2 for a resume after its stop finished and 1 < 2 for one before.

## Risk
No findings. Additive JSON field; row order, binding and the text output are unchanged. `instruct.py` also changes in sk-xr6.65 (queued); expect at most a small merge.

Findings: 0/0/0 on every axis. Verdict: publish.
