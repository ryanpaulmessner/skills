# Brief: sk-fol.1 — Rewrite dispatch over hc

You are a build session. Your coordinator is the Claude Code session in Herdr terminal `t1`.

## Standing rules

- Work only in this worktree: `~/dev/utils/sk-fol-1` (branch `feat/sk-fol.1-dispatch-hc`). One writer per worktree.
- Never push, open a PR or merge. Commit granularly on this branch; the coordinator pushes.
- Never run a foreman service verb (ask, wait, answer, card-reply, epic, dispatch, progress, report, review, changes, commit, attach, detach, session, coordinator) and never start the foreman units. Ticket and document verbs are fine.
- Never stop or restart herdr-core or quit the Herdr app. Never kill, send to or remove a terminal you did not start.
- A question for the user goes to the coordinator: `hc send t1 "[sk-fol.1 question] <question, with your recommended answer>"`. Then wait for the answer in your own terminal. Do not guess on anything that changes what gets built.
- When done, write your report to `/home/rpmessner/dev/utils/skills/builds/sk-fol.1/report.md` (that exact path, in the main checkout), then run `hc send t1 "[sk-fol.1 report] /home/rpmessner/dev/utils/skills/builds/sk-fol.1/report.md"`.

## Read first

1. `CLAUDE.md` in this repo, and the `writing-for-agents` skill (you are editing a skill agents read).
2. The ticket: `tickets/sk-fol.1.md`, and its epic `tickets/sk-fol.md` (rules a build session keeps).
3. The spec: `~/dev/dotfiles/docs/specs/herdr-workspace.md`, decisions 13 to 22 and the build-session state table. The design pack beside it (`herdr-workspace.design.md`) has the flows.
4. `skills/dispatch/SKILL.md` and its `references/` and `scripts/` as they are now.
5. `hc --skill` (the authority on driving terminals; do not copy its text into the skill) and `hc run --help`, `hc wait --help`, `hc send --help`, `hc ls --help`.
6. Research: `~/dev/dotfiles/builds/dot-7zo.2/report.md` (how builds run on hc) and the notes on `~/dev/dotfiles/tickets/dot-7zo.10.md` (pi probes: pi reports status to hc natively; status `done` was the reliable signal; `--label herdr.space=<name>` gives a child its own visible space).

## Build

Rewrite `skills/dispatch/SKILL.md` (and its references) as a thin skill over `hc`, per the ticket. Keep the house content: the brief template, the model and billing policy, the usage-limit rules, the three-round stuck-review rule and the close-out checks. Remove every tmux, board and scrollback-scraping instruction. Put the standing rules every brief repeats in one block that the coordinator pastes at the top of each brief (this brief's "Standing rules" section is the first draft of that block). Describe how a restarted coordinator finds its builds by label and re-announces its address. State the push rule as the repo now has it: the coordinator pushes a named feature branch and opens a PR; main and master are never pushed; a PR merges only after Ryan approves it; builds never push.

How this very build was launched, as the working example to generalise:

```
hc run --bg --outlive-parent --name sk-fol-1 --cwd ~/dev/utils/sk-fol-1 \
  --label ticket=sk-fol.1 --label herdr.space=sk-fol-1 \
  pi "Read /home/rpmessner/dev/utils/skills/builds/sk-fol.1/brief.md and do what it says."
```

Out of scope: do not delete the old scripts or the `foreman-wait` extension (ticket sk-fol.3), do not rewrite `orient` (sk-fol.2), and do not edit `~/dev/AGENTS.md` (outside this repo: put the proposed build-session line in your report). The end-to-end run with Ryan watching is the coordinator's job after your report; make the skill ready for it.

You may launch at most one scratch child terminal running a harmless shell command to confirm a flag behaves as you describe; remove it afterwards.

## Done when

- The rewritten skill covers every state and event in the spec's build-session table, and every rule under it.
- `python3 scripts/check.py` reports 0 errors and stays within the always-on token budget.
- No instruction in `dispatch` tells an agent to use tmux, the board, or a foreman service verb.
- Your report lists what changed, what you verified and how, anything you could not verify, and the proposed `~/dev/AGENTS.md` line.
