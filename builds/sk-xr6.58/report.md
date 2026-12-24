# sk-xr6.58 — blocked on a Docket hold target

## What changed

No product changes or commits. I took the brief’s stop-and-report path. The worktree is clean on `fix/sk-xr6.58-parked-repo-hold` at base `07ac1ce87acdef92ee3ef9590092029100a8d27b`.

## Evidence

- `docket hold --help` lists no repo target. Docket’s `crates/docket-core/src/pickup.rs:58` rejects unmatched wait targets, and `crates/docket-core/src/repository/store/holds.rs:227–264` allows `--recheck` only for `condition:auth|quota|harness`. Those are machine conditions the coordinator clears; owner parking is not one. The saved recheck is a command/reset time, not a repository target (`pickup.rs`, `Recheck`).
- A launcher-written marker on a rescope reason does not solve the issue. `crates/docket-core/src/stalled.rs:254` and `:418–424` turn an hour-old rescope hold into `accounted.kind: stalled` even with a marker. The unchanged Stop hook (`~/.claude/hooks/stalled-go.py:140`) consumes that list separately from `go-state.py`’s `stale_holds`. Suppressing just the Skills stale row would still block the coordinator.
- `docket coordinator --json` in the main checkout returned `~/dev/music/form-engine: {"source":"parked"}`. No real hold, Go mark, or parking state was changed.
- The initial scratch command below was refused before execution. The guard said `BLOCKED: Owner action or unclear target: ask the owner through a docket question.` The coordinator directed me to rely on installed help and read-only source/tests and not attempt the owner command again.

```bash
probe=$(mktemp -d /tmp/sk-xr6.58-docket.XXXXXX) && cd "$probe" && export XDG_CONFIG_HOME="$probe/config" XDG_STATE_HOME="$probe/state" XDG_DATA_HOME="$probe/data" && git init -q && docket init --prefix probe && docket new 'Probe hold storage' --type bug --body $'## For you\nProbe.\n\n## How to check\nInspect hold.\n\n## Visual change\nNo' && docket go probe-1 --owner; printf 'Probe checkout: %s\n' "$probe"
```

## Docket change needed

1. Accept `docket hold ID --reason TEXT --waits-on 'parked-repo:/absolute/main/checkout'`. Validate against the canonical checkout keys reported by `docket coordinator --json` and require the target to be parked when writing the hold. Persist the typed `waits_on` value and expose it in JSON; keep `reason` as display text. Add the target to Docket’s hold-kind state machine as a coordinator wait, with no owner step or one-hour expiry.
2. Keep the ticket accounted as held while the target is parked. Expose the repo path and a resume signal in machine-readable held/board output once a successful coordinator route read confirms the park is gone. Preserve the hold until explicit release; a failed route read or missing checkout must not be treated as a return. Keep duplicate-ask diagnostics intact.
3. Once Docket ships that contract, add the two CLI regressions and wire `go-state.py` for both parked and returned states (`ready_to_resume` on return). Document release/resume under Hold in `skills/dispatch/go-queue.md`. Do not ask the owner to unpark the repo.

## Review findings

- **Standards:** no diff to review against the pinned base.
- **Spec:** Docket change identified; Skills implementation and CLI regression tests intentionally deferred per the brief.
- **Risk:** no persistence or wire change in this build. A marked rescope reason leaves the independent Stop-hook blocker intact; an auth/quota/harness hold would misclassify an owner park. Neither was implemented.

## Final gates

Not run. The brief directed a stop and report when Docket needs a new wait target. There are no changed paths or final commit to gate; no passing gate receipt is claimed.
