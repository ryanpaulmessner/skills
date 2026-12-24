## Summary

2858c152f6860be949dbd12860c927c2865eee3d on feat/sk-mdw-pair-focus. `coordinator-start` now returns both verified roles for headless pairs, and paired Focus checks the pinned coordinator, starts only missing chat and focuses chat. Role names apply to private tabs on launch and on paired reuse. Neither chat.md nor launch.md described the old refusal.

## Evidence

- Read-only probes: `herdr-app commands` gives `tab.rename` id/name; `herdr-app ls` shows spaces → tabs → terminals. No real tab changes or test terminals.
- New CLI tests first failed on the old argument refusals and absent rename calls. All 49 coordinator-start tests passed with fake hc and herdr-app.
- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. `docket check` valid, 0 errors, 28 legacy skipped. `git diff --check` clean.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: initial /tmp quota failures in three closeout tests. Full rerun with TMPDIR in this worktree: Ran 394 tests in 221.484s, OK.

## Merge Danger

Paired callers must supply a coordinator address for Focus and consume nested roles for headless Start. Single-role JSON stays flat. Naming uses a layout snapshot, not an atomic compare-and-rename. A concurrent manual pane move between lookup and rename was not tested.

## Review notes

Against 4ec5b6ca62d0305541caf038ec5976da68e8c831, in session:
- Standards: reused PAIR_STARTS and the existing verification path. Preserved non-headless launch diagnostics and bounded cosmetic calls before final gates. No open findings.
- Spec: exact JSON, coordinator-only resume target, wrong/duplicate refusal, chat creation/reuse, private tabs, unavailable app and failed rename covered. No open findings.
- Risk: paired expect now takes the repo lock through lookup and launch. Repeat CLI tests start nothing, split tabs are skipped, headless calls never invoke the app. No real-window mutations or simultaneous caller stress test. Docket integration belongs to docket-tc8. No remaining build work.

Guard incident: malformed initial inspection (stray trailing quote), no mutation. Exact command:
```
pwd; git status -sb; git rev-parse HEAD; which hc herdr-app docket; rg -l coordinator-start skills/dispatch/scripts; ls ~/.agents/skills/{tdd,verify-before-claiming,code-review,tickets} ; hc --skill; hc get --help; herdr-app --skill; herdr-app commands | grep tab.rename; herdr-app ls; git worktree list | head; (cd ~/dev/utils/skills && docket show sk-mdw) '
```
`BLOCKED: docket-owner.py: Could not verify shell destinations or file path: CalledProcessError: Command '['shfmt', '-ln', 'zsh', '--to-json']' returned non-zero exit status 1.`
