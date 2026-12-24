# sk-d4n report: house-guard refuses deleting or moving a folder that holds docket owner records

## Summary

- `pi/house-guard/check-file.py` now refuses a delete or move whose target contains a docket owner store. That covers `<data>/docket/records`, the legacy `<data>/docket/approvals`, and every ancestor of either (`<data>/docket`, `<data>`, `~`, `/`).
- Covered commands: `rm`, `rmdir`, `unlink`, `shred`, the sources of `mv`, and the start paths of `find … -delete`. `/usr/bin/` and `bash -c` forms are covered through the existing walker.
- Refusal text is `OWNER_REFUSAL`, except that deleting the approvals store itself keeps the existing `REFUSAL` text (`protect()` runs first).
- Reads, `cd`, `ls`, `cat`, `find` without `-delete`, writes to `<data>/docket/requests.json`, and `rm`/`mv` of `requests.json` remain allowed. Ordinary commands that only name `~`, `~/.local` or `/` still pass.
- `~` alone is now expanded like `~/…`, so `rm -r ~` is seen as holding the store. Non-delete behavior is unchanged.

## Commits

- `ce8a724` fix(sk-d4n): refuse deleting or moving a folder that holds docket owner records (check-file.py, test.ts)
- `d016fd9` refactor(sk-d4n): simplify find start-path operand check (check-file.py)

Nothing pushed, no PR, no merge. Ticket status untouched. No `docket` question/hold/release/go run. No child sessions or terminals started; none to kill.

## Evidence

- `node pi/house-guard/test.ts`: baseline at b583e31 was 384 `ok`, all ok. After the fix: 405 `ok`, `all ok`. The 21 new cases cover the brief's refusals, the legacy approvals ancestor, the allow list, and the `$XDG_DATA_HOME`-set case.
- Red first: before the implementation, 9 new block cases failed (the checker let them through). The approvals-store deletion initially returned the owner text instead of the approvals text; reordering to run `protect()` first fixed it.
- The `OWNER_REFUSAL` text appears only in `check-file.py`, so the refusals in the test output come from this change, not from a hook.
- Tests that must use the checker directly (`cli`) rather than `expect`: bare `rm` is stopped by `block-dangerous-shell.sh` before the checker runs, and the Claude hook blocks writes to `requests.json`. Those allow cases are in the `cli` block so they judge the destination only.

Gate output:
- `node pi/house-guard/test.ts` → `all ok`, exit 0
- `python3 scripts/check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`, exit 0
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` → Ran 677, OK
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` → Ran 677, OK
- Extra (house rule, not in Done-when): `uv run --python 3.9 … -s scripts` → OK

Closeout gate recording (`closeout.py gate sk-d4n`, run after the final commit, log at /tmp/sk-d4n-closeout.log):
- `check_gate sk-d4n: ok`
- `gates fix/sk-d4n-ancestor-delete: ok` at HEAD `d016fd9`
- Recorded commands, in order:
  1. `node pi/house-guard/test.ts`
  2. `python3 scripts/check.py`
  3. `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`
  4. `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`

Not user-facing: no `## Try it` block; no Design section change; no browser checks.

## Review notes

Standards:
- Fixed: a redundant `a[:1] and a[0] in …` guard in `removed()` simplified (`d016fd9`).
- Open: none.

Spec (the two tickets above):
- `rm -rf <data>/docket`, `rm -r <data>`, `rmdir`, `mv <data>/docket /tmp/x`, `find <data>/docket -delete`: refused, with cases.
- Legacy `<data>/docket/approvals` ancestor: refused (same cases; `<data>/docket` is the ancestor).
- Allowed list: `ls`, `cat requests.json`, `cd <data>`, write and `rm` of `requests.json`, commands naming `~`, `~/.local`, `/` without deleting: all covered.
- Open: none against the brief.

Risk:
- Persistence, wire formats, public APIs, shared config, concurrency: none touched. The checker runs per bash call; `holds_store` adds `resolve()` calls, cached per path.
- Python 3.9: `is_relative_to` is available; 3.9 dispatch gate passes.
- Fixed: none beyond Standards.

## Residual risks and discovered work (not built here)

1. Unexpanded variables: `rm -rf "$XDG_DATA_HOME/docket"` with `XDG_DATA_HOME` unset is not refused. The checker only resolves variables that are set. The `owned()` text rule only matches `docket/records` and `docket/approvals`.
2. `find … -exec rm`, `xargs rm`: the delete happens in a child process the walker does not parse. Not covered.
3. Legacy common-dir store: `rm -rf .git/docket` (which contains `.git/docket/approvals`) is not refused by this change. The brief scoped the ancestor rule to `<data>/docket`. Decide whether it should be included; the coordinator may want a ticket.
4. Claude hook (`~/.claude/hooks/docket-owner.py`, dotfiles' business, not changed): I could not verify whether it covers these deletes. My direct probe was stopped by the bash hook itself, because the probe command text contained a `requests.json` write. I did not route around that refusal. An earlier probe run without docket config returned exit 0 for all five commands, but that is not evidence either way. Ask dotfiles' coordinator to check.
5. `live.py` was not run; no live case added.

## Try it

Not applicable: nothing a user sees changes; no preview, server or walkthrough.
