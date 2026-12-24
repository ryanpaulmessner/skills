# sk-xr6.33 — Recover an unretired design round after a pick

## What changed

- `skills/dispatch/scripts/closeout.py`: `retire --design-round` accepts open or answered design questions. It still checks image pins and refuses dirty worktrees or live prototype terminals. It archives the local prototype branch as `archive/<branch>` (numbered if taken) without losing its tip or overwriting an earlier archive.
- `skills/dispatch/scripts/launch.py`: a real `go` with an `after_pick` grant points to the exact retire command if the old prototype is still present. I chose an explicit retire followed by retrying `go` so launch does not acquire cleanup side effects: the same retirement guards run, and the coordinator sees the exact refusal if cleanup is unsafe. No hand-editing of branches, worktrees, or loop records is needed.
- `skills/dispatch/closeout.md` and `skills/dispatch/launch.md` document that sequence. No factory graph or Docket model change.

## Evidence

- RED, real Git and fake Docket/Herdr via `PYTHONPATH=skills/dispatch/scripts python3 -m unittest test_closeout.CloseoutTest.<test>`: the answered-round fixture was refused with `missing open design question`; `test_go_after_pick_names_the_retire_command_then_launches` first got `inspect existing build`, then showed the archive ref was absent until archiving was implemented; `test_retire_keeps_a_live_answered_design_round` exposed the old path killing/removing the live prototype instead of refusing. The existing dirty-worktree guard passed the new dirty-prototype test unchanged.
- GREEN: eight focused CLI tests passed, including go → exact retire hint → retire → go → running fake Herdr terminal from clean base, with the original prototype SHA in the archive. They also check archive collisions, the pre-pick route, reused-branch safety, and slot admission. Both complete dispatch suites passed.
- Scratch Docket probe: `question ls --json` changes the design row from `open` to `answered` with an owner pick; `question show --json` additionally exposes `design_approved`, `proposal` and `approved_option`. A scratch `slot ask … after_pick --json` returned `state: granted`; `capacity --json` exposed that ticket's `job: after_pick` and `expires` in `granted`. No real question was answered.
- `docket check` in the main checkout returned `valid: true`, with existing unrelated ticket warnings. `git diff --check` passed; worktree clean.

## Review findings

Reviewed against `498a41ffc0e6eb25a355b615c928dbaaec40a7c2`.

- **Standards — Ready.** No open findings. The existing closeout plan and launch lifecycle remain the executors; no new stages or persistent states were added. The live-terminal check is repeated at worktree removal.
- **Spec — Ready.** No open findings. Name the retire command only for a granted after-pick `go` with a recorded prototype still present. Keep dirty/live prototypes, keep the archive, and retry from base. The CLI tests exercise the documented commands.
- **Risk — Ready.** Safety fact, proof level 4: retirement only frees the original branch name after the clean/terminal checks, and the prototype commit remains reachable through a non-overwriting Git rename. The CLI tests check live and dirty refusal, exact archived SHA, collision preservation, and reuse of the original name from base. Real worktree cleanup was tested in scratch repos, not on `docket-5de` or the other stuck rounds. No real Herdr build or browser check was run.

An optional documentation text lookup was blocked by the command guard and not retried:

```text
BLOCKED: Owner action or unclear target: ask the owner through a docket question.
Command: rg -n -o 'open or answered|same command after a pick|refuses a dirty worktree or a live prototype terminal|archives the local branch as `archive/<branch>`|then `python3 "\$D/launch.py" go <ticket> --name <name> --branch <branch> --from <fills file>`' skills/dispatch/closeout.md skills/dispatch/launch.md
```

## Final gate

Passing HEAD: `f3ea8ce7e85328f9103ab720806e274e66cd66e8` (`fix/sk-xr6.33-after-pick`). Receipt: `~/dev/utils/skills/builds/sk-xr6.33/gates.json`.

Ran the main checkout's `closeout.py gate sk-xr6.33` under `nice -n 19`, in Herdr terminal `t4tj`, with these `--gate` commands in order. All exited 0:

1. `python3 scripts/check.py`
2. `python3 .claude/skills/verify-factory-stage-log/check.py`
3. `python3 .claude/skills/verify-factory-stage-log/mutants.py`
4. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
5. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Terminal output:

```text
check_gate sk-xr6.33: ok
gates fix/sk-xr6.33-after-pick: ok
```

No further build work. Coordinator owns publication and recovery of affected real rounds. No test sessions were launched; `t4tj` was the only child terminal and has exited.
