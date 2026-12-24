# sk-xr6.49 build report

## What changed

- `c599b4777712695a4c75220f4821b4293aa18b40` applies the owner's `model-update.patch` unchanged to `07ac1ce`. `git diff --src-prefix=i/ --dst-prefix=w/ c599b47^ c599b47 | cmp - ~/dev/utils/skills/builds/sk-xr6.49/model-update.patch` returned 0. The five changed files are under `.claude/skills/verify-factory-stage-log/`.
- `113dd8e2d5c560fa872e79baada580a5b0cc3446` merges local main `294f39e` (PRs 293 and 294). The only conflict was an insertion next to the updated `RetireDesign` comment in `FactoryStageLog.tla`; kept both. The merged verifier preserves the runner abandon action and mutant, the existing skip-review edge, and the owner's restart model changes. No build-authored changes to dispatch code, factory config, or the merge-approval verifier.
- The sync marker remains `07ac1ce87acdef92ee3ef9590092029100a8d27b`, the code revision of the owner's maintenance pass. The final checks also ran against the merged code; no new full sync pass was performed.

## Review notes

**Standards — ready.** Reviewed against brief base `6888567`, separating inherited main changes from the five-file build delta. The changes stay in the existing declarative machine and verifier; comments map guards to the implementation. `git diff --check 6888567...HEAD` was clean. Minor documentation lag: `SKILL.md` says D/E had no tickets when reported; the brief now says both are separately ticketed. Left the owner patch unchanged. Declined to re-review inherited feature implementations.

**Spec — ready for the revised scope; original mutation criterion deferred by coordinator.** `Restart` no longer requires `~commits` and models the report-outstanding stages plus a start that did not confirm. The added mutant changes a *log row*, not the guard: an injected `('launch', 'correct')` row is caught as off-graph `correct → build`. The same witness can occur without commits. The patch does **not** show that restoring `~commits` is caught. A follow-up needs a required transition or checked witness for restart **after `Work` sets `commits = TRUE`**, with terminal gone, descendant HEAD and no report represented by the scenario. Run that same assertion with `~commits` put back and require it to fail. The safety invariants alone do not require an action to stay reachable. The coordinator will file this follow-up. Declined to alter production behavior, reproduce D/E again, or audit the merge-approval verifier.

**Risk — no production-facing change in the build delta.** The main risk was losing one side of the overlapping retire-model merge. The combined checker reported the same known findings, and caught both the inherited abandon wildcard mutant and the restart log-row mutant. Finding D still masks other paths that emit an identical known finding; the checker cannot distinguish them until D is fixed or its finding identity changes. No persistence, wire format, public API, shared config or concurrency change was authored by this build.

## Sync-range review

This is the disposition of the covered-path changes from `b583e31` to `07ac1ce`, grouped by effect on this model. The owner did the maintenance pass; this build checked its saved result and classified the history, not a second certification. Merge-only integrations are represented by their underlying changes (including the skip-review integration `d7764f3`).

