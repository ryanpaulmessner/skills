# we-e1m / sk-9ro.3 — verified

Commit `f9d811b88d53c48f9e538c8235c40a6c9b2417a7` on `fix/we-e1m-analysis-dock-tests`. Clean worktree. No push or PR.

## Cause and evidence

The page already worked. Chromium on the preview showed both elements still present at click time. A MutationObserver measured removal 4.4 ms after Close panel and 12 ms after Cancel. What it checked was already selected before Cancel, so checking it first didn't synchronize the test. Wallaby's `refute_has` queries for one match and fails immediately if it finds one. Both tests could see the previous LiveView render. No intentional behavior change made the expectations stale: `7003e55` introduced the dock assertion and `c5023ee` the follow-up assertion.

Changed `we_go_next/test/support/pages/analysis_entry_page.ex:39` and `analysis_page.ex:262` to use `assert_has(css(..., count: 0))` so Wallaby retries until no visible matches remain. Check the retained review tab after removal. No app change.

Screenshots in `evidence/`: `before-{open,closed,follow,cancel}.png` and `after-{open,closed,follow,cancel}.png`. Taller `ask-follow-up.png` and `cancel-question-picker.png` show the context below the picker. After the fix Chromium again saw both removals (4.6 and 4.4 ms), the Death Recap URL without analysis, and `aria-selected=true` on What it checked.

## Gates

From `we_go_next`, exported `MISE_ZIG_VERSION=0.15.2 MIX_TEST_PARTITION=_dockfix` for every test and quality run. Test DB `we_go_next_test_dockfix`.

- Base `3c15d33b3eee0a3b11930283ee892a94278bb300`: full suite 1 failure (follow-up). `mix test test/features/analysis_entry_test.exs:93 --repeat-until-failure 4` reproduced the dock failure separately. Both were Wallaby.ExpectationNotMetError, one visible match.
- The brief's literal `mix test test/we_go_next_web/live/analysis_entry_test.exs test/we_go_next_web/live/analysis_test.exs` exited 0, 7 tests, but the second file doesn't exist. The actual failures are in `test/features/`. `mix test test/features/analysis_entry_test.exs test/features/analysis_test.exs` passed: 4 tests, 0 failures.
- `mix format test/support/pages/analysis{,_entry}_page.ex` and `git diff --check` clean.
- `mix test`: exit 0, 7 features, 633 tests, 0 failures, 7 skipped. No extra exclusions.
- `mix quality`: exit 0, no compile warnings, Credo 3617 mods/funs, no issues; 7 features, 633 tests, 0 failures, 7 skipped.

## Standards

Ready, 0 findings. Reviewed `git diff 3c15d33...HEAD`: two page-object assertions only, no sleeps, new abstractions or production changes. Declined: none.

## Spec

Ready, 0 findings. Verified both original failures and unchanged UI semantics. The path discrepancy above is in the brief, not the implementation. Declined: none. Remaining: coordinator publication, ticket closure and preview cleanup.

## Try it

Running `devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service`, owner `try-it-sk-9ro.3`, http://127.0.0.1:4120, DB `we_go_next_preview_we_go_next_e0a5cbd7d0d7`. Verified with `devserve ls --json`. Already seeded; these are the reproduction commands for a fresh preview at this worktree, not needed now:

```bash
cd /home/rpmessner/dev/games/wow-addons/wgn-devserve/we_go_next
DEVSERVE_OWNER=try-it-sk-9ro.3 devserve up
unit=devserve-we_go_next-we_go_next-e0a5cbd7d0d7.service
pid=$(pgrep -P "$(systemctl --user show "$unit" -p MainPID --value)" -x beam.smp)
db=$(tr '\0' '\n' < /proc/$pid/environ | grep '^DATABASE_URL=' | cut -d= -f2-)
if [[ $db == */we_go_next_preview_we_go_next_e0a5cbd7d0d7 ]]; then
  PREVIEW=1 DATABASE_URL="$db" MISE_ZIG_VERSION=0.15.2 mix run -r test/support/analysis_entry_fixture.ex -e 'f = WeGoNext.AnalysisEntryFixture.create(); q = WeGoNext.AnalysisEntryFixture.question(f); IO.inspect({f.dim.source_encounter_key, f.log.id, q.id})' 2>&1 | tail -10
fi
```

1. Open http://127.0.0.1:4120/encounters/entry-1?tab=damage → Show analysis panel → Why did this pull wipe? → Death Recap → Close panel. The panel disappears, Show analysis panel returns and Death Recap stays selected. The synthetic fixture has a stale-document banner and no death recap rows.
2. Reopen the panel, select the saved question, then Open full analysis → What it checked → Ask a follow-up. Scroll to Cancel under the choices, above “Follow-up to”. Cancel removes the picker and context and keeps What it checked selected. Do not submit the blue Ask button. No model used on the preview.
