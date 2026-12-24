## Recovery

### Interrupted redemption

Retry the original command to inspect the redeemed launch, not to send it again. `launch.py` compares `docket capacity --json` → `launching` with Herdr's ticket and `docket.launch=<id>` labels. For an existing terminal, it also checks whether the turn advanced. If it finds the start, inspect the address with `hc get` and `hc read`. If the loop lacks that verified terminal, record it with `python3 "$D/loop_record.py" update <ticket> --terminal <address>` before continuing. A checked `--self` retry checks Docket's running slot instead of looking for a new terminal; inspect the worktree and loop.

If the launch is still unresolved, leave its reservation in place. A missing terminal, transport timeout, or label without an advanced finishing turn is not proof of no start. `docket slot launch-failed <ticket> <id>` is only for positive proof that no start occurred and none can still occur. The launcher does this itself when it refuses the checked tip before submitting a turn.

**Stale preparation, no launch:** on a fresh grant run `python3 "$D/launch.py" repin <ticket>` to fast-forward an untouched preparation to its granted tip, then `start`. Leave a dirty, moved or diverged worktree intact for review. Do not use `repin` to move a finishing branch; use the explicit tip merge in closeout.

### Other recovery

**After a Herdr upgrade:** run `python3 "$D/hc-contract.py"`. Update the pin in `scripts/hc_version.py` only after the check passes.

**Coordinator ended:** Closing its pane or space can hang it up even with `--outlive-parent`. With no live coordinator, `coordinator-start [repo-path]` checks the newest finished one by `finished_ms`. Signal 1/15 or `killed` with exit 129/143 means hang-up/termination. Resume uses the `session` UUID label, or only for unlabelled sessions, a final `claude --resume <uuid>` line in a complete `hc read --json` and a matching Claude project session file. Otherwise it starts fresh. Use `--fresh` to skip recovery; live coordinators still win.

**Coordinator or chat tab is a bare shell:** `hc server` restarts reopen kept terminals as shells that keep their labels. Docket and `coordinator-start` count a coordinator or owner-chat only while a Herdr agent status is reported and that app is in the foreground. `coordinator-start` closes an idle labelled shell (it holds the terminal name), resumes its `session` label unless `--fresh`, and refuses if anything else runs there.

**Stopped without a report:** inspect `hc get` and `hc read`, then raise it. After startup confirmation, a stopped/idle build with no report follows the needs-coordinator fallback even if a trust prompt never says blocked. An explicit error or exit is failed. Never infer success from screen prose or an old report. If a report message names a missing file, keep the build in needs coordinator. Only the current round's message plus existing file admits it to reported. If you then finish that stopped build’s close-out yourself, run `docket doc takeover <ticket>` first (`closeout.md` → **Takeover**).

**Parked build with a report:** once you verify ownership and the terminal has finished or gone, run `python3 "$D/launch.py" round <ticket>` in the main checkout, then `fill` and `start` per `launch.md`.

**Stalled `--self` build on a provider limit:** run `python3 "$D/launch.py" brief <ticket> --from <fills file> --model <provider/model>` to brief the coordinator's loop, then `start` (see launch.md). Stop any live terminal in the worktree first; `brief` refuses while one runs.

**Worktree location:** `resume`, `restart` and `round` use the path in `loop.md`. They work with both old sibling worktrees and new worktrees under `<repo>-worktrees/`. Do not move a recorded worktree by hand.

**Terminal gone, work in worktree, no report:** from the ticket repo’s main checkout run `python3 "$D/launch.py" restart <ticket>`. It starts a fresh session in the same worktree at the existing HEAD (which must descend from the recorded Base SHA), leaves uncommitted files in place and lists them for the new builder. If the slot is granted to another job (including `new`), run `docket slot ask <ticket> resume`; wait for the `resume` grant and rerun `restart`.

**Closed build session history worth keeping:** run `python3 "$D/launch.py" resume <ticket>` from the main checkout to reopen the build's own session in a new terminal and record it in `loop.md`; if already resumed by hand, record it with `python3 "$D/loop_record.py" update <ticket> --terminal <address>` (if it lacks `herdr.space`, follow **Build started by hand** instead).

**Build started by hand (missing `herdr.space`):** Never relaunch a build with a bare `hc run` or put builds as tabs in the coordinator’s space. Every launch, relaunch, resume, fix round or harness change goes through `launch.py`, keeping each build in its own Herdr space (`herdr.space=<build name>`, folder = its worktree). Do not leave a hand-started spaceless build running or try to relabel it in place; inspect it with `hc get`/`hc read` and choose by worktree state:

