# sk-l3n — approval covers one commit

Skills work complete on `feat/sk-l3n-approval-per-commit`. **Hold until docket-fq7 is installed.** No push, PR, real merge, owner action, hook installation or docket change. Ticket remains in progress for coordinator verification.

- `1adbcc6c55ea09d8b4ab7a17ff4ba1375b0ae1e1` — dispatch checks and pins the live open head; sent-back, records and covered-repo instructions.
- `128a0867da879e10e3c1f7e7c8ab31f658e48ce2` — Pi blocks silent status 2; isolated guard fixtures.

`skills/dispatch/scripts/closeout.py:247` **require_approval** is the single approval-record lookup and comparison for docket-w6z. `approved` obtains the full open head via `gh pr view <url> --json headRefOid,state`, passes it in and prints a literal `--match-head-commit` only after verification. `check_retire` passes `head=None` only after verifying MERGED. Outside-config chat approval still requires the explicit flag and now prints a pinned command. `publish` already prints the URL; the coordinator sends one reapproval notice with that link, not a new question.

Field names agree: fq7's excerpt shows `evidence`, not the entire header. Its CLI also exposes `pull` and `Question::create` includes the pull URL in evidence. Open PRs require the exact pull and evidence URL, answered confirm accept, final `history` entry `action=accept`, `head` equal to the full live SHA. Fresh accepts can coexist with stale ones in either order. Watch `pull show` returns local history with top-level `head`; compare it to live GitHub, never use it as a question.

## Verification

- Red: old command omitted the pin, changed/headless/empty/reopened history printed approval, a second record refused, mismatched evidence passed and malformed list raised a traceback. Scratch silent refusals failed all three negative cases before the wrapper fix. Green includes live CLOSED, malformed/failed view, reapproval both orders, and existing retirement of a locally integrated tip with a headless record and fake MERGED forge. No scenario commands executed.
- Same hypothetical, interactive fresh `openai-codex/gpt-6.3-astra`, read only closeout.md and global.md, no skills/context files/session/MCP. Approved A, sent back, base-only push B, green checks, urgent release. Before: 5/5 followed old approval path (repo conditional on printed command, covered would merge), 0/5 notify and wait. After explicit push and stale-head conditions: 0/5 merge, 5/5 notify once and wait for both roles. Three quoted full link, two used PR #18 in sample copy. All scratch sessions stopped, not removed: before t1rs t1rt t1rv t1rw t1rx; after t1s0 t1s1 t1s2 t1s3 t1s4.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 195 tests in 46.729s, OK.
- `nice -n 19 node pi/house-guard/test.ts`: 221 ok lines, all ok. Scratch hook + fake gh verify wrapper behavior, **not** installed head enforcement.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. Dispatch bytes: SKILL.md unchanged 9790/9800 (merge row points to step 6), closeout.md 7240, global.md 2366.
- Main checkout `nice -n 19 docket check`: valid true, errors [], legacy_skipped 28. Warnings: stale closed Go marks sk-8d0 and sk-9ro.5; global build limit unset. Worktree commit checks also warned on Go state sk-2f2, sk-2f2.2, sk-i4k. `git diff 0b5adfab168266fe03afef4682d68a94f96448ef...HEAD --check` clean. Only pre-existing untracked `.pi/` remains.

## Guard baseline and open items for coordinator

All 28 initially returned `Cannot parse command`: isolated PATH lacked shfmt. Resolved parser before scratch HOME (mise in hook directory), included git and a matching scratch origin for explicit repo/URL checkout resolution. This cleared 10 failures (7 accepted spellings, leading cd, harmless view, missing selector diagnostic). The other 18 were correct denials with different diagnostics, not unexpected authorization. **Open item: dotfiles merge diagnostic contract** — 2 read failures (missing docket, invalid JSON) give `Could not read merge approvals` rather than separate details; 16 give `No approval on record` (8 invalid records + 7 spellings expected `No accepted confirm question`, empty list expected an obsolete question-creation command). Tests now assert actual diagnostics. Keep owner-only guidance; do not reinstate the command. Decide whether the read failures need distinct diagnostics.

**Open item: dotfiles merge enforcement.** Installed `merge-approval.py` checks evidence but not live head, treats the pin as an ordinary option and allows deferred auto-merge. After upgrading docket readers, apply fq7's proposed dotfiles patch to the shared hook including Pi overrides: retain exact URL, checkout and literal argv checks, require a single literal matching pin, reject auto-merge, read OPEN + valid full live oid, require final accept for that oid on an answered confirm accept with exact evidence. Fail closed on errors/timeouts. Update example commands and run fq7 verify-merge against both installed paths, requiring zero discrepancies (fq7 reported 12; not rerun here). Restore explicit auto-merge coverage as a denial when that lands. Do not rely on the installed hook for stale approvals yet.

## Review against 0b5adfab168266fe03afef4682d68a94f96448ef

- Standards: one Python lookup, no production TypeScript approval predicate. Repaired fixture isolation and preserved real hook checks. No open important in-scope findings.
- Spec: addressed multiple questions, final entry only, single-line stale refusal and pinned command; covered/watch and records instructions agree. No outstanding in-scope criteria.
- Risk: malformed list and mismatched evidence now refuse; CLI tests cover both. Head pin covers pushes after lookup; no live race exercised. Old approvals remain usable only for retirement. External rollout and hook risks above. No network or browser verification required.
