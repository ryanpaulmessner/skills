# sk-dlo build report

## Changed

- `skills/dispatch/scripts/launch.py`: `prepare` and `go` require `<ticket id>-<slug>` before preparing a worktree or asking for a slot. The primary ticket ID matches literally, including dots; the slug is lowercase kebab-case. A bare ID is rejected because the owner asked for a slug and it distinguishes different builds of the same ticket.
- The full name goes to the default sibling worktree folder, Herdr terminal name and `herdr.space` label. As agreed with the coordinator, `--worktree` still reuses a differently named path. Existing builds keep their names, including on restart. Build tab titles remain unchanged; coordinator and chat names are untouched.
- `skills/dispatch/launch.md` documents the rule with two examples, and the dispatch `SKILL.md` uses it in the `go` command. Integration fixtures use valid new names and still cover legacy records.

## Evidence

- TDD red: `python3 -m unittest discover -s skills/dispatch/scripts -p test_launch.py -k test_prepare_uses_full_build_name_for_git_worktree` failed on both dotted IDs with `expected a kebab-case build name`. The refusal test also went red: the old launcher did not give the pattern and `go --self` reached the slot check before rejecting a bad name.
- Five focused launch tests passed: three valid names in real Git worktrees; `go` passing the dotted name unchanged to the terminal and space label; early invalid-name refusal with a ticket-specific example; explicit worktree reuse; and legacy restart.
- Live `hc get t4vc` returned both `name` and `labels.herdr.space` as `sk-dlo.1-name-probe`. The disposable `--rm` probe was removed after exit. CLI launch integration tests use a fake `hc`; no Herdr GUI render or browser check was needed by the brief.
- The preflight run exposed 11 closeout failures from fixtures still reporting the old terminal name or preview owner. After correcting the fixtures, all 11 passed (33.112 seconds, `t4wv`). `docket check` in the main checkout returned `valid: true` with existing ticket warnings.

## Review findings

- **Standards — Ready.** Reviewed against `498a41ffc0e6eb25a355b615c928dbaaec40a7c2`. The change is a validation guard before the existing workflow, with no new workflow states or runtime changes outside `launch.py`. No open findings.
- **Spec — Ready.** All named acceptance and rejection cases are covered. The explicit worktree exception is documented and tested. No open findings; tab renaming was optional and left out.
- **Risk — Ready.** The public CLI now deliberately refuses older naming patterns on new preparations. The safety fact is that the check runs only for `prepare`/`go`, never when reading an existing build record. The legacy restart test proves that the stored name reaches `--name` and `herdr.space` (CLI integration, level 4); the live Herdr probe proves dot support at that boundary. Out-of-repo callers were not audited and must update any old `--name` arguments. No migration needed.

## Final gates

Passing HEAD `819d87e1e11edbba4faa6d223ea69ac945aeffb1`; clean worktree. Commits: `ca3b8e82f2b33a5c11a6d1aa1734be66e78fed5d` and `819d87e1e11edbba4faa6d223ea69ac945aeffb1`.

Recorded via `closeout.py gate sk-dlo` in Herdr `t4ww`, with the exact `--gate` arguments below, in order. All exited 0. Receipt: `builds/sk-dlo/gates.json` in the main checkout.

```text
python3 scripts/check.py
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
```

Final terminal output:

```text
check_gate sk-dlo: ok
gates feat/sk-dlo-build-names: ok
```

No remaining implementation work. Finished scratch terminals for coordinator cleanup: `t4w4` (preflight), `t4wv` (closeout rerun), `t4ww` (final gates). No child agent sessions or previews were started.
