# Report: sk-i4k.1 (SkillOpt research refresh)

Build session on `docs/sk-i4k.1-skillopt-refresh`, worktree `~/dev/utils/i4k1-skillopt`. Research only: no skill, catalog, pipeline or tracker edits; no installs; no rollouts; no model calls; no child sessions.

## What changed

- `research/skillopt.md`: new dated section `## Refresh 2026-12-19 (sk-i4k.1)`, inserted before the primary-source links. The 2026-10-18 sections are unchanged.
- Commits (branch `docs/sk-i4k.1-skillopt-refresh`):
  - `8be2e16` docs(sk-i4k.1): refresh SkillOpt research for December
  - `3e80b96` docs(sk-i4k.1): name the upstream path base in the refresh section
- Nothing pushed. Untracked `.pi/jev-lens.log` in the worktree was not committed (harness output, pre-existing).

## Recommendation

**Stay deferred for any paid run. Authorize no-spend preparation only.**

- First experiment, once unblocked: skill `code-review` (merge). It stays the first candidate, but its score must come from seeded fixtures; our records cannot score it (see below).
- Dataset: 12 seeded `code-review` fixtures (4 train, 4 selection, 4 test), with clean controls and blinded labels.
- Harness: `codex_exec`, which is supported at upstream `main`. House hooks inside a Codex exec run are unverified and must be proven before use.
- Optimizer: `codex_exec` on the same Codex account. Listed as an optimizer-chat backend at `main`; not run.
- Account and ceiling: Codex subscription quota only, no API spend. Ceiling is the measured quota for about 20 target episodes plus up to 3 optimizer calls. Stop on a Codex usage-limit error; do not retry on another account.
- Blockers before the paid run: (1) scorer and fixtures; (2) hook proof in the runner, with no model call; (3) measured Codex quota per episode.

## Evidence

Upstream, read through `gh api` at `microsoft/SkillOpt`:

- `main` = `1bbd79713ced71f8e1e82a8ece8b55f57f7dcfdc` (2026-12-19T02:11:33Z). `compare/1a44050...main`: 128 commits ahead, 0 behind, 199 files changed.
- Latest release is still v0.2.0 (2026-07-02). PyPI `skillopt` latest is 0.2.0. 0.2.0 still lacks the pi backend, so install from a pinned source commit, not PyPI.
- Config defaults unchanged apart from three new keys (`default.yaml`); slow-update, meta-skill and gate defaults the same. Trainer code changed by 578 lines, not audited.
- Pi: target exec whitelist still `codex_exec`, `claude_code_exec`, `cursor_exec`, `copilot_exec`. Sleep `PiCliBackend` still passes `--no-extensions`. Not usable with house hooks.
- agy: `gh search code agy --repo microsoft/SkillOpt` returns no code hits. Unsupported.
- Codex: `codex_exec` target; sandbox default `workspace-write`; network default off.
- Claude: `claude_code_exec` default `bypassPermissions` (`codex_harness.py` lines 837, 912, 1125).

Our records, counted with the commands shown in the research section:

- 182 build dirs, 170 `loop.md`, 193 `report*.md`.
- 153 `loop.md` records with a fix-round field; 22 builds with at least one fix round; 19 of those have `report-r2.md`.
- 4 gate-fail logs: 2 `dispatch` unittest (`sk-e21`, `sk-vce`), 2 `pi/house-guard/test.ts` (`sk-4wr.3`, `sk-em2`).
- 43 lesson tickets (label `lesson`), all created 2026-12. 32 of 43 match a dispatch-tooling term by title (hand review needed); 2 are review-titled (`sk-c7q`, `sk-tbe`), both tooling.
- `code-review` named in 153 build briefs but only 8 reports. 49 reports have a "Review notes" section. Review text is free prose with no validity labels, so no record gives a score for it.
- to-tickets: 17 briefs / 13 reports. tight-spec: 18 briefs / 10 reports. Too few for a score.

