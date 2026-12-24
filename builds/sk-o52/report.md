## Summary

Tickets: sk-o52

```text
stop → hold --waits-on instruction:<stop id>
resume done → release only if that target still matches and no binding stop remains
go-state → use Docket's stalled board without filtering by reason
```

Commit: fb72ea244a30726e8aa64faa84724880acb75d5d

## Evidence

- **Before:** `test_stop_holds_without_owner_step_until_resume` got `rescope` instead of `instruction:a43fa1f61213`. `test_stop_uses_docket_board_without_reading_holds` exited 1 instead of 4 when the extra hold lookup failed.
- **After:** Both pass. Editing the reason does not block release; changing only the target preserves the replacement hold.
- Scratch Docket, isolated HOME and XDG config/data: backdated the hold timestamp 90 minutes. `docket step list --json` returned `[]`; `go-state.py` exited 4 with an empty board, no stale holds, attention, outside marks or reports. `docket release probe-dc9` left `{}`.
- `nice -n 19 python3 scripts/check.py`: 68 skills, 0 errors. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 465 tests in 413.638s, OK (first run exceeded the 300s tool timeout). Main checkout `docket check`: valid, 0 errors.
- No Try it or screenshots: internal dispatch behavior only. No test terminals started.

## Merge Danger

**Door:** two-way. Requires Docket with instruction targets. Old owner and re-scope holds are not auto-released on resume; check and release those manually. A rollback likewise needs manual release of outstanding instruction holds.

**Blast Radius:** dispatch

## Review notes

Against 74eb78955ffd4b0197d151c81754a065e8f89a85:

- **Standards:** No findings. Existing instruction transitions and checkout lock unchanged; tests exercise the CLIs.
- **Spec:** No findings. Removed stop-specific filters on both paths. Only legacy board reconstruction still reads holds for general waiting and stale checks. Binding stops still gate submission and resume.
- **Risk:** No new findings. Real Docket accounted for the aged hold; fake CLI tests prove target matching. No live build was interrupted. As before, listing and releasing are separate commands; concurrent external hold replacement between them was not tested.

## JSON shapes

For dotfiles: no new fields observed. `waits_on` is a string with a new value, not an object. The stalled ticket is `held` with a reason, no target or instruction ID field. The scratch repo had no PR read. Exact aged probe:

`docket hold --list --json`
```json
{"probe-dc9":{"reason":"Scratch stop","waits_on":"instruction:012345abcdef","by":"t2h1","at":"2026-12-17T15:49:56.869269871Z","approved_at":"2026-12-17T17:19:56.861755029Z"}}
```

`docket stalled --json`
```json
{"board":"empty","stale_holds":[],"finished_epics":[],"go_outside_queue":[],"needs_design":[],"needs_attention":[],"skipped_builds":[],"unreported":[],"unreported_reason":null,"tickets":[{"id":"probe-dc9","title":"Probe","accounted":{"kind":"held","reason":"Scratch stop"}}],"skipped":["Pull request read skipped."]}
```
