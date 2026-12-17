You are a build session in the skills repo (/Users/ryanmessner/dev/skills-worktrees/fallback-policy, branch feat/fallback-policy). A coordinator session (foreman-board) dispatched you and will read your output. Work autonomously; ask only when a decision is genuinely the user's.

## Goal
Build sk-kxn: write the model fallback policy for Pi builds once, in the dispatch skill, so coordinators stop posting cards that ask Ryan what he has already answered (usage limits, and reviews stuck after several fix rounds). Make `pi-wait` report enough for the coordinator to apply the policy without a card.

## Read first
- `AGENTS.md` in the skills repo; `/Users/ryanmessner/dev/utils/skills/tickets/sk-kxn.md` (main checkout).
- Retro finding 3: `/Users/ryanmessner/dev/foreman/notes/2026-11-13-retro-coordinator-workflows.md`.
- `skills/dispatch/SKILL.md` (step 3 "Billing" and "Choosing the model", step 4 exit 5 LIMITED, step 6 close-out fix rounds), `skills/dispatch/scripts/pi-wait` and its tests.
- `writing-for-agents` skill before editing any SKILL.md.

## Tickets
sk-kxn (files tracker, skills repo). The coordinator claimed it. Do not create or close tickets; report new work in your report.

## Skills
- `tdd` for any `pi-wait` change (it already has tests under `skills/dispatch/scripts`).
- `writing-for-agents` for every SKILL.md edit. Keep edits short; each rule in one place.
- `verify-before-claiming` before writing the report.
- `code-review` on your own diff against 25637f8c1a35d82397b21e22af1f874060f3784c before printing the marker: Standards and Spec (sk-kxn). Run the axes one after another; spawn no subagents. Fix every Critical and Important finding.

## Decisions already made (Ryan's past answers, now the policy)
- Default Pi model stays `openai-codex/gpt-6-astra` (his subscription); Opus 5.5 in Pi bills as API usage; never Sonnet or Haiku in Pi. Keep the "really complex slices" list for choosing Opus up front.
- **Astra usage limit on a running build:** do not ask. Continue the same build on `anthropic/claude-opus-5-5` (the session switches model; note the prompt-cache cost is accepted), and send `foreman progress <ticket> "Astra limit; continued on Opus"` so the board shows it. Ryan chose "Switch to Opus" every time on 11-10, and said "have a way to fallback to other models".
- **Ask only when** Opus is also limited, or Ryan has said in chat or on a card to hold builds. Then post the usage-limit card as today.
- **Ryan resets Astra** ("I've used my reset", or a peer note): new builds go back to Astra; builds already running on Opus finish on Opus.
- **Stuck review:** after 3 fix rounds on one ticket without a clean review, run the next round on Fable (Ryan answered "use fable 5.2" twice). Find the exact Pi model id with pi's model list; if no Fable model is listed, write that in the report and keep the rule with the id left for the coordinator to fill.
- Find how a running pi session switches model (a pi command such as `/model`, or the Bifrost pin used before: send Escape, C-u, then `/bifrost pin` alone, because `/bifrost pin <id>` opens an autocomplete menu). Write the exact keystrokes in the skill. If `pi-wait` can print the provider and model in its LIMITED line, do that, with a test.
- Where the old copies are: dispatch step 3 (Billing) is the one place; step 4 LIMITED points to it. The coordinator removes the copies outside this repo (its handoff, the work memory `feedback-pi-astra-only.md`, slice-loop in ~/dev/work). List in your report every other copy you find inside this repo; replace each with a pointer.

## Rules
- Write only in this worktree and in /Users/ryanmessner/dev/utils/skills/builds/sk-kxn/. Do not touch the skills main checkout (other sessions have uncommitted work there), ~/.claude, ~/.agents, ~/.pi or any config.
- No commits, pushes, merges. No real board asks. Do not send keys to any live tmux pane; test model switching only in a pi session you start yourself in a scratch tmux server (`tmux -L fp-test`), and kill that server by its own socket when done.
- **Stop processes by PID only.** Never `pkill -f`, `killall` or a pattern kill.

## Browser checks
None: no UI.

## Build loop
Use the `foreman` skill's best-effort sender for `foreman progress sk-kxn "<milestone; next step>"` at milestones.
For a build-time question you cannot answer, run `foreman ask decision sk-kxn --question "<question>" --text $'What: …\nPart of: fm-ua3, coordinator workflow follow-ups\nFrom: found while building sk-kxn\nWhy now: …' --option "<A>" --option-detail "<A>=<what happens>" --option "<B>" --option-detail "<B>=<what happens>" --recommendation "<A>"` directly, then `foreman wait <id> --timeout 7200` in your shell. Resume only with `state: answered`.

## Done when
- The policy above is in dispatch in one place, with the model-switch keystrokes; step 4 LIMITED and close-out fix rounds point to it.
- `python3 -m unittest discover -s skills/dispatch/scripts` passes (the known `test_done_beats_idle` flake may fail once; re-run it alone).
- `/opt/homebrew/bin/python3 scripts/check.py` passes.
Work until every item holds. Hand off early only above about 85% context, at a green point, with a precise list of what remains.

## Report back
Write /Users/ryanmessner/dev/utils/skills/builds/sk-kxn/report.md: what changed, evidence, review findings per axis (fixed and left open), the copies outside this repo for the coordinator to remove, final gate output. Use the best-effort sender for `foreman report sk-kxn --path <report path>`. Then print FALLBACK-POLICY DONE alone on the last line.
