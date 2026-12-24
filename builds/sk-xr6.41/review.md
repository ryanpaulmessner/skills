# Review: sk-xr6.41 (head 49d471a, base main 6538341; coordinator t5c8, 2026-12-21)

Read: the ticket, the report, and the `launch.py`, `hc-contract.py` and `launch.md` diff against main. Gate receipt: five commands, exit 0 at 49d471a. No conflict with main.

## Standards
No findings. A fixed `--scratch` flag is the smaller contract the ticket preferred over a `--label` passthrough.

## Spec
No findings. `worker --scratch` adds `--label scratch=1`; without it the argv and receipt are unchanged (CLI test with fake hc). Build terminals and ticket labels are untouched. The hc contract table now covers both label counts on the worker run, and the probe runs both.

## Risk
No findings. Opt-in flag; existing callers send the same argv. Not run against live Herdr.

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/0/0. Verdict: publish.
