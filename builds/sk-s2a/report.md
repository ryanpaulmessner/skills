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

**Door:** Two-way for code. A retired chat’s live process cannot be restored by reverting.

**Blast Radius:** Dispatch

**Rollout dependency:** docket-core `src/herdr.rs:73–87,126–132,251` still excludes scratch but not `role=issue-chat` in `Terminal::build`. A working chat can consume capacity and mask a stale claim; idle or blocked chats can look like stopped builds. Launch’s ready/pickup checks, go-state’s stalled board and legacy capacity/ready reads, and orient’s docket claim/pickup results depend on docket excluding this role. The coordinator has notified docket. Verify there with a chat alone and alongside a build before enabling the window action.

## Review notes

- **Standards:** Reviewed against `a7749c10a2e3b5271ab51f7ac96e88a924e9a0ed`. Reused the repo lock and retire plan. Fixed the extra empty-cleanup line caught by `test_quiet_steps`; no outstanding local finding.
- **Spec:** Found a second ticket lookup in `instruct.py` outside the original file list. With t75’s approval, reproduced the ambiguous stop and fixed it; only the build received the interrupt. No app or route changes.
- **Risk:** Fixed headless launch failure printing the whole prompt. Tests verify launch serialization and kill-before-remove after ticket close, preserving other tickets, checkouts and machines. Cleanup uses the launcher lock to drain racing starts. Docket classification remains an external dependency as above. Live far-machine routing, real app adoption and guard enforcement were not exercised (fakes only); chat permissions are instructions, not a new sandbox.
