# sk-e4y — Python 3.9 compatibility

Branch `fix/sk-e4y-python-39`, commit `f058def9a9ba5948ecb214a033bc30d7364bbc64`. Local only. Ticket in progress for coordinator verification. No test terminals or child agents.

## Changes and red evidence

- Python 3.11 added `tomllib`. On CPython 3.9.25 the original dispatch suite ran 229 tests with 186 failures (146 closeout, 40 go-state, including subtests); scripts discovery errored importing test_sync. Failure lists remain in the worktree's `.pi/dispatch-red.log` and `.pi/.-red.log`. The new import guard also caught extensionless `devserve`. The other extensionless entries found were `dispatch/scripts/coordinator-start` (Python) and `statechart/scripts/statechart` (shell); walkthrough uses CommonJS.
- One `skills/dispatch/scripts/house_toml.py` keeps dispatch self-contained. Relative symlinks in `scripts/` and `skills/devserve/scripts/` avoid duplicate code or repo-root imports. Devserve was included per t75; a linked skill resolves the module and a missing module gives a one-line error. `check.py`, `sync.py`, `closeout.py`, `go-state.py` and `devserve` use it. `link.py` enumerates directories, not TOML.
- The reader uses stdlib `tomllib` when available. Otherwise it reads the house subset, including integer port arrays and inline string env tables used in documented apps.toml. Unsupported forms, malformed lines and duplicate keys raise line-numbered errors. It is deliberately not a general TOML implementation.
- Python 3.11 broadened `datetime.fromisoformat`: 3.9 rejected `Z`, then the real main-checkout probe rejected `.905031462+00:00` despite a green suite. On pre-3.11 only, normalize UTC and pad/truncate fractions to six digits, as modern Python does. Added one- and nine-digit hold cases; saw the latter fail before the fix. No further post-3.9 constructs found. `removeprefix`, `removesuffix`, `Path.is_relative_to` and `functools.cache` are available on 3.9.
- `AGENTS.md` records the minimum and test invocation. `scripts/test_python39.py` checks Python 3.9 grammar and direct TOML imports, including extensionless Python entries, without requiring a second interpreter.

## Review against f6dc2bf95a653201d6bb2e8641bc592d312690ef

- Standards: one implementation, no dependency or root-path import from linked skills. `git diff --check` clean. No open findings.
- Spec: fixed the devserve coverage gap and nanosecond timestamp failure above. No open findings.
- Risk: parser misreads and broken relative links. Exact equality with `tomllib` on catalog.toml, sample docket config and documented devserve app, plus separate comparisons against both local real configs. Linked devserve `--help` and detached failure tests pass. Current Python still uses stdlib parsing. No open critical or important findings.

## Final gates

Installed with `uv python install 3.9`; ran `nice -n 19 uv run --python 3.9 --no-project python ...` (CPython 3.9.25) and `nice -n 19 python3 ...` (3.14.10), serially.

| Command after interpreter | 3.9.25 | 3.14.10 |
| --- | --- | --- |
| `-m unittest discover -s skills/dispatch/scripts` | 229 OK | 229 OK |
| `-m unittest discover -s scripts` | 5 OK | 5 OK |
| `-m unittest discover -s skills/devserve/scripts` | 52 OK, 34 skipped | 52 OK, 34 skipped |
| `scripts/check.py` | 68 skills, ~2469/2500 tokens, 0 errors | same |
| `scripts/link.py` | 136 actions (dry run; pass --apply) | not required |

From main checkout `../skills-py39/skills/dispatch/scripts/go-state.py` on 3.9.25 exited 0: board work, all five lists empty. `nice -n 19 node pi/house-guard/test.ts`: 336 ok lines, `all ok`. Main `docket check`: valid, 0 errors, 28 legacy skipped.

Remaining: no required local checks outstanding. Devserve's opt-in Postgres/systemd/tmux integrations were not enabled. No second-machine access, publication, or ticket close performed.
