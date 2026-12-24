## Summary

`coordinator-start <repo> --issue <ticket> --headless --json` starts or returns one local chat for that checkout and ticket. `--focus` uses the app and names the tab `chat <ticket>`. The chat reads only that ticket’s records. Its rules allow notes and questions there and follow-ups quoting the owner’s direct request.

Dispatch excludes issue chats from direct build lookups, including stop requests. Orient lists them separately and flags chats on closed tickets. Retire ends the local chat on `--close`, not `--keep`.

Commits: `77f61af`, `ad453e9`, `bbb1d3b` on `feat/sk-s2a-issue-chat`.

## Evidence

- CLI fakes: two concurrent headless calls made one launch and returned the same `{"chat":{"address":"t9","role":"issue-chat","ticket":"demo-task"}}`. Repeat focus reused t9. Covered scope, remote addresses, invalid tickets and flags, prompt, labels, chat model, launch, report recovery, stop targeting, keep and close. No real chat or coordinator started.
- Rules lookup: the failure to prevent is writing outside the ticket or steering builds. Used an explicit write allowlist and prohibition. Five short answers identified the write categories and rejected launches; one omitted the exact quote requirement. Repeated asking for commands and arguments: 5/5 fresh reads identified ticket-only notes/questions, exact `--owner-request` follow-ups and no launches.
- Scratch terminals killed, left for coordinator removal: t2dq, t2dr, t2ds, t2dt, t2dv; t2dw, t2dx, t2dy, t2dz, t2f0.
- `nice -n 19 python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 436 tests in 288.105s` / `OK`.
- `git diff --check a7749c10...HEAD`: clean. Main checkout `docket check`: valid, warning `sk-3bm: claimed, nothing running`. Commit hooks separately warned about sk-e21 and sk-rsv in this checkout.

## Merge Danger

**Door:** two-way

A retired chat’s live process cannot be restored by reverting.

**Blast Radius:** medium

Every dispatch reader that finds a ticket's build now skips `role=issue-chat` terminals (launch, go-state, retire, stop requests, orient).

**Rollout dependency:** nothing calls `--issue` until docket-tn7 ships the window button, and docket-tn7 also makes docket exclude `role=issue-chat` from builds, so merging this first is safe. docket-core `src/herdr.rs:73–87,126–132,251` still excludes scratch but not `role=issue-chat` in `Terminal::build`. A working chat can consume capacity and mask a stale claim; idle or blocked chats can look like stopped builds. Launch’s ready/pickup checks, go-state’s stalled board and legacy capacity/ready reads, and orient’s docket claim/pickup results depend on docket excluding this role. The coordinator has notified docket. Verify there with a chat alone and alongside a build before enabling the window action.

**Docket contract (docket-tn7):** `coordinator-start <absolute-repo> --issue <ticket> --headless --json`, one JSON object under 4096 bytes, return within 10 seconds (9-second deadline here, including the lock wait), labels and cwd visible by return, unsupported flags exit 2. Covered by `test_issue_docket_wire_contract`, `test_issue_deadline_includes_lock`, `test_issue_deadline_after_run_reports_address`, `test_issue_rejects_oversized_reply` and `test_issue_refusals`. Merged with sk-3bm (merge queue, Git lock): chat removal at retire runs outside the Git lock, like other terminal work; 454 tests pass.

**Not verified:** a real issue chat from the window.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
