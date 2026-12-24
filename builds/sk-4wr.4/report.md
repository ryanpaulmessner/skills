# sk-4wr.4 — One owner ask

Branch `feat/sk-4wr.4-one-ask`, base `3cf1a5554677fbb079008be4f261988574206150`.

- `acac28d21afbb2cd821614501c3414b6b9828401` — add `skills/dispatch/scripts/ask.py`, route retire through it, document the command in tickets, add CLI, race and isolated-import tests.
- `4570dd80641609fbe1d59c79adb85305c3c62ecd` — reject ambiguous ask states and invalid receipts.

Chat and coordinator run `python3 ~/.agents/skills/dispatch/scripts/ask.py question <id> …` or `step <id> 'Instruction' --then …` in the main checkout. The command adds `--ticket`, prints `filed <id>` or `reused <id>`, and preserves docket warnings on stderr. Retire still preflights all targets, matches the exact decision including legacy titles, and replaces owner holds. It rechecks under the common Git directory’s `dispatch-ask.lock` at submission. A conflict after updates stops partial retirement rather than creating another ask.

## Evidence

- Red then green at the CLI: without flock the cross-worktree race filed twice; now two concurrent processes produce one question write and one reuse. A held lock refuses after two seconds without writing. A simulated nonzero write is found on the next call. Tests also cover ticket isolation, steps, pull holds and in-review pulls, skipped pull reads and ticket overrides.
- The retire race test originally returned success and created a step after chat filed a question between checks. It now stops without that write. Existing retire tests passed.
- Real docket, temporary Git repo and HOME/XDG dirs, fake gh returning no open pulls: `filed demo-q-4811279f8042a1bd` then `reused demo-q-4811279f8042a1bd`; reverse order in another scratch repo: `filed demo-s-ca9215de46d7078c` then `reused demo-s-ca9215de46d7078c`. With no available pull read, `refused: Pull request read skipped.` No real owner asks or child terminals.

## Review against base

1. Standards: shared check/file logic, stdlib, isolated imports and Python 3.9 verified. No open findings.
2. Spec: fixed the retire preflight/write gap (`closeout.py` owner_ask/ticket) and retained unrelated-ask refusal. The CLI returns any existing ask for the ticket. No UI or publish changes.
3. Risk: fixed invalid receipt/state handling in `ask.py` after a null ID produced success. Level 4 concurrency proof: `test_concurrent_filers_share_one_ask_across_worktrees` checks two processes, one write and exact receipts. Lock timeout and skipped lookup tests prove failure does not fall through to filing. No open Critical or Important findings within the docket lookup contract.

## Remaining work / limits

Docket has no `pull list`. The lookup uses `docket stalled --json` (`accounted.kind=in_review`, pull number) plus `hold --list` PR URLs. Stalled covers open non-epic Go tickets, not arbitrary GitHub PRs outside docket tracking. The lock serializes cooperating writers, not raw docket calls or remote PR publication. For sk-4wr.7, reserve each affected ticket under this same lock before posting; make the reservation visible to `pending`, release the lock for network work, then replace it with the URL under lock. Reconcile a crash or ambiguous post against the branch and repository before retrying or clearing the reservation. No reservation implemented here per brief. Coordinator owns publication and ticket closure.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 322 tests in 137.986s — OK.
- `nice -n 19 uv run --python 3.9 --no-project python scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: Ran 322 tests in 115.940s — OK.
- Main checkout `docket check`: valid, errors [], legacy_skipped 28; unrelated warning `sk-4wr.6: claimed, nothing running`. `git diff --check` clean. Only pre-existing untracked `.pi/` remains.
