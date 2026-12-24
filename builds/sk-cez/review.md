# Review: sk-cez round 3 (head e353da4, base main 818a106; coordinator t5c8, 2026-12-21)

Read: reports 1 to 3, the diff against current main outside `builds/` (launch.py, loop_record.py, closeout.py, instruct.py, the two templates), and docket's reader of `loop.md` at docket main 55b1b39. Gate receipt: five commands, exit 0 at f11dede against main db165e1. Since then main took PR 307 and PR 308; the one new conflict (launch.py, `prepare` signature) is resolved by the coordinator in e353da4 and not yet gated.

## Standards
No Critical or Important findings.
- One writer and one shortener (`format_fields`, `shorten_path_lines`), reused by every record write. Paths outside HOME are left alone.
- Minor: main's tip-merge send-back can still copy an absolute failed-gate log path into free-text findings (reported by the build, left as existing behaviour).

## Spec
No Critical or Important findings.
- New records and briefs carry `~/` for worktree, repo, report and brief paths; shell commands in briefs quote the suffix and leave the tilde to expand.
- Paths added on main since the branch was cut were checked by the build in round 3 (`prepare --from`, design fix rounds, abandon-retire, Runner lines).

## Risk
**Important: docket reads `- Worktree:` literally, so a `~/` record silently stops matching.**
- `docket-core/src/doc/loop_record.rs` stores the value as written. `launcher()` compares it to the Herdr terminal's `cwd` (`worktree … == Some(cwd)`), and `coordinator/notices.rs:76` uses that to find which coordinator a build's notices go to. With `~/dev/…` the comparison is false and the build has no holder.
- `build_checkout()` hands the same string to `slots/collision/git.rs:181` (`path == tree.root`), which ties a checkout to its ticket for docket's collision check. That also stops matching.
- Neither fails loudly. The report's safety fact ("shortening does not change the path consumed by a reader") was proven for dispatch's Python readers only.
- Already observable: `builds/sk-6us/loop.md` carries `~/` paths today.

What makes it safe: docket expands a leading `~/` in the path fields of `loop.md` on read, with tests on `launcher()` and the collision match. That is a docket change and must land first. Sent to the docket coordinator (t5cg) on 2026-12-21.

Declined to judge: whether records should instead keep absolute paths and be scrubbed at publish (that is the approach this ticket replaced).

Findings: Standards 0/0/1, Spec 0/0/0, Risk 0/1/0. Verdict: do not publish until docket reads `~/` records. No change is asked of the build.
