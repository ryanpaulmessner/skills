---
id: sk-nda.19
title: "dispatch Wake-ups: the '[docket] <repo> #<n> sent back' line means send the work back, never approve or merge"
type: task
status: closed
priority: 2
parent: sk-nda
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-14
close_reason: "Merged in pull request 59. Fresh sessions 5 before / 5 after: after, 5 of 5 read the sent-back record first, sent failed checks to the build, merged the base for a conflict, kept the approval and never merged on the line or filed a question. Dispatch SKILL.md 9,788 of 9,800 bytes; check.py budget unchanged. No real send-back has happened yet."
---

## Incident
2026-12-14, heads-up from the docket coordinator (t1): docket pull request 102 (not yet merged) adds a notice. When the owner clicks 'Send back for a fix' on a failing or conflicting pull request card, the repo's coordinator receives one line: '[docket] <repo> #<n> sent back: <conflicts with BASE | checks failed: A, B> at <sha>. Run: docket pull sent-back <url>'. The dispatch Wake-ups table has no row for it, so a coordinator would have to guess.

## Build
- Wake-ups table (dispatch SKILL.md) and closeout.md: read the record with the command the line names; for failed checks send the work back to its build as a fix round (or reopen the build per recovery.md if its terminal is gone); for a conflict merge the base into the branch at integration, resolve a small conflict yourself or send a large one back; rerun the gates; push with closeout.py publish. It is not an approval and not a request to merge.
- Describe only what the installed docket does: wait until docket pull request 102 is merged and installed, then read 'docket pull --help'.

## Acceptance
- [ ] Fresh sessions before and after, 5 each: given the line, the session reads the record and sends work back or fixes the conflict, and never merges or files a question
- [ ] check.py within budget; dispatch SKILL.md under 9,800 bytes (9,744 now: something else may have to move to a phase file)

## Notes
- 2026-12-13 user: Installed (docket pull request 102), confirmed by t1 from the binary: line is '[docket] {repo} #{number} sent back: {reason} at {sha}. Run: docket pull sent-back {url}'; reason is 'conflicts with BASE', 'checks failed: A, B', or both joined with a comma; sha is the short head commit. Read: 'docket pull sent-back [URL] [--json]' (no URL lists all, newest first). Records are local, one per pull request and head commit, never approvals: 'docket pull show <url>' still reports unapproved unless separately approved; an approved pull request that later fails can be sent back and its approval stays on record.
