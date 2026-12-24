# sk-xr6.80: Ticket instruction status JSON

## Changed

`python3 skills/dispatch/scripts/instruct.py status <ticket> --json` reads one ticket and prints all instruction rows in creation-note order. `order` is the index of the latest note for that row, so an outcome can update `order` without moving the row. Stops use the existing `binding_stops` predicate. As confirmed by the coordinator, prose owner-chat resumes remain `ordinary`; exact `resume <ticket>` is `resume`. Neither the human `status <id>` output nor the pending, stop, or outcome behavior changed.

The command is documented in the module docstring and Go queue step 1 of `skills/dispatch/SKILL.md`. Foreman can replace `RepoFacts.instruction_notes/1` with this command in its own follow-up.

Commit: `313dd951a774b9e3e61fc5a5b52d43cae32262d3` on `feat/sk-xr6.80-instruct-json`. Worktree clean.

## Evidence

- RED: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py -k test_ticket_status_json_lists_instructions_in_note_order` failed at the CLI seam with `instruct.py: error: unrecognized arguments: --json`. The same test passed after adding the JSON path.
- GREEN: `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py` ran 14 tests, all OK. The new tests check the complete three-row JSON, no instructions (`[]`), binding before and after a resume is done, and exact human status output with evidence.
- Mutation: reporting every stop as binding failed the resume completion test (`True` instead of `False`). Restored the predicate and reran the module successfully.
- `docket check` in the main checkout returned `valid: true`, with unrelated records warnings. Checked the Go queue command with `rg` and `instruct.py status --help`; no fresh agent lookup sessions ran.

## Review notes

Reviewed `39dc0b603908d6f430acaf01ca3c07a1bbfe7df6...HEAD` in this session.

- **Standards: Ready, no findings.** Read-only formatting uses the existing parser and binding predicate. The CLI tests use fake docket at the process boundary. No changes to lifecycle transitions.
- **Spec: Ready, no findings.** JSON uses the seven fields from the brief. `binding` is null for resumes and ordinary instructions, as the brief specifies, rather than adding a separate resume-release field from the earlier ticket wording. Foreman adoption is out of scope.
- **Risk: Ready, no findings.** The new path issues only `docket show x-1 --json` at the fake boundary. The legacy `status` test checks the exact text. Both passed on the committed HEAD in `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts -p test_instruct.py -k status` (4 tests, OK; proof level 4). Live Foreman integration and a merge with sk-xr6.76 were not tested.

## Final gate

Ran `closeout.py gate sk-xr6.80` from the main checkout in Herdr terminal `t6sv`, with one `--gate` per command below, in order. `hc wait t6sv` returned exit 0. `builds/sk-xr6.80/gates.json` records all seven exit codes as 0 at passing HEAD `313dd951a774b9e3e61fc5a5b52d43cae32262d3`. The receipt's local tracking base is `6dc28d37a1827b9ff99b829056d803cbd66db29d`; the review used the brief's pinned base above.

```text
python3 scripts/check.py
python3 .claude/skills/verify-factory-stage-log/check.py
python3 .claude/skills/verify-factory-stage-log/mutants.py
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s skills/dispatch/scripts
uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts
```

```text
check_gate sk-xr6.80: ok
gates feat/sk-xr6.80-instruct-json: ok
```

No implementation work remains in the brief. Publication, any merge with sibling changes, and Foreman adoption belong to the coordinator and follow-up work. No test agent terminals were started; gate terminal `t6sv` has exited.
