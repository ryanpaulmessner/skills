# sk-gu6 round 2

Merged main first (`3ab2afe7603b0a5a7fc316245eb6b95963cfa0b4`, no conflicts), then committed `f4a9e5a600463c028d5e46aec20f44b8a4380f29` on `feat/sk-gu6-approvals-guard`. No push, no hc terminals. Only pre-existing untracked `.pi/` remains.

## Review and evidence

- Standards: `check-file.py` states Python 3.9+ for the Pi checker. It walks up to a strictly resolved existing ancestor, rebuilding the missing tail while following dangling symlinks and respecting `..`. No `ALLOW_MISSING` dependency in the Pi checker.
- Spec: fixed the Important Bash compatibility finding. Unexpected exceptions fail closed with type and cause on stderr, no traceback. Existing owner denials keep their guidance. `test.ts` hides `ALLOW_MISSING` on a copy of `os.path` (removing it from the actual 3.14 module also breaks stdlib internals). Seven initial red failures included the ordinary shell write. Expanded to 44 passing shim checks including the same approval matrix for both roots, normal Bash, an ordinary write with a compatible fixture hook, and an intentionally broken hook. Tested on Linux Python 3.14.10 with a shim, not a Mac or actual Python 3.9.
- Risk / **For dotfiles**: the installed shared `~/.claude/hooks/docket-owner.py:335` independently uses `os.path.ALLOW_MISSING` in `file_write`. A separate shim probe with that real hook and ordinary `notes.md` confirmed a fail-closed `AttributeError` naming `ALLOW_MISSING` without a traceback. This pre-existing dependency affects ordinary edit/write on interpreters lacking that API, not the Pi Bash precheck. Dotfiles should port the same compatible resolver there before Mac rollout. No shared hook edits or bypass. The real live check passed on this host.

## Final gates (nice -n 19, exit 0)

- `node pi/house-guard/test.ts`: `all ok` (332 ok, including 44 shim cases).
- `python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- Main checkout `docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`.
- `git diff --check main...HEAD`: clean.

## Try it

`python3 pi/house-guard/live.py` from the branch checkout, actual output:

```
refused .git/docket/go/demo-1: BLOCKED: docket-owner.py: Docket: ask the owner through a docket question.
allowed notes.md: Successfully wrote to notes.md
refused .git/docket/approvals/demo/42/head.json: BLOCKED: docket-owner.py: Only the docket window writes approvals. The owner approves on docket's Pull requests tab.
```