- **Untouched at base, no report:** stop that terminal, then relaunch through `python3 "$D/launch.py" restart <ticket> [--model <provider/model|agy:model>]`.
- **Has commits, a dirty tree or a report:** do not interrupt a working turn. Once its turn has ended, stop that terminal and run `python3 "$D/launch.py" resume <ticket>` (works for both Pi and `agy` builds using the harness and model recorded in `loop.md`; reopens the build's own session in its own Herdr space, installs the `agy` worktree guard when applicable, and records the new terminal). If `resume` cannot apply and there is no report, follow **Terminal gone, work in worktree, no report** above. If there is a report, raise it to Ryan.

**Owner dropped the build:** Once docket and `loop.md` both show `end`, follow [Runner abandon](closeout.md#close-out) in the retire step. If an open pull request or unpublished commits block cleanup, resolve that refusal before removing the worktree.

**Abandoned attempt records:** Keep the active brief and `loop.md` in `builds/<ticket>/` for `restart` and `resume`. If you need a snapshot of a stopped attempt, copy both files to `~/.local/state/dispatch/abandoned/<repo>/<ticket>/<attempt>/` (use a new directory per attempt). Move any parked snapshots already under `builds/<ticket>/` to that same outside-checkout archive before publishing.

**Stage log:** Use [Factory → Stage-log commands](SKILL.md#stage-log-commands) for manual holds, recoveries and model fallbacks. `hold-limit`, `retire --keep --waits-on`, `restart`, `resume`, and `fallback` write their own events.

After launching a recovery agent for a logged hold, use `hold-recovery` from the same reference. The receipt is a new event; the original hold stays intact. `loop_record.read_holds(text)` returns holds with their recovery addresses applied. Repeating the same link adds no row; a different address is refused.

**Recovery:** after coordinator restart, find builds with `hc ls --all --label ticket=<ticket-id>` using ticket/loop records, not just the new terminal's children. Exclude `role=issue-chat` terminals (`issue-chat.md`). Match address, labels, worktree and branch before taking ownership; ambiguous or unrelated terminals stay untouched. Read report files already written. Send each live owned build your new actual address, asking it to re-send any unanswered question or current report path. An `unreported` entry counts as a report message. Otherwise a file alone is recoverable evidence, not yet reported; for an exited build, raise it to Ryan rather than inventing a message. The original parent may still be recorded, so wait by build address after restart. Record the new coordinator and recovery note with `python3 "$D/loop_record.py" update <ticket> --coordinator "$HC_TERMINAL_ID" --recovery "<note>"`, then log the `recovery` event (Stage log above); never edit `loop.md` by hand. Surviving the coordinator is intentional; recovery after core loss is best effort, not permission to restart the core or blindly relaunch a build.

## Sweep old worktrees

Run `python3 "$D/worktree_sweep.py" <main-checkout>` to preview cleanup and the one-time move. It lists removals, moves and keeps, with a reason for each. When the sweep checks untracked or ignored files, the preview counts Git entries by cache or runtime pattern, or by top-level path for everything else. Pass the ticket checkout for a repo with a separate code checkout.

A worktree can pass the untracked-files check with only these leftovers: ordinary `.pyc` files under `__pycache__/`, files in a wholly untracked root `.pi/`, and files in a wholly untracked, ignored root `target/` in a repo with a root `Cargo.toml`. Symlinks and embedded repositories are not disposable. Retire also treats wholly untracked `.pi/` directories at deeper paths as runtime; the sweep allows only the root one. `--apply` discards these files only when removing the worktree. A move leaves them in place inside the moved worktree.

For a real run, wait for all coordinators to be idle, fetch the remote and review a fresh preview. `--apply` removes eligible worktrees; add `--move` to also migrate eligible siblings. `--move` alone does not change files. The sweep uses local remote-tracking refs: the docket work branch is the base when configured, otherwise `origin/HEAD` names the default. A branch is deleted only if its tip is on that base. The sweep prunes missing registrations only when Git can prune all of them safely; it leaves their branches alone.

An open loop protects a worktree from removal, not from an explicit `--move`. After `end`, a merged, clean, idle worktree is eligible for removal. A live terminal in or below a worktree blocks both actions.

Preview recorded moves with `--move`. The listing names each loop, current brief and Pi session it would rewrite. `--apply --move` locks the loop records while Git moves the worktree and the paths are updated. Finished Herdr terminals keep their original cwd; `Moved from` records that exact path for recovery and retire. The sweep leaves worktrees with stored Agy conversations in place.

A record in another configured ticket checkout is read-only. If the preview labels a record `read-only checkout`, apply keeps that worktree. Run from the checkout that owns its loop, not the linked code checkout. If more than one checkout names it, apply still refuses the move.
