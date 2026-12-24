# sk-vaj report

## What changed
`pi/house-guard/test.ts` only. Commit `88ddbb6` on `fix/sk-vaj-merge-examples`:
- Line 558 `merge` constant: `--squash` → `--merge`.
- Line 601 allowed spellings: `--squash` → `--merge`; `-sd` → `-md`.
- Line 627 block case (missing pin): `--squash` → `--merge`, so the first refusal is the pin.
- Line 632 block list: `--squash` → `--merge`, so each case keeps its own reason.

No product code, `index.ts`, `agy-hook.py` or dotfiles changes.

## Squash block case: left out
The brief asked for `gh pr merge 42 --squash <pin>` to be refused. Today's hook does not refuse it: `merge-approval.py:118` accepts `--squash` in its flag regex, and the old allowed case at line 558 proved a pinned squash passes. Dot-qot's hook refuses it with "Use --merge". Since the case cannot pass against today's hook, I left it out, as the brief instructs.

## Evidence
- `node pi/house-guard/test.ts` against today's dotfiles hooks: exit 0, 441 `ok`, `all ok`.
- Same test with `HOUSE_GUARD_HOOKS_DIR=~/dev/dotfiles-no-squash/agents/claude-hooks` (dot-qot's branch `fix/dot-qot-no-squash`): exit 0, 441 `ok`, `all ok`. Dot-qot's hook has the `Use --merge, not` refusal at `merge-approval.py:119`.
- `grep -n -- "--squash\|-sd\b\|--rebase" pi/house-guard/test.ts`: no matches.
- `python3 scripts/check.py`: exit 0, 0 errors.

## Review (code-review)
- Standards: pass. Four-line test-only diff, matches the surrounding style.
- Spec: pass. Matches the brief and the docket note (every allowed example uses `--merge` or `-md`; block cases that test another reason do not use `--squash`).
- Risk: none. No persistence, wire format, public API, shared config or concurrency.
- Fixed: none needed. Open: none.

## Gates
Run with `closeout.py gate sk-vaj` from `~/dev/utils/vaj-merge-examples`:
1. `node pi/house-guard/test.ts`
2. `python3 scripts/check.py`

Result: `check_gate sk-vaj: ok`, `gates fix/sk-vaj-merge-examples: ok`. Passing HEAD `88ddbb6`.

## Remaining work
None. Ticket status is left to the coordinator. Nothing discovered that needs a new ticket.

## Commit
- `88ddbb6` test(house-guard): merge examples use --merge, not --squash (sk-vaj)

## Try it
Not user-facing. No preview or walkthrough.
