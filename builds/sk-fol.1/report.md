# sk-fol.1 report

## Result

Rewrote `skills/dispatch/SKILL.md` on `feat/sk-fol.1-dispatch-hc`.
Commit: `c9b10b4` (`Rewrite dispatch over hc (sk-fol.1)`).
Base: `271fbf02bf97a0c0be8992b6bb167c3b323b4e95`.

The documentation rewrite is ready for coordinator review. The watched end-to-end acceptance run is still outstanding; terminal cleanup has a known hook blocker. No push, PR or merge was performed. The ticket remains open.

## Changed

- Native interactive `hc` launch with ticket/space labels, coordinator parent, `--outlive-parent`, explicit model and child-command `FOREMAN_SESSION` for preview ownership.
- One standing-rules block at the top of the brief template. Questions and report paths travel through `hc send`; reports remain files in the main checkout.
- All seven states and twelve transitions from the spec, plus the initial launch event. The table includes failed initial delivery, done-without-report, same-turn escalation, error/exit from needs coordinator, and abandonment from every non-closed state.
- Label-based coordinator recovery, address re-announcement and round-specific reports. Existing files are read on recovery; a file alone is not silently treated as a received report.
- Preserved billing/model choices, usage-limit transitions, holds, reset rules, three-round review escalation, preview handoff, gate/review/rendered checks, try-it acceptance and cleanup checks.
- Coordinator publication on named feature branches only; no main/master pushes, and no merge without Ryan's approval of that PR.
- Removed the retired transport and service instructions from the skill. No existing references directory was present. Old scripts, `foreman-wait`, `orient`, and root `AGENTS.md` were left untouched as briefed.

## Verified

- Read `hc --skill` and launch/wait/send/list help, the spec decisions 13–22, state table, design flows, research and pi-probe notes.
- `python3 scripts/check.py`, including after commit: **68 skills, always-on ~2477/2500 tokens, 0 errors**.
- `python3 -m unittest discover -s skills/dispatch/scripts -p test_try_it_brief.py`: **1 test passed**; browser/preview/walkthrough report slots retained.
- `foreman check`: **tickets valid**.
- `git diff --check`, including the committed diff against the base: passed.
- Static checks: 13 transition rows (launch plus the 12 spec transitions), all seven states, launch/recovery invariants present. No matches in the rewritten skill for tmux, board, scrollback, retired launcher/helper names, or foreman service commands. This check deliberately excludes the old scripts reserved for sk-fol.3.
- Live read of this build (`t6`): parent `t1`, ticket `sk-fol.1`, space `sk-fol-1`, correct worktree, `die_with_parent=false`, native `reported=true` and working status. Its direct pi launch had no `first_message` field.
- The single allowed harmless shell probe (`t7`, name/space `sk-fol-1-env-probe`) exited 0. `hc get` confirmed parent `t6`, probe ticket/space labels and `die_with_parent=false`; `hc read` showed the intended `FOREMAN_SESSION`, child terminal ID and worktree cwd. No child agent was launched.

## Coordinator calls

These were approved by coordinator `t1`, not attributed to Ryan:

1. Require `first_message.sent` when present. If absent on a direct pi launch, confirm delivery from `hc read` or the build's acknowledgment; startup idle is insufficient. Unconfirmed delivery is failed.
2. Preserve first-turn model pinning. If Bifrost cannot guarantee it, stop and ask Ryan rather than launching idle and sending the brief later.
3. Terminal removal belongs to the coordinator. Do not route around a hook refusal.

## Cleanup blocker and remaining verification

The house guard's bare-delete rule also matches `hc rm`. It blocked the probe's compound get/read/remove command before execution, and even blocked a message quoting that command. Separate get/read calls succeeded. No removal was retried through another interpreter or spelling.

Per `t1`, **leave finished terminal t7 for the coordinator**. Builds and coordinators cannot complete terminal removal through the current guard until the hook is fixed. The skill names this blocker and leaves close-out open instead of bypassing it.

Not verified here:

- Watched pi E2E: visible space screenshot, forced question/answer round, missing-report handling, report receipt, full close-out and terminal/space disappearance. This is the coordinator's assigned acceptance run.
- Trust prompt reporting (not reproduced by the earlier probe either); the explicit stopped-without-report fallback is documented.
- Live model switching, first-turn Bifrost pinning, provider limits, coordinator/core restart or resumed parent notification. No services were restarted and no settings changed.
- Fresh-context behavior trials: the brief permits only one harmless shell child, not agent trials. This is a reference/protocol migration checked by diff, state coverage and the bounded CLI probe, not a claim that repeated agent compliance was measured.

## Self-review

### Standards

Checked the diff against the local instructions and writing-for-agents guidance. The lifecycle is an explicit table; the common brief rules live in one block; native manuals remain the CLI authority. No unresolved Critical or Important documentation findings. Declined to judge repeated-agent compliance without authorized trials.

### Spec

Checked decisions 13–22 and every state-table rule. During review, made acceptance of the current try-it SHA explicit and retained incomplete-frontier reporting. The cleanup blocker is disclosed rather than counted as successful cleanup. Script deletion, orient, root edits and watched acceptance remain with their assigned work. No unresolved Critical or Important rewrite findings; runtime acceptance remains open.

## Proposed root AGENTS.md line

Replace the existing build-session sentence with:

> Build sessions run as Herdr terminals through `dispatch`; coordinators launch pi builds in isolated worktrees, and builds send questions and report paths back with `hc send`.

## Worktree

Only `skills/dispatch/SKILL.md` was committed. The pre-existing untracked `.pi/` directory remains untouched. No preview was started. The report is at the exact main-checkout path requested by the brief.
