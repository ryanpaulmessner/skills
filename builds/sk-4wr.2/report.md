# sk-4wr.2 — pair startup

Branch `feat/sk-4wr.2-pair-start` in `~/dev/utils/pairstart`. Commits:
- `7d08c86cd40bfaf57a2f89b77b7512e1fce3db0c` — pair startup, agent selection, chat and orient guidance, fake-hc tests.
- `f80264823e98a5073ef15bcb8b7457c07848c6af` — recovery verification, pair transition table and regression tests.

## Try it

After integration in the skills main checkout, run `coordinator-start --pair ~/dev/utils/skills`. Expect `skills` and `skills-chat` in the same space, focused on chat. Repeat for the same addresses with no new launches. If a role exits by hang-up or termination, repeat to recover it. Normal exits start fresh. With no app window the sessions stay in the background. A missing or conflicting space label (including an existing headless coordinator) is refused rather than guessing a space or moving a terminal.

Claude remains the fresh default. Select pi independently via `--agent pi --model PROVIDER/MODEL` and/or `--chat-agent pi --chat-model PROVIDER/MODEL`. Live matches win. A different explicitly requested agent starts fresh instead of interpreting another vendor's session UUID. Pi's `--session-id` opens or creates the ID in this checkout, per installed `pi --help`.

## Evidence

Fake-hc command tests went red on missing --pair, incorrect reuse/space and duplicate handling, missing agent options, and a changed finished role. Final focused run: 44 tests OK. The tests cover all four live-pair combinations, remote and wrong-checkout exclusions, chat-only recovery prompt, pi argument ordering and ID reuse, global, headless and exact-focus paths. No real sessions launched; no child addresses or browser checks. No fresh-agent prompt trials per the fake-only restriction. Reviewed `chat.md`, launch prompts and the orient block against writer rule B: chat records conversation requests and verifies notes instead of dispatching; both summaries suppress capture writes.

## Standards

Important fixed: interactive startup now uses `PAIR_STARTS` and pure `pair_plan` to select missing roles rather than an implicit sequence of nullable matches. Dispatch changed two lines, 7,732 bytes total, descriptions untouched. No open findings.

## Spec

Important fixed: fake hc could reissue a surviving address. It now skips occupied addresses; the surviving-chat test checks focus after coordinator replacement. The launcher verifies roles and spaces before pairing, and dispatch/chat.md and orient give separate role instructions. No open findings. Sibling attribution and brief changes excluded per scope.

## Risk

Important fixed: recovery previously trusted filtered history even if `hc get` contradicted the role. The changed-role regression now fails closed before launch. Level 4 proof through the actual CLI with fake hc. Repo launches share an advisory checkout lock across single, headless and paired calls. External launches outside this command do not take that lock. No open critical/important findings. Live Herdr behavior, prompt adherence and sibling hook enforcement remain for the integrated trial.

## Final gates

- `nice -n 19 python3 scripts/check.py` and `nice -n 19 uv run --python 3.9 --no-project python scripts/check.py`: both `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 318 tests in 134.098s`, `OK`.
- `nice -n 19 uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: `Ran 318 tests in 122.408s`, `OK`.
- `git diff --check 3cf1a5554677fbb079008be4f261988574206150...HEAD`: clean. Main checkout `docket check`: valid, zero errors, 28 legacy skipped. Ticket in progress for coordinator verification and close. Only untracked worktree item is the pre-existing `.pi/` harness directory.