Cost, from the closed decision `sk-0kq.3`: builds spend agy, then Codex, then Ultra third-party; the Anthropic API is last with a $100/month cap; Claude Max is reserved for coordinators and chats. agy and Ultra third-party have no SkillOpt backend. Codex is therefore the first supported account. No balance API exists for any account (`sk-0kq.7`).

## Touches answers

1. **Upstream changes since 1a44050 and 0.2.0:** 128 commits, mostly Sleep, benchmark adapters and tests. No change to the three harness facts above. Full table in the research section.
2. **Scoreable outcomes from our records:** none is a valid score for `code-review`; seeded fixtures are needed. dispatch has the richest record stream but its outcomes are lifecycle effects, so it is a later candidate. Confirmed: `code-review` first, scored on fixtures.
3. **Cost on today's accounts:** Codex subscription quota is the first supported account. Quota per episode is unmeasured. The 2026-10-18 dollar envelope applies only if the API is used, which is last and capped.
4. **Re-entry:** reviewed SKILL.md body diff only, never `adopt` or auto-copy of `best_skill.md`. `code-review` is `merge`: keep its `from` refs and pins, add a dated house-edit note. `check.py` passes at ~2469/2500 always-on tokens, so re-entry must be body-only or first cut budget.

## Review notes

Diff reviewed: `d814e63...3e80b96` (research doc only), in-session, no subagents.

- **Standards:** pass after fix. Added the upstream path base to the new section. Owner name, email and private repo names kept out of the doc and this report; local paths use `~/`. Research skill citation rule met (commit, release, path per claim).
- **Spec:** pass. All four Touches questions answered with evidence or explicit unknowns; recommendation given in the form the brief asks for. Ticket status untouched; no tickets created.
- **Risk:** docs only. No wire format, persistence, public API, shared config or concurrency change.
- **Fixed:** three wording errors (bypassPermissions citations, "trainer defaults" claim, optimizer wording); an overstated Critical/Important count (227 occurrences in 84 files, not findings); a loose keyword count (now 32 of 43 by title); an unverified tag claim (now marked not re-checked).
- **Open (unverified):** trainer, slow-update and gate behavior since 1a44050 not audited beyond config keys; house hooks inside Codex exec not tested; Codex quota per episode not measured; `check.py` budget at 31 tokens of headroom.
- **Test side effect:** `python3 -m unittest discover -s scripts` prints `filed sk-new: Review source`. Checked: `scripts/test_sync.py` stubs `subprocess.run`; no ticket was filed (`docket ls` shows none). Worth a lesson: test output looks like a real filing.

## Gates

At HEAD `3e80b96` (closeout run, branch `docs/sk-i4k.1-skillopt-refresh`):

```
cd "~/dev/utils/skills" && python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-i4k.1 --gate 'python3 scripts/check.py' --gate 'nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts' --gate 'uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts'
```

Result: `check_gate sk-i4k.1: ok`, `gates docs/sk-i4k.1-skillopt-refresh: ok`, exit 0.

Direct runs before the final gate: `check.py` → `68 skills, always-on ~2469/2500 tokens, 0 errors`; unittest (dispatch) → 672 tests, OK; uv py3.9 (dispatch) → 672 tests, OK; uv py3.9 (`-s scripts`) → OK.

## Try it

Not user-facing. No preview, server or walkthrough: nothing a user sees changes (Design: None). `devserve` not used.

## Remaining work

- Coordinator: decide on the no-spend preparation (fixtures, scorer, Codex hook proof, quota timing). Any paid run needs owner approval.
- Discovered work for the coordinator to file (not filed here): (a) audit trainer/slow-update/gate since 1a44050; (b) Codex-exec hook proof with a planted prohibited action; (c) test output for `scripts/test_sync.py` reads like a real ticket filing; (d) `check.py` always-on budget at 2469/2500.

## Children and terminals

No child sessions started. No terminals started or killed.
