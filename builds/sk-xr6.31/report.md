# sk-xr6.31 — Restart a dead build without losing work

## Changed

From the ticket repo’s main checkout, run `python3 "$D/launch.py" restart <ticket>`. With no live build or report, `restart` opens a fresh session in the existing worktree if its HEAD descends from the recorded `Base SHA`. It appends `Restart HEAD` to `loop.md` without replacing the original base. A diverged HEAD is still refused.

The restart keeps staged, unstaged and untracked work in place and lists it in the brief’s generated `Restart worktree` section. This avoids stashing and restoring while a new builder may already be writing. A later restart refreshes the list or removes it if the tree is clean. A wrong-job grant still refuses to launch; for finishing jobs it names the exact ask. In the incident that means `docket slot ask docket-p9m.14 resume`, wait for the `resume` grant, then rerun `restart`.

- `0e6fb7b`: separate cherry-pick of `81919a6`, the approved baseline test fixes.
- `e98c6afa441ad33ba3a7fc80bc7641a02e073ee7`: restart, CLI regressions and `skills/dispatch/recovery.md`. Worktree is clean. Nothing pushed or merged.

## Evidence

`nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py -k restart`: **21 tests, OK**. The CLI tests use real Git and fake Docket and Herdr. Before the fixes the tests saw `worktree HEAD differs from recorded base`, `dirty worktree` and a wrong-grant refusal without an ask command. Disabling the ancestry refusal made the divergence test fail because the CLI launched instead of exiting 2. The passing tests verify the recorded HEAD, unchanged staged blob and working files, the brief’s path list, no launch on rejected grants or diverged history, and a second restart clearing a stale brief section.

Documentation lookup: **3/3** fresh read-only Sol sessions found the command, main checkout, preservation of work, and the `resume` grant path. All three sessions were stopped: `t44s`, `t44t`, `t44v`. The finished gate terminal is `t450`.

## Review

- **Standards — Ready.** Reviewed against the brief’s pinned base. Restart stays on the existing lifecycle transition and the report and branch checks remain in place. The dirty-path list is quoted Git output in a generated brief section, not command arguments or shell input. No open findings.
- **Spec — Ready.** The committed diff covers both Git-history outcomes, the chosen dirty-tree outcome, the exact wrong-grant guidance, and the recovery lookup. No change to Docket, `resume` or `round`. The baseline test cherry-pick is isolated as requested. No open findings.
- **Risk — Ready.** The load-bearing fact is that restart does not change the branch, index contents or working files and must prove ancestry before launch (real Git through the CLI, proof level 4). The test for a second attempt checks that the generated status is replaced rather than accumulated. Existing live-terminal, unrelated-terminal, report, scope and slot guards still run. No open Critical or Important findings. A live Docket grant change and live production restart were not attempted; those boundaries were faked per the brief.

## Final gates

Ran `closeout.py gate sk-xr6.31` from `~/dev/utils/skills` in Herdr under `nice -n 19`, with the following `--gate` values in order. The receipt at `builds/sk-xr6.31/gates.json` pins all four exits to `e98c6afa441ad33ba3a7fc80bc7641a02e073ee7`:

1. `python3 scripts/check.py` — exit 0.
2. `python3 .claude/skills/verify-factory-stage-log/check.py` — exit 0.
3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` — exit 0.
4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` — exit 0.

Terminal output: `check_gate sk-xr6.31: ok` and `gates fix/sk-xr6.31-restart-moved: ok`. Offline `docket check` also returned valid with no errors. No browser checks apply. Remaining work: coordinator publication and sibling integration only.
