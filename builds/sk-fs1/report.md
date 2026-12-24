# sk-fs1 report: house-guard lets `mv -t` move the docket store away

Status: complete for the house-guard layer. One gap in dotfiles' `docket-owner.py` is reported below, not fixed (out of scope).

## What changed

Commit `5e3f19d` on `fix/sk-fs1-mv-target` (HEAD at gate time, unchanged since):

- `pi/house-guard/check-file.py`: new `mv_operands()` parses mv's options the way GNU mv does: `-t DIR`, `-tDIR`, `-vt DIR` (cluster), `--target-directory DIR`, `--target-directory=DIR`, unambiguous long prefixes, `-S`/`--suffix` value skipping, `-T` / `--no-target-directory` cancelling a target, and `--` ending options. `removed()` for `mv` now returns every operand when a target directory is in effect, and every operand except the last otherwise (today's behaviour).
- `pi/house-guard/test.ts`: 13 new cases, written first and watched fail (9 block cases and 3 allow cases failed on the original code, as the brief predicted for the three named ones).

## Evidence

- Red (before fix): `node pi/house-guard/test.ts` → 9 FAIL, exit 1. Failing blocks included the three named cases.
- Green: `node pi/house-guard/test.ts` → 419 ok, `all ok`, exit 0 (baseline was 406 ok).
- `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`, exit 0.
- Parser probe (direct call, scratch args): `mv -t /x a b` → sources `a b`; `mv a b` → `a`; `mv -S .bak a b` → `a`; `mv --suffix .bak a b` → `a`; `mv -vt/x a b` → `a b`; `mv -t /x -- -t b` → `-t b`; `mv a -` → `a`.
- Closeout gate recorded: `closeout.py gate sk-fs1 --gate 'node pi/house-guard/test.ts' --gate 'python3 scripts/check.py'` → `check_gate sk-fs1: ok`, `gates fix/sk-fs1-mv-target: ok`. Run from ~/dev/utils/fs1-mv-target as the brief requires.

Blocked cases now refuse with the owner-record message (`are written only by docket`):
`mv -t /tmp/x "$DOCKET"`, `mv --target-directory=/tmp/x "$DOCKET"`, `mv -t/tmp/x "$DOCKET"`; plus `--target-directory DIR`, `-vt DIR`, `-t DIR -- "$DOCKET"`, `"$DOCKET" -t DIR`, `-T "$DOCKET" /tmp/x`, `-- "$DOCKET" /tmp/x`.

Allowed: `mv -T /tmp/x "$DOCKET"` (destination is the store's parent, not a removal); `mv -t DATA "$DOCKET/requests.json"`, `mv -t /tmp/x -- "$DOCKET/requests.json"`, `mv -T "$DOCKET/requests.json" /tmp/x` (moving a file out of the store's folder). The last three are asserted through the check-file-only `cli()` path; see the gap below.

## Review notes

Self-review of the diff, run in this session without subagents.

- Standards: the first draft returned an unused third value from `mv_operands()` and had an unclear target line. Both fixed before the final gate. Comments state the GNU behaviour being mirrored. Python 3.9 compatible (no newer syntax).
- Spec: the three named cases block with the owner refusal. `-T`, `--`, plain `mv src dst` and the existing allowed move (`mv "$DOCKET/requests.json" "$DATA"`) behave as decided. No other behaviour changed. Fixed: none outstanding.
- Risk: no persistence, wire format, public API, shared config or concurrency change. Parser errors fall through to the checker's existing fail-closed "Could not verify" block. The mv parser decides only which operands are checked; it cannot allow anything that was previously blocked, except the `-t`/`-T` cases that were false positives. Open: none in this layer.

## Gap found, not fixed (dotfiles, off limits)

`~/.claude/hooks/docket-owner.py` (the Claude Code hook that `block-dangerous-shell.sh` runs first) refuses `mv -t DATA "$DOCKET/requests.json"`, `mv -t /tmp/x -- "$DOCKET/requests.json"` and `mv -T "$DOCKET/requests.json" /tmp/x` with status 1, "Owner action or unclear target". check-file.py allows all three. Cause: its `destinations()` treats every `mv` argument as a write destination and does not model `-t` or `-T` for mv (it does for cp). This is an over-block (false positive), not a bypass. In the blocking direction the probed cases were refused. I did not test every mv form against docket-owner.py. The coordinator should route the mv `-t`/`-T` handling to dotfiles. The Claude hook was not changed here.

## Remaining work

None in this worktree. Discovered work for the coordinator to file (not created here): the docket-owner.py mv `-t`/`-T` over-block above.

## Try it

Not user-facing. No preview, walkthrough or recording.

## Terminals and sessions

No child sessions or terminals were started. Nothing to `hc kill`.

## Commits

- `5e3f19d25d64ccc2c9ad84ae6969cc8d35b67c5c` house-guard: mv -t/--target-directory sources are every operand (sk-fs1)

Not pushed, no PR, no merge, no ticket status changes.
