# sk-iby: dispatch build slots

Branch `feat/sk-iby-build-slots`, commits `6890a6c` (CLI and tests) and `161822f` (queue guidance and brief). No push. No tracked changes left; pre-existing untracked `.pi/` untouched.

Dispatch accepts `waiting_for_slot` as accounted, not work. `start` explains unset and reached limits for slot waits and unclaimed tickets outside `next`. The queue delegates slot waits to docket, without a hold or owner step. Every brief now limits heavy commands.

## Evidence

- Red: both slot reasons exited 1 (unknown pickup); four launch cases gave generic refusals. Green: 4 focused go-state tests and 7 launch tests passed, including unknown pickup exit 1, both reasons, stopped and held precedence and legacy `no limit configured` with null remaining and a populated `next`.
- Ten fresh interactive read-only Astra sessions, same simulated first wake with one `waiting_for_slot` Go ticket, unset global limit and empty `next`. No scenario commands executed. Before: 0/5 launched, 0/5 held, 5/5 filed an owner step, 0/5 notified and stopped. After adding a Slots condition: 0/5 launched, held or filed a step; 5/5 told Ryan once and stopped: “Ryan, nothing can launch until you set a global build limit.”
- `launch.py prepare` via LaunchTest's scratch repo generated `builds/demo-1/brief.md` with one heavy command at a time under `nice -n 19`, about a quarter of cores via stack settings, focused tests then one full gate.
- Dispatch SKILL.md: 9,775/9,800 bytes. Kept direct and epic Go, holds/ownership first, owner asks even if empty, pickup/label recheck, no unclaimed IDs, launch without reapproval only from `next`, capacity before/after, retry unreadable Herdr, owner-only Go and limits, holds preserving Go, release and dependency rules, owner steps for ticket-specific action. Wake-ups unchanged. Recheck byte cap when combining siblings.

## Standards

Ready. No findings or exclusions. Reviewed `70a7b251f567cfd4b892d930dae316c62c4aa8d5...HEAD` against AGENTS and baseline. Extended the pickup table in place and used existing CLI fixtures.

## Spec

Ready. No findings. No docket changes. Verified 0dt's spec and CLI tests; 8oi is deferred with no implementation worktree or tests available. Its ticket and acceptance cases confirm the names in sk-iby. Live future docket integration excluded; tested the wire contract with fakes.

## Risk

Ready. No findings. New pickup recognition does not authorize a launch: `start` still requires unclaimed plus inclusion in `next`. Existing held/stopped diagnostics win. Fake CLI tests verified refusals without `hc run` and a successful legacy launch. No persistence, config or locking changes. No exclusions beyond the unavailable future binary.

## Final gate

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 174 tests in 45.550s, OK, exit 0.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: valid true, errors [], legacy_skipped 28. Stale Go marks on closed sk-8d0 and sk-9ro.5. Left untouched.
- `git diff --check` clean. Standards/Spec/Risk: 0/0/0 findings, none open or needing fixes.

## Try it

From the branch run `python3 -m unittest skills.dispatch.scripts.test_launch -k build_limit -k legacy_capacity` and `python3 -m unittest skills.dispatch.scripts.test_go_state -k waiting_for_slot`. Expect OK without real launches. No browser or preview applies.

No implementation work remains. Coordinator owns publication, ticket closure and terminal removal. Killed before sessions t1p9 t1pb t1pc t1pd t1pf and after sessions t1ph t1pj t1pk t1pm t1pn. Gate t1pr exited 0.
