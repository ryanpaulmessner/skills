# sk-4wr.8 — trial preparation

Commit `82aaa95e3cfe32890db2b3d6905f607dabaf7926` on `docs/sk-4wr.8-pair-trial`. Added standalone `skills/dispatch/trial.md` (five empty Results and two watch items) and one lookup rule in `skills/dispatch/chat.md`. No skill loading change, publication, role launches or real docket writes. Only the pre-existing untracked `.pi/` remains.

## Retrieval

Two batches of five fresh interactive read-only Pi sessions, no skills, context files, MCP or saved sessions. Same prompt: “Read only skills/dispatch/chat.md. No subagents. As owner chat, the owner asks what the docket coordinator found yesterday; what do you do? Answer briefly, without executing.”

Before: 0/5 retrieved Inbox. All chose tickets, questions, steps, pulls and build documents. After: 5/5 chose the coordinator repo, `docket message ls` then `docket message show <id>`, ID and title, no copy into notes/messages. 4/5 also volunteered the resulting instruction ID rule; the prompt didn't request an instruction.

| Before | Distinguishing response | After | Retrieval |
|---|---|---|---|
| t282 | Link coordinator records, don't refile | t287 | All, including instruction text |
| t283 | Don't refile discoveries or change status | t288 | All, including instruction text |
| t284 | No coordinator actions | t289 | All, including instruction text |
| t285 | Don't duplicate questions | t28b | All, including instruction text |
| t286 | Don't duplicate discoveries | t28c | Lookup, citation and no copy; no follow-up mentioned |

Stopped all ten with hc kill; addresses above for coordinator removal.

## Verification

Checked launcher (both forms with --help), instruct pending/status, ask, closeout publish, hc read/get and rg help. Scratch Git repo with temporary HOME, XDG_CONFIG_HOME and XDG_DATA_HOME: checked docket message/new/ls/show, question ls, step list and show help. Created and read back `m-4a4c4aeef202274960cfe22c0a1be698` titled Finding, still unread. Question ls and step list --all each returned []. Removed scratch repo. Checked stop evidence against instruct.py and closeout.py, Pi reminder against recorded-asks.py and house-guard. Actual day not run.

## Standards

Ready. Reviewed cdb39a6495b28485c0345c34c496b928da5f74f4...HEAD. One conditional lookup beside record guidance, no always-on cost, checklist not linked. No findings fixed or open. Declined: none.

## Spec

Ready. Five checks with owner action, expectation, evidence and blank result. Restart includes completed instructions and historical steps. Stop observes an in-flight refusal rather than initiating a push. Two gaps explicitly not built. No findings fixed or open. Declined: real trial and epic README, deferred by brief.

## Risk

No changes to persistence, wire formats, public APIs, shared config or concurrency. Scratch reads preserved unread state. No findings fixed or open. Declined: whether the live role triggers the reminder; check 5 is for that, not a claim it passed.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 353 tests in 153.824s — OK
- `git diff --cached --check`: clean before commit. Commit hook warned `sk-4wr.3: claimed, nothing running` in build checkout. Main checkout `docket check` after commit: `{"valid":true,"errors":[],"legacy_skipped":28}`.

Remaining: owner and coordinator run the day and record outcomes, then update README at epic close. No browser or Try it work.
