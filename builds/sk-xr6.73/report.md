# sk-xr6.73 — Partial: blocked on docket's contract

Stopped before implementation as the brief directs. Docket's published v1 contract does not list fields dispatch already reads at base `93499b8d1dd441b7418e9c75b37b964848dd0b43`. No code, links, or declaration changed. No commits.

## Evidence

Compared `launcher_fields` in docket's `builds/docket-nwi.35/report-r2.md` with these reads in the skills worktree:

| Missing from v1 | Existing reads |
| --- | --- |
| `capacity.waiting` and row fields `job`, `ticket` | `skills/dispatch/scripts/go-state.py:412–417` suppresses reports for tickets with a waiting `fix_round`. Correction to my initial Herdr message: the read starts at line 412. |
| `capacity.launching` and row fields `ticket`, `admission` (uses `id`) | `skills/dispatch/scripts/launch.py:1598–1601` identifies in-flight launches; `:1689–1692` also checks these rows before dropping a local receipt. |
| `capacity.granted[].admission` | `skills/dispatch/scripts/launch.py:1536–1542` and `:1682–1684` use the admission identity; `:2753–2756` reads the admission tip for `repin`. These reads already exist at the brief's base. No new `slot redeem` work is proposed here. |

`docket contract --json` on this machine exited 2: `error: unknown command 'contract'. Did you mean 'docket branch'?` The ticket's live declaration check is for after a compatible docket install. The new dry-run diagnostic is unverified because the checker was not added.

`git status --short --branch` showed a clean worktree, `git rev-parse HEAD` matched the brief's base, and `git diff --exit-code 93499b8d1dd441b7418e9c75b37b964848dd0b43...HEAD` exited 0 without output. No tests or final gate ran: the stop condition was reached before editing. No test or gate terminals were started.

## Review notes

- **Standards:** No diff to review.
- **Spec:** Open blocker: an honest declaration cannot pass against the published field list. Resume after `docket-nwi.41` publishes the missing reads; do not drop the reads or omit them from the check.
- **Risk:** No persistence or rollout change was made. Ignoring these gaps could certify dispatch despite relying on unlisted fields for report suppression and launch reconciliation.
