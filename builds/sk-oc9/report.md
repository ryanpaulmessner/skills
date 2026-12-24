# sk-oc9 report

## What changed (commit 86cb86c, HEAD of feat/sk-oc9-worker-prompt)
- `factory/workers/builder/worker.md`: body now holds every fixed rule from the old template: standing rules, ticket-status rule, required skills (`verify-before-claiming`, `code-review`), devserve/walkthrough, build loop and report format. Front matter and model are unchanged.
- `skills/dispatch/brief-template.md`: keeps task fills (Goal, Read first, Skills fill, Decisions, Scope, Browser checks, Design, Done when), `## Tickets`, the gate-record line with this build's worktree, and a new `## This build` block of per-build values: ticket, coordinator terminal, worktree and branch, main checkout, build name, base, report path, test-session model.
- `model_fallback.worker_body()` reads the body. `launch.py start` builds the prompt as `<worker body>\n\nRead <brief> and do what it says.`
- Rounds: `launch.py round` goes through `start`, so round prompts (live send and new terminal) prepend the worker body again. I chose "prepend the body again", not "name a brief that carries the rules", because round briefs no longer carry rules. Tested with the live-send round tests.
- `launch.md`: two references to "Standing rules" now point to the worker's standing rules. Added a sentence on the split.

## Rules reworded (none dropped)
Per-build values became `<placeholders>` that point at `## This build`: coordinator address, worktree and branch, main checkout, ticket label, test-session model, report path, base, and the evidence and walkthrough paths. Other changes:
- "this brief" became "the brief".
- The duplicate "You are a build session. Your coordinator is … terminal {coordinator}" is kept, with the address moved to This build.
- The worker's `## Skills` and `## Browser checks` sections were renamed "Required skills" and "Previews and browser checks" so they don't share a heading with the brief's fill sections.
- The Tickets line `{tickets}. The coordinator has claimed…` split: tickets stay in the brief, the sentence moved to the worker.
- Script check: every old template line without a placeholder appears exactly once in worker body + template. The reworded ones are listed above.

## Evidence
- New test `test_first_prompt_starts_with_worker_body_then_brief_without_repeating_rules`. It checks that the prompt starts with the body, each worker rule appears once in the prompt and not in the brief, and the brief has no Standing rules, Build loop or Report back.
- 8 existing prompt assertions and 6 brief-content assertions in `test_launch.py` were updated to the new split.
- Gates, run at 86cb86c and recorded via `closeout.py gate`: `python3 scripts/check.py` (0 errors), `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts` (717 OK), `uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts` (717 OK), `python3 .claude/skills/verify-factory-stage-log/check.py` (no rule breaks). `closeout.py gate` printed `gates feat/sk-oc9-worker-prompt: ok`.
- Multi-line `hc send` to a live terminal: probed on a scratch `cat` terminal (t306, killed with `hc kill t306`). Delivered as one submission. Not probed against a live pi build.

## Review (Standards, Spec, Risk, in this session)
- Standards: the change follows the template and worker split with no new abstraction. No findings.
- Spec: all done criteria hold. Open point: the prompt names the brief rather than inlining its text, so the model reads the brief as its first action. That avoids stale text when `start` rewrites the Design section.
- Risk: the prompt is now several KB and multi-line. It goes through argv (tested) and `hc send` (scratch probe only). Open: an operator should watch the first live round send to a real pi.
- Out-of-scope files touched, for gates:
  - `test_closeout.py`: five assertions used `'hc kill' not in calls`, and the call log now contains the prompt text, so I changed them to match lines starting with `hc kill`.
  - `test_try_it_brief.py`: it read the old template, so it now reads the worker body.

## Remaining / discovered work
None. Test sessions started: t306 (killed).