| Commits | Model disposition |
|---|---|
| `e98c6af` | Remove the no-commits guard. Report existence still limits modeled restart to the active work and unconfirmed-start positions. |
| `d727811`, `51e3f6a` | Startup fallback adds log rows and paths. Retained generated rows; the patch adds unconfirmed startup after design and exposes finding D. Resume/switch mechanics themselves are out of scope. |
| `76abc05`, `f3ea8ce`, `0a514c5` | Prepared-only retire and post-pick recovery affect reachable prepare/retire states: distinguish attempted startup and design round recorded in loop, exposing E. Closed design-question and artifact admission checks are outside the stage rules. |
| `e2f24aa` | Approval by pull URL logs the same `Approved` action when it resolves to a build. No new phase needed. |
| `87badd1`, `9a8241d` | Review entry and send-back rows are generated; patch aligns `ReviewStart` with its refusal when no row exists. Recovery events and review metadata are outside the stage rules. |
| `f5fa016` | Skip-review route was already integrated before patch application; preserve generated edge/row, publish choice and mutant. |
| `5a6e07d`, `0eb1ee7` | Integrate → review and publish → review → correct paths already covered by generated edges/rows and fixed findings A/B. |
| `1c1702a`, `1f28b70`, `9d60e7e`, `34bc9f5` | Exit repair, same-process retry and warning behavior already represented by `Exit`/retry/printed-command actions and fixed finding C. |
| `e3c321e`, `d324390` | Repo-local graph loading/docs; no hand-written transition needed for the house-graph check. |
| `a640491`, `76494ca`, `35d4790`, `7f7ec24`, `6cfc967`, `fb10faa`, `a06126e`, `e7d9fc8` | Gate annotations, review/head/check metadata, duplicate-end refusal, docket read-back, events and tally. No new modeled stage transition; exclusions documented in the skill. |
| `79090ef`, `2b06888`, `ceb12d4`, `74017b6`, `b9a8697`, `a536136`, `49d2b17` | Tip merge, queue/hand-over, typed approval and retire notifications, regate condition. No new stage transition in this verifier; approval validity is separate. |
| `5d32e46`, `8732d4b`, `f12bb81`, `03c1e53`, `bb71783` | Gate inputs/receipts, base changes and publish hold timing. The modeled gate completion and PR posting actions remain the same. |
| `493ef25`, `834469b`, `70df461`, `6ffb724`, `b9235ba`, `09c4d9f`, `4c99e76`, `6b61468`, `a14831b`, `462639f`, `8231eb1`, `e526f17` | Slot admission, claim, grant routing and cleanup. These constrain whether the procedure proceeds, not the stage path once admitted. |
| `5b268b5`, `d04d264`, `32fba0f`, `dd82310`, `152953d`, `86cb86c`, `c3507d3` | Model/provider/worker/credential/prompt changes. No additional stage transition. |
| `9d18c87`, `4b8d050`, `7ea1224`, `91e8f39`, `2b3c52c`, `27ec0c5`, `a651bc2`, `ca3b8e8`, `3908608` | Runner row declarations, scoring, filing/review/question docs, work-branch selection, design-pick rendering, naming and terminal bookkeeping. No new transition for these rules. |

After the sync pin: `8e37db6` adds row 34's abandon-to-end and `retire --keep --abandon` (model actions and wildcard mutant preserved); linked recovery receipts are events. `e555adb` updates runner rows 36/40 and owner-stop resume instructions without a modeled stage transition. Both integrated in the final gate base.

## Verification and final gates

On the merged tree, `check.py` explored 917 NoFaults states and 3,346 OneFault states; all 20 reported rule breaks were `KNOWN` (9 NoFaults, 11 OneFault), with no `NEW` or `GONE`. D is startup fallback after design logging nothing; E is an unconfirmed design round retiring silently and the next prepare logging `prepare → select`. `mutants.py` caught 16/16 after the merge (15/15 before it; PR 293 supplied the additional abandon mutant). This does not cover the deferred guard mutant. `docket check` returned `valid:true` with unrelated ticket warnings. No preview or browser check applies.

From `~/dev/utils/skills`, ran in labelled Herdr terminal `t5qf`:

```sh
nice -n 19 python3 ~/dev/utils/skills/skills/dispatch/scripts/closeout.py gate sk-xr6.49 \
  --gate 'python3 scripts/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/check.py' \
  --gate 'python3 .claude/skills/verify-factory-stage-log/mutants.py' \
  --gate 'nice -n 19 python3 skills/dispatch/scripts/run_tests.py -s scripts' \
  --gate 'uv run --python 3.9 --no-project python skills/dispatch/scripts/run_tests.py -s scripts'
```

Exit 0. Final output: `check_gate sk-xr6.49: ok` and `gates fix/sk-xr6.49-restart-model: ok`. All five commands recorded exit 0 in `builds/sk-xr6.49/gates.json` for HEAD `113dd8e2d5c560fa872e79baada580a5b0cc3446` against `294f39eed2995a17b6c57935484dbd6220c9ece0`. Worktree clean. No push or PR.

Herdr terminals started (all exited): `t5q8` pre-merge mutants, `t5qc` pre-merge gate, `t5qd` post-merge mutants, `t5qf` final gate. No agent test sessions started.
