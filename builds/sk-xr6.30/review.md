# Review: sk-xr6.30 (head 90c7f43, base main fb7df03; coordinator t5c8, 2026-12-22)

Read: the ticket, brief, report, my scope answer (exact moved-from path, finished rows only; Agy worktrees kept), and `git diff fb7df03 90c7f43` (worktree_sweep.py and its tests, loop_record.py, launch.py, closeout.py retire, recovery.md). Gate receipt: seven commands, exit 0 at 90c7f43 (terminal t6h8).

## Standards
No Critical or Important findings.
- Path helpers that launch and the sweep both need (`pi_session_dir`, `moved_from`, `terminal_cwd`, `worktree_rewrite`, `lock_worktree_record`) moved into `loop_record.py` and are reused, so the Pi session directory is computed in one place.
- Minor: `pi_session_dir` now also maps `\` and `:` to `-` and resolves the sessions root. For this machine's POSIX paths the key is unchanged; a symlinked `~/.pi` resolves to the same files.

## Spec
No findings.
- `--move` previews recorded siblings and names each loop, current brief and Pi session it would rewrite; `--apply --move` moves under the loop lock and writes `Worktree` plus a `Moved from:` line.
- Herdr rows are never edited or removed. `terminal_cwd` accepts a finished row only when its cwd is exactly a recorded `Moved from` path; a live row at the old path still blocks (fixtures through real `launch.py` restart and `closeout.py retire`).
- Records in another configured checkout are listed read-only and keep the tree on apply. Worktrees with a stored Agy conversation are kept, with that reason.
- Real preview on skills: remove=0 move=0 keep=12; the move and rewrites are shown in real-Git fixtures. No real `--apply`.

## Risk
- `move_tree` takes every loop lock, rechecks eligibility, runs `git worktree move`, then rewrites Pi session files and the brief, then the loop records, registering an undo for each step; a Python error rolls back in reverse. A process or machine crash between steps is not atomic (the report says so). Acceptable for an owner-run, coordinators-idle migration, which recovery.md requires.
- Pi session files are rewritten (header `cwd`, `parentSession`) and relocated; transcript lines and mtimes are kept. A wrong rewrite would lose `resume` for that build, not its work; the fixture resumes through the real `launch.py`.
- Touches `read_build`/`terminals` in retire and `available`/`earlier_attempt` in launch. Open PRs 323 and sk-xr6.71 touch retire elsewhere; expect a small merge.

Declined to judge: none.

Findings: Standards 0/0/1, Spec 0/0/0, Risk 0/0/0. Verdict: publish.
