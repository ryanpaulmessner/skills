# sk-a1b review

Base: `0ed745c44be2cce37afc36e91c9d4d0e27151288`. HEAD equals base; reviewed the explicitly requested uncommitted diff and new test. No commits. Axes run sequentially, without subagents.

## Standards

Inputs: root AGENTS.md, writing-for-agents, code-review standards baseline. No nested AGENTS.md found.

No Critical or Important standards findings. Cleanup is a read-only adapter over the existing board lifecycle, not a new state machine. Owner removal remains exact-match. Listing failures preserve previews and report unknowns. Skill descriptions are unchanged.

Declined to judge: installed CLI and board lifecycle changes, outside this worktree's allowed scope.

Verdict: Ready on Standards, subject to the final gates.

## Spec

Inputs: sk-a1b brief/ticket; try-it decisions 7, 9–11, 13–15 and acceptance check 8.

- Important, open: `preview-cleanup.py:52` cannot detect a completed push while the ticket remains committed. Foreman's `AgentCommands` show handler returns only repo/id/stage/allowed/history; history reads stage_events, while request completion writes request_events. Push does not transition the ticket stage. The script reports this case as unknown (exit 1), not stale or clean. Foreman needs a read interface exposing push request completion before this requirement can be finished. No invented `pushed` stage or fake request fixture was added.
- Important, upstream: the required post-commit Found a problem loop is blocked by `Foreman.Stage`: request_changes only transitions from in_review. Dispatch now directs coordinators to report that refusal rather than manufacture events. Foreman must allow the intended correction cycle after commit; this worktree cannot change it.
- Fixed during implementation: preview lifetime now belongs to `try-it-<ticket>`, not the builder; screenshot-only cards no longer claim the live card's answer labels. The brief asks for the missing Try it report slots.

Acceptance check 8 uses the explicitly permitted process-boundary stub: build cleanup retains the try-it row; explicit try-it cleanup removes it. No real HTTP preview/window lifecycle was claimed.

Declined to judge: real board push execution and Chrome walkthroughs (forbidden/outside this ticket); fresh-context behavioral repetitions (not run; no subagents).

Verdict: Not ready for full ticket closure. The skills and available cleanup behavior are implemented, but the two upstream contracts above remain blockers.

Summary at initial handoff: Standards 0 findings; Spec 2 Important findings. Both conclusions are superseded by Round 1.

## Round 1

Standards re-review: no findings. Read-only listing preserves exact-owner deletion and fails visibly on unreadable data.

Spec re-review: both requested corrections implemented. Committed is non-stale (exit 0), while closed/abandoned/pr_open/merged/done remain stale. Post-commit fixes use pane input, local report/review and a new commit event accepted from committed, followed by a fresh card. No Foreman changes are needed. Removed the false refusal guidance.

Evidence: `evidence/tests-r1-final.log` (67 tests, OK), `evidence/check-r1.log` (0 errors), clean `git diff --check`. The prior timing flake is retained in `evidence/tests-r1.log`.

Declined to judge: live preview/window lifecycle and real board actions, not exercised in this build.

Verdict: Ready for coordinator verification; no open Standards or Spec findings.
