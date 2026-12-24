## Summary

Merged `3032fae` in `bf4b06e` and PR #147’s `0d0b005` in `0fbff55` (normal merges). Resolved `closeout.py` by keeping queue/approval output quiet and reporting issue-chat removal only when a chat was removed. Chat cleanup runs after ticket close, outside `ask.git_lock` like the other terminal work, still serialized with the launcher. Kept the queue, hand-over, approved_at support and build filters.

`536086b` adds a nine-second deadline for headless `--issue`, bounded output and exit 2 for unused coordinator flags. No change to interactive focus.

## Evidence

`test_coordinator_start.py` contract coverage (all issue invocations have a ten-second test timeout):

- `test_issue_docket_wire_contract`: absolute repo + `--issue <id> --headless --json`, exit 0, exact compact JSON under 4096 bytes, empty stderr. One background chat, live local t9, root cwd, matching role/ticket, repo space, no scratch. Last call is `hc get`; no first-turn wait, read, send or interrupt. No build or owner-chat start.
- `test_issue_start_and_reuse`: concurrent calls launch once; repeat returns the same address. Checks coordinator space, prompt, chat agent/model and app focus/tab. `test_issue_local_repo_only` skips remote chats and scoped coordinators.
- `test_issue_rejects_unverified_launch`: rejects finished, wrong cwd, remote address, scratch, wrong ticket/role and empty space. `test_issue_refusals`: unknown, closed and malformed tickets; incompatible and unknown flags exit 2 without launch.
- `test_issue_deadline_includes_lock` and `test_issue_deadline_after_run_reports_address`: blocked flock and blocked verification exit nonzero before ten seconds with empty stdout and one timeout line. After run the message includes t9; labels were supplied in the run itself. `test_issue_rejects_oversized_reply` and `test_issue_headless_failure_does_not_print_prompt` cover the output cap.
- `test_closeout.py`: `test_close_removes_only_local_issue_chat_after_close` reproduced lock contention before the fix and now acquires `.git/objects` nonblocking during both kill and rm. `test_hand_over_ignores_issue_chat_as_repo_peer` confirms the existing coordinator role recheck skips a chat even when `ls` listed it as a coordinator; both sends went to t5, none to the chat.

Final gates: `nice -n 19 python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`; `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → `Ran 454 tests in 284.650s`, `OK`. No unmerged paths or conflict markers; `git diff --check` clean against `a7749c10` and `0d0b005`. Main checkout `docket check` valid, unrelated sk-4x9 stale-claim warning. No scratch sessions started this round.

## Merge Danger

**Door:** Two-way for code. Retiring a live chat ends its process.

**Blast Radius:** Dispatch

Docket’s checkout still excludes scratch but not issue-chat in `crates/docket-core/src/herdr.rs:75`. Capacity, stale claims, ready pickup and stalled board results still depend on docket’s separate fix. No change to that repo.

## Review notes

- **Standards:** Kept the retire plan and separate checkout/launcher locks. Fixed the empty cleanup output conflict and restored the existing resume failure fixture after the first suite exposed an extra `1` in fake stderr.
- **Spec:** Both main commits are ancestors. Corrected unused flags and the previously unbounded wait and error output. Peer discovery already filters `role=coordinator` at list and get; covered by regression test, no production change needed.
- **Risk:** Verified the lock boundary and deadline with real subprocesses and fake commands. A timeout during `hc run` before it returns an address cannot identify the terminal; retry looks up by role, checkout and ticket. No live app, far-machine route or real chat exercised per brief. No outstanding skills changes.
