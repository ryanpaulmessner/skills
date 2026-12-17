# sk-nda.20 — build report

Commit `3c6a7660e1e851d4eb43678b7a972a3b6f5f103f` on `feat/sk-nda.20-scratch-terminals`. No push. Only pre-existing `.pi/` untracked.

`skills/dispatch/brief-template.md` now supplies both launch labels. `closeout.md` documents refusal. `scripts/closeout.py` checks the primary ticket’s scratch terminals before retirement and again before removal, confirms ownership via `hc get`, skips duplicate children, and lists removed addresses. `scripts/test_closeout.py` models filtered listings without labels and changed labels at get.

## Evidence

Each CLI case red then green: no-scratch output omitted removed addresses; finished t3/t4 remained; live t3 reached rm instead of refusing; stale listing with only scratch at get wrongly blocked on t4. All now pass, including no changes on refusal, single-label and unlabelled survivors, duplicate child and retry.

Real probe **t1cx**: `sleep 1`, no parent, space `sk-nda-20-scratch`, `ticket=sk-nda.20`, `scratch=1`, finished exit 0. `hc ls --all` filtered by both labels omitted labels; `hc get t1cx` confirmed both. Read-only production `terminals()` returned `[('t1cw', 'live'), ('t1cx', 'finished')]`. No other scratch terminals started.

## Review against 7045f8a958c885f84d84961c8760812a04850057

- Standards: no findings. Existing retire plan and step retained, four files in scope, no SKILL.md growth.
- Spec: no findings. Existing parent/child handling preserved; additional targets require both labels. No legacy sweep.
- Risk: no findings requiring fixes. Actual hc discovery verified above; stale-label test proves get overrides listing. As with existing cleanup, hc inspection and removal are separate calls, not atomic. Postcheck detects leftovers. No findings fixed or open on any axis.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 148 tests in 38.008s — OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28; existing stale go warnings on closed sk-8d0 and sk-9ro.5.
- `git diff --check`: clean.

## Remaining coordinator verification

After merge run retire with the updated script. Expect `remove_terminals t1cw: ok removed t1cw t1cx` and `hc ls --all --label ticket=sk-nda.20` to contain no terminals. Real removal intentionally not run by the build; t1cx left finished for this check. Ticket in progress.