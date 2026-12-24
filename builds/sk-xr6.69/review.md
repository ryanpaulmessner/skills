# Review: sk-xr6.69 (head 47c6d66, base main 6538341; coordinator t5c8, 2026-12-21)

Read: the ticket, the brief, the report and the `closeout.py` and `closeout.md` diff against main. Gate receipt: seven commands, exit 0 at 47c6d66. No conflict with main.

## Standards
No findings. One rule (`capture_neutral` + `check_capture_head`) replaces the two exact-match checks and the pending-file exception; no new state.

## Spec
No Critical or Important findings.
- A captured head carries when it is an ancestor of the publish head and the diff between them touches only records, `*.md`, `docs/specs/` and test paths. A captured base must be an ancestor of the current base. The base's own changes are inside that head-to-head diff once publish merges it, so the Before side is covered too.
- Refusals name up to ten source paths and give the replacement `Captured:` line. A rename from source into tests counts as a source removal.
- The two fixtures changed at the coordinator's direction; both still test a refusal, and their old cases are now passing tests.
- Repo override skipped: `x-house` keys are validated in `scripts/check_factory.py`, outside the allowed paths. Acceptable; the default rule covers today's case.

## Risk
No Critical or Important findings. Ancestry plus tree diff decide; the pending file no longer grants anything. Minor: `*.md` anywhere counts as neutral, so a repo whose screens render Markdown would carry a stale capture. Not true of any repo publishing design PRs today.

Findings: Standards 0/0/0, Spec 0/0/0, Risk 0/0/1. Verdict: publish.
