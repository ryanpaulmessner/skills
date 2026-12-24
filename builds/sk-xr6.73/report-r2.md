# sk-xr6.73 — Docket launcher contract

## What changed

- `skills/dispatch/scripts/docket_contract.py check|declare` checks the live contract against the pickups and fields Dispatch uses from `ready --go`, `capacity` (including nested rows), and `slot ask`. It names unknown pickups, missing fields, and unsupported versions. `check` does not write.
- `scripts/link.py --apply` checks before changing links and writes `launcher.json` atomically after linking. The path is relative to HOME, not `XDG_CONFIG_HOME`, matching Docket. A dry run does not create directories or write a declaration. Neither mode touches `guard-hook.json`.
- The owner's issue-chat addition is included: declarations contain `issue_chat: true` and the resolved checkout path to `coordinator-start` only if that file's `--help` advertises `--issue`. Otherwise they contain `issue_chat: false`, omit `executable`, and print a warning. No changes to `launch.py`, `go-state.py`, `slot redeem`, or Docket.

## Evidence

Live from this worktree, using the installed Docket updated to `7a422b75` (exit 0):

```console
$ python3 skills/dispatch/scripts/docket_contract.py check
Docket consumer contract v1: compatible with Dispatch
$ ls -1 "$HOME/.config/docket/consumer-contract"
guard-hook.json
```

- Red first: the declare test failed on the missing output file with the CLI stub; the valid-write-only implementation then failed the unknown pickup, missing field, and unknown version tests because it accepted all three. The issue-chat tests went red on the bare version-only output; the link tests went red on the missing declaration, unexpected dry-run writes and successful incompatible apply. After the fixes, `nice -n 19 python3 skills/dispatch/scripts/test_docket_contract.py` passed 8 tests and `nice -n 19 python3 scripts/test_link.py` passed 3.
- With a temporary HOME and a fake `docket` on PATH, the full `crates/docket-core/src/consumer_contract.json` from Docket's `b590a073e098f12b3094d5a5e1134c369272dc58` passed `declare` and wrote `{"version":1,"issue_chat":true,"executable":"~/dev/utils/skills-worktrees/sk-xr6.73-contract-v1/skills/dispatch/scripts/coordinator-start"}`. The older v1 fixture refused and wrote nothing, naming `capacity.launching`, `capacity.waiting`, `capacity.granted[].admission`, and the missing nested fields.
- Injecting an uncovered `ready.get('unexpected_field')` read and an `unexpected_pickup` branch into in-memory copies of the launcher sources produced both expected drift findings. The declaration test reads the emitted JSON back and checks Docket's documented Rust reader rules for type, field set, and absolute canonical existing file. It does not launch an issue chat or drive the Docket window.
- `docket check` in the ticket checkout returned valid with no errors and existing ticket warnings.

## Review notes

- **Standards: Ready.** Review pinned to `a9b49541994a7e335aed367797a8d0818e29dcbd`. Python 3.9 suites pass. Boundary discipline kept Docket JSON validation at the command seam; the drift test checks literal reads and branches on the known response variables rather than treating a repeated list as proof. It is not a general Python data-flow analyzer. No open findings.
- **Spec: Ready on the Skills changes.** Strict field coverage matches the coordinator's clarification; unsupported contracts never reach the writer or alter link targets. The later issue-chat decision changes the declaration shape, not launcher execution. Redeem and stalled contracts remain out of scope. No open Skills findings.
- **Risk: Hold publication/apply for the Docket installer reader.** Local failure safety has level-4 evidence: the fake-Docket apply test preserves a previous declaration and does not begin linking, and the successful apply leaves `guard-hook.json` unchanged. The current Docket installer reader (`scripts/consumer_contract.py`, last changed at `bf174c23786f409eb879f1e2a4887eb703a2563a`) still rejects a declaration with more than one pair. I ran its actual `declaration_version` against the temporary-HOME file emitted by this build: it returned `None`. Before merge/apply, rerun that probe with the fixed reader and require `1`, then have the coordinator apply from the permanent main checkout. The real declaration was not written, and a Docket install or desktop issue-chat hop was not attempted.

## Commit and final gates

Passing HEAD: `1fae6a92da9d7bf490d120e787e807126abcfdcf`. Worktree clean. Gate terminal `t7c1` (finished, exit 0) printed:

```text
check_gate sk-xr6.73: ok
gates feat/sk-xr6.73-contract-v1: ok
```

`builds/sk-xr6.73/gates.json` records all seven exits as 0 at that HEAD and the brief base. Launched in `t7c1` from `~/dev/utils/skills` under `nice -n 19`:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.73 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

No interactive test terminals were started.
