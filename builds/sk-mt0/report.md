# sk-mt0 — ready for coordinator review

Commit `12d35d489fe043da69ea56b81b85f9e1dc29e99e` on `feat/sk-mt0-needs-design-pickup`. Local main still at review base `c265a8f9ad291fc2db89e4852761e2dd05745c65`. No push. Only pre-existing untracked `.pi/` remains.

## Standards

No findings. The CLI still reads one queue snapshot. The fake docket models `why` on Go rows and omits design waits from plain ready. Existing tests and the Next Go line are unchanged. Dispatch is 9,779/9,800 bytes. No launch change needed: the existing Design clause requires an approved pick.

## Spec

Fixed the unknown pickup failure. `go-state.py` lists `{id, why}` for missing, incomplete and not_approved as work. Pending stays in queue membership but adds nothing to output. Absent or unknown reasons exit 1 with the ticket ID. Plain stalled isn’t a stopped terminal, so it produces no duplicate. A stopped terminal and a design proposal need two different actions: retain terminal evidence in needs_attention alongside needs_design. The dotfiles stop hook checks stalled, not pickups.

Before: “building … held or `waiting_for_slot`, none `unclaimed`” with no design instructions. After: `needs_design/pending` is also accounted. One bullet directs missing/incomplete to the design pass and `--kind design` per `to-tickets`, not_approved to Ryan’s answer and `--supersedes`, pending to no action.

Fresh read-only Astra sessions saw the same missing x-1 and pending x-2 scenario. Before 0/5 started the design pass (four suggested choice questions outright or conditionally; one declined). After 5/5 ran through the design-pass plan and left x-2 alone. All ten left the pending ask alone. Read and stopped with hc kill: before t1xz t1y5 t1y6 t1y7 t1y8; after t1yj t1yk t1ym t1yn t1yp.

## Risk

No open code findings. The new JSON key is optional like skipped: no change to old queue output, verified by the unchanged exact-object test. Four new CLI tests failed first (five failures: unknown pickup), then passed, including stopped-build overlap and unknown/absent why.

**The needs_design row itself was not reproduced live.** In an isolated Git repo with temporary HOME/config/data and docket-2jf symlink first on PATH, both design demo-3gg and control demo-d45 stayed deferred even after update --status open: “Still in Backlog: no approved epic. Mark go to bring it back.” No owner action attempted. Both ready lists were empty; go-state returned empty/4. Capacity JSON included `excluded.needs_design: 0` though capacity help didn’t list exclusions. Stalled returned no tickets and “Pull request read skipped.” Cannot independently confirm asked vs stalled, plain-ready filtering on open tickets, or nonzero exclusion counts without owner Go.

Accepted help fallback: ready --help says “Plain ready omits them until then. With --go, JSON reports pickup needs_design and why.” --skill says “`missing` needs a proposal, `incomplete` needs evidence, `pending` awaits the owner and `not_approved` needs revision or a change of scope.” No observed contradiction.

## Final gate

- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 217 tests in 73.363s, OK.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors.
- Main checkout `docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`.
- `git diff --cached --check`: clean before commit.

Remaining: coordinator publication and closure. Recheck byte cap if merging the sibling’s Next Go change. Live row verification needs owner-marked scratch data. No user-facing preview.