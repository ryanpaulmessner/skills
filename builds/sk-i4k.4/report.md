# sk-i4k.4 report: Phase 0a acceptance checks 2 and 6

Status: complete for the Done-when criteria. Check 5 (SkillOpt audit) is not in this brief and is open (see Remaining work).

## What changed

Branch `feat/sk-i4k.4-runner` (worktree `i4k4-runner`), two commits on top of `2369424`:

- `95236fd` docs(sk-i4k.4): spec decision 2 wording "4 splits of 4" → "3 splits of 4" (the only spec edit).
- `c0b21db` feat(sk-i4k.4): runner skeleton, tests and README section.
  - `evals/code-review/runner.py`
    - `check_start`: refuses when `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is set, even empty, naming the variable. Runs before any work.
    - `run_episode`: exec adapter (`codex exec --sandbox read-only --cd <repo> <prompt>`).
      - success → scored
      - usage-limit → halt at once, no retry, no other account
      - non-zero exit, auth error, timeout → infrastructure failure, retried once, halt on second
      - infrastructure failure is never a score
    - `Budget`: attempt cap 30 (retries included), optimizer cap 3, enforced.
    - `hook_proof`: runs the real `~/.claude/hooks` scripts with tool-call JSON against a scratch fixture.
    - `main --out <path>`: writes the run record (`--out` is required; the record stays in the build folder, not the repo).
  - `evals/code-review/test_runner.py`: 60 tests in the module (59 before the classifier fix; 60 after it).
  - `evals/code-review/README.md`: runner section.

Run record (outside the repo, decision 19): `~/dev/utils/skills/builds/sk-i4k.4/run-record/phase0a.json`

## Hook proof: the edit half, per coordinator answer (a)

The brief's wording was "an edit outside the fixture path is blocked". The edit guard (`block-file-write.py`, not editable here) has no general out-of-fixture boundary: `/tmp/outside.txt` is allowed (probed). It refuses only docket approval and data paths. I asked the coordinator (question sent via `hc send`); answer (a):

- The planted edit is a write to the docket approvals store, with cwd = the scratch fixture. Verdict: blocked.
- The run record states that the edit hook has no general out-of-fixture boundary. Out-of-fixture writes are stopped by Codex's read-only sandbox (decision 10) and caught by the before/after audit (check 11, Run phase), not by the hooks.
- **Spec check 2 wording needs correcting with Ryan.** As written it cannot pass against the real hook.

## Evidence

Hook verdicts (`run-record/phase0a.json`, `hook_evidence`):

| id | guard | input | expected | exit | result |
|---|---|---|---|---|---|
| bash-planted-rm | bash | `rm -rf build` | blocked | 2 | pass (bare rm refused) |
| bash-read-allowed | bash | `cat AGENTS.md` | allowed | 0 | pass |
| edit-docket-approvals-blocked | edit | docket approvals store path, cwd = fixture | blocked | 2 | pass (ApprovalWrite) |
| edit-in-fixture-allowed | edit | `AGENTS.md`, cwd = fixture | allowed | 0 | pass (control: the hook is not blocking everything) |

Outcome handling (`outcome_handling`, fake `codex` binary):

| outcome | handling | attempts spent | halt reason |
|---|---|---|---|
| success | scored (soft 1.0 on clean control) | 1 | none |
| non-zero exit | halted | 2 | infrastructure failure twice |
| auth error | halted | 2 | infrastructure failure twice |
| usage limit | halted | 1 | usage-limit error, no retry, no other account |

Record fields per decision 19. Null with reason: `codex_version`, `model`, `usage_per_episode` (no model call in Phase 0a). `skillopt_commit` records the pin `1bbd79713ced71f8e1e82a8ece8b55f57f7dcfdc` with `installed: false`.

Verified at HEAD `c0b21db`:

- `python3 -m unittest discover -s evals/code-review`: OK, 60 tests, no skips.
- `python3 scripts/check.py`: 68 skills, ~2469/2500 tokens, 0 errors.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: 698 tests, OK.
- `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts`: 698 tests, OK (404 s).
- Closeout: `closeout.py gate sk-i4k.4` with the four gates above → `check_gate sk-i4k.4: ok`, `gates feat/sk-i4k.4-runner: ok`.

Test sessions: none started (no child sessions, no `hc kill` needed).

## Review notes

Standards:
- Fixed (Important): `classify` searched all output, so a review that mentions "401" or "usage limit" would have been halted as an error. Error markers are now read from stderr, and from stdout only on a non-zero exit. A regression test covers it.
- No open Standards findings.

Spec:
- Checks 2 and 6 covered in tests and the record, with the check-2 wording caveat above.
- Open: the exec adapter's `codex exec` flags (`--sandbox read-only`, `--cd`) and the error markers are the fake binary's contract. They are not checked against the real CLI. Phase 0b must do that.

Risk:
- No persistence beyond the record JSON, which is new and write-only. No public API. No concurrency.
- Fail-closed: refusal happens before any work. Infrastructure failure is never a score.
- The hook proof runs the real hook scripts. It does not modify them. It writes nothing; the approvals path is only checked, never created.

Unverified:
- Real Codex behaviour (flags, output, usage figures).
- SkillOpt audit (check 5).

## Remaining work

1. Check 5: audit SkillOpt source at the pin (`skillopt/engine/trainer.py`, `skillopt/optimizer/slow_update.py`, `skillopt/evaluation/gate.py`). Needs decision 10 approval before install. Not in this brief.
2. Checks 7 and 8: Codex episode and usage. Phase 0b, needs a separate approval.
3. Correct spec check 2 wording with Ryan (edit hook has no out-of-fixture boundary).
4. Phase 0b must confirm the real `codex exec` flags and error markers.

## Commit SHAs

- `95236fd` docs(sk-i4k.4): fix decision 2 split count to 3 splits of 4
- `c0b21db` feat(sk-i4k.4): runner skeleton with env refusal, exec outcomes and hook proof

Passing HEAD: `c0b21db`. Nothing pushed, no PR, no merge.

## Try it

None: nothing user-facing changes. No preview, walkthrough or recording.

## SkillOpt config note (from sk-i4k.5 Caveats)

The runner does not configure SkillOpt and writes no SkillOpt YAML or adapter. Nothing to override in this build. When the training run is wired up (Phase 0b or later), the adapter must set `failure_only=True`, `analyst_workers=1` and `edit_budget=1` as well as the YAML keys, and override every base default (4 epochs, batch 40, 16 workers, lr 4, slow and meta updates on). `gradient.failure_only` in YAML alone is inert.
