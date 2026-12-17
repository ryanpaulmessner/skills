## Summary

On every wake-up a coordinator now either builds or holds each approved ticket in the same turn, so the owner's window never shows approved work as unclaimed.

```text
on(wake-up, including each "[docket] ready: <ids>")
  for each id in docket ready --go --json
    buildable and capacity allows -> launch, terminal labelled ticket=<id>
    only Ryan can do the next step -> docket hold <id> --reason "Run <command> and report <result>" --waits-on owner
    waits on an open ticket        -> docket hold <id> --reason "..." --waits-on <ticket-id>   # expires when it closes
    one build carries two tickets  -> label the primary, hold the other --waits-on <primary>
    re-scope, or no ticket to wait on -> docket hold <id> --reason "..."
  finish: recheck pickup; none may be unclaimed
```

- `dispatch`: the rule lives in the Go queue paragraph; the Wake-ups table points to it; holds replace `docket stage` as the wait marker.
- `orient`: reports `pickup` and hold reasons per approved ticket and lists unclaimed ones under Needs you; it still records nothing.
- `go-state.py`: no longer lists a ticket that has a live labelled build as a hidden Go mark; unknown running state exits 1.

Also carries the coordinator's pending ticket, question and brief records.

## Evidence

- **Before:** given a ready line with one buildable ticket and one that needs a step from the owner, 5 of 5 fresh sessions launched the first and asked about the second in chat; 0 of 5 recorded a hold.
  **After:** with the new text and the same prompt, 5 of 5 launched the first and ran `docket hold app-2 --reason "Run ./device-check ..." --waits-on owner`.
- Scratch-repo probe of docket's behaviour: an owner hold shows `"pickup":"waiting_on_you"`; a hold on a closed target is refused; closing the target clears the hold; a hold on a blocked ticket is refused (so blocked Go marks keep their own paragraph).
- `go-state.py` regression test failed before the fix (`['a-1', 'a-3'] != ['a-3']`) and passes after.
- Coordinator rerun on the branch after merging main: dispatch script tests OK; `python3 scripts/check.py` 0 errors.
- No Try it section: skill text and a helper script; the effect shows at a coordinator's next wake-up.

**Not verified:** no real launch or hold was made by the test sessions (dry runs). One scenario was tested; capacity-limited holds were not.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

Text every coordinator loads. A coordinator on an older docket without `hold` would get an unknown-command error and should report it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
