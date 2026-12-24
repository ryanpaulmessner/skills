# sk-xr6.32 build report

## What changed

- `skills/dispatch/scripts/hc-contract.py` now exercises 22 shapes on installed `hc`: all 20 found in the production callers, plus background launch without `--json` and local `exec --json -i`. It checks that both `keys` forms reach the PTY, `interrupt` reaches a child process, labels can be set and cleared, and `ls --all` includes a finished terminal that ordinary `ls` excludes. It checks the fields callers use in launch, listing, foreground/status, history, screen and wait replies. The explicit-target wait still drops `HC_TERMINAL_ID`.
- `skills/dispatch/scripts/test_hc_calls.py` compares source call sites against the same flag-set table that the live contract checks for execution. It reports uncovered shapes with file and line, preserves `--`, and does not count arguments passed to the child as hc flags. No production hc calls were found in `pi/house-guard` itself; its test fixtures are not treated as callers.
- `skills/dispatch/scripts/test_hc_contract.py` covers malformed launch output and cleanup (including an unnamed child with a lost reply), dropped key or interrupt input, missing finished rows, old plaintext `exec` replies and missing stdin forwarding. No caller or version pin changed.

## Evidence

- Live `hc 0.1.23`: `hc 0.1.23 contract passed: 22 call shapes` from inside and outside an hc terminal context. The labelled inventory was empty after the last gate. An unrelated scratch sentinel remained live during a separate run and was then killed and removed.
- `python3 -m unittest discover -s skills/dispatch/scripts -p 'test_hc*.py'`: 17 passed. Before the probes were added, the old-exec and dropped-keys regression tests failed because the contract wrongly returned zero.
- Old-exec negative control: the contract against the executable stand-in with plaintext `stdout`/`stderr` returned 1: `hc contract failed: hc exec --json -i: expected base64 stdout and stderr`.
- Static-scan negative control: appended `subprocess.run(["hc", "ls", "--table"])` to the scanner's in-memory read of `coordinator-start` and ran `test_all_house_calls_are_covered`. It returned 1 and reported `skills/dispatch/scripts/coordinator-start:631: uncovered hc ls --table`. No production file was modified for the mutation.
- `docket check` in the main checkout returned `valid: true` with no errors. The commit hook also passed; it printed unrelated legacy ticket warnings.

## Review findings

- **Standards — Ready.** No open Critical or Important findings. The declared table is checked by both the scanner and the live run; subprocess input/output remains at the actual CLI boundary. The scanner handles the literal argv and local spread patterns used here. It is not a whole-program interpreter for dynamically computed executables or shell commands.
- **Spec — Ready.** Closed the review gap where `--cwd` could have appeared to work by default: the live launch probes now select and verify a different temporary working directory. The live and negative checks cover the named commands, output fields and both exec behaviors. Mac and remote routing were not exercised; those repo-specific callers are listed below.
- **Risk — Ready.** Cleanup targets generated names or verifies the unnamed child's nonce labels, command, cwd and parent in `get` before using its address. Real check: `unrelated terminal remained live` and `no contract terminals remain`. Lost-reply tests also prove both cleanup paths in the stand-in. Cleanup still needs a responding core; a broken core can leave scratch records for retirement. No core or shared configuration changes.

## Read-only caller inventory for the other coordinators

Paths are relative to each repo. This lists executable call sites, not command examples, fake binaries or test fixtures.

### Docket

| hc subcommand | Files and shapes |
| --- | --- |
| `exec` | `crates/docket-core/src/herdr.rs`: `--on --json --timeout -i --` for `docket remote` operations. `scripts/updater_hc.py` builds `--json --timeout --` with optional `--on` and `-i`; `scripts/updater_schedule.py` uses `--on` for receipt reads and `scripts/updater_checkins.py` uses `--on -i` for check-ins. `crates/docket-window/examples/farview/reader.rs`: `--on --cwd --timeout --json --`. |
| `get` | `crates/docket-core/src/herdr.rs`, `crates/docket-core/src/question/delivery.rs`: `--json`. |
| `label` | `crates/docket-core/src/coordinator/link.rs`: set role label with `--json`. |
| `ls` | `crates/docket-core/src/herdr.rs`: `--json`, `--all --json`, `--all --label --json`. |
| `machine` | `ls --json`: `scripts/bootstrap`, `scripts/updater_schedule.py`, `scripts/updater_checkins.py`, `crates/docket-window/src/machines/transport.rs`. `add --json --name`: `crates/docket-core/src/herdr.rs`. `crates/docket-window/src/machines/add.rs` mentions `machine login` in guidance but does not execute it. |
| `read` | `crates/docket-core/src/herdr.rs`: `--lines 0 --json`. |
| `send` | `crates/docket-core/src/question/delivery.rs`: `--json --if idle` or `--json --if working`, and `--json` without `--if` for the pointer-only fallback. |
| `server` | `crates/docket-core/src/herdr/mac.rs`: passive `status --json` preflight. |

### Dotfiles

| hc subcommand | Files and shapes |
| --- | --- |
| `get` | `agents/claude-hooks/coordinator.py`: `--json`. |
| `ls` | `agents/claude-hooks/coordinator.py`: `--label role=… --json`. |

`agents/claude-hooks/role_commands.py` classifies `run`, `send`, `keys`, `kill` and `rm` but does not execute them. `agents/claude-hooks/block-dangerous-shell.sh` and `agents/claude-hooks/docket-owner.py` inspect command text. `scripts/herdr-contract.sh` checks `hc` availability and runs the skills contract; `services/dispatch-recheck/service.sh` sets up PATH for the skills recheck script. Neither wrapper directly invokes an hc subcommand.

## Final gate

- Worktree clean on `fix/sk-xr6.32-hc-contract`; commit and tested HEAD `7f316448206a9affa53492d7be6525bc9e2145ec`, base `498a41ffc0e6eb25a355b615c928dbaaec40a7c2`. No remaining in-scope work. No push or PR.
- `closeout.py gate sk-xr6.32` ran once under `nice -n 19` in Herdr terminal `t4rg`, from the main checkout. `hc wait t4rg` returned exit 0. Terminal output: `check_gate sk-xr6.32: ok` and `gates fix/sk-xr6.32-hc-contract: ok`. The receipt is `builds/sk-xr6.32/gates.json` in the main checkout. It records exit 0 for these exact `--gate` arguments, in order:

  1. `python3 scripts/check.py`
  2. `python3 skills/dispatch/scripts/hc-contract.py`
  3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

- Manual probe terminals killed and removed: `t4pz`, `t4q0`, `t4q1`, `t4q3`, `t4q5`, `t4q6`, `t4q7`, `t4q8`, `t4q9`, `t4qc`, `t4r5`. No agent test sessions. Gate terminal `t4rg` is finished and retained for coordinator close-out.
