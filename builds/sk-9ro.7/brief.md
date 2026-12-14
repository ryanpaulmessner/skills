# Brief: sk-9ro.7 — Register GW2 with devserve by following the recipe

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in two worktrees: /home/rpmessner/dev/utils/skills-gw2 on feat/sk-9ro.7-register-gw2 (skills repo: recipe fixes and the proposed config entry) and /home/rpmessner/dev/games/gw2-devserve on feat/sk-9ro.7-devserve (GW2 repo: the app changes). One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized in both worktrees. The coordinator owns publication. GW2 has no remote and no tracker: commit on its branch only, never on its main.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- If a guard refuses a command, do not route around it in any form; report the exact command and refusal.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-9ro.7 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-9ro.7/report.md, not inside a worktree. Then run `hc send t75 "[sk-9ro.7 report] /home/rpmessner/dev/utils/skills/builds/sk-9ro.7/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.

## Goal
GW2 runs as a devserve preview from a worktree, registered by someone who did not write the recipe, and whatever that person had to guess is fixed in the recipe.

## Read first
- /home/rpmessner/dev/utils/skills-gw2/AGENTS.md; `docket show sk-9ro.7` in /home/rpmessner/dev/utils/skills
- The recipe, and only the recipe, as your instructions for registering: skills/devserve/configuration.md ("Add a Phoenix app") and skills/devserve/SKILL.md. Follow it literally first. Keep a running list of every place you had to guess, look elsewhere or found it wrong; that list is a deliverable. Only after you have hit a gap may you look at how We Go Next was done (/home/rpmessner/dev/utils/skills/builds/sk-9ro.5/apps.toml and report.md).
- /home/rpmessner/dev/games/gw2-devserve/AGENTS.md (GW2 house rules: `mix precommit` is the done gate, `Req` for HTTP) and ~/dev/AGENTS.md Elixir house rules
- /home/rpmessner/dev/games/gw2-devserve/config/runtime.exs and dev.exs (PORT is read with default 4002; DATABASE_URL is read only in prod today)

## Tickets
sk-9ro.7. Start with `docket update sk-9ro.7 --status in_progress` in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd` where GW2's config change has a testable seam; otherwise prove by running.
- `verify-before-claiming` before writing the report.
- `code-review` on both diffs (skills against abf171f5fa56201109fc4b15c8c352a4bea454b7; GW2 against its main): Standards, Spec, and Risk for the config change (it must not alter prod or plain dev behaviour). Run axes in this session. Fix Critical and Important findings, then re-run the gates.
- `writing-for-agents` for recipe edits: change only what you actually tripped on.

## Decisions already made
- Ports 4130-4139 for GW2 (4120-4129 is We Go Next). Entry in `~` form, as the dotfiles-managed file requires.
- Do not edit ~/.config/devserve/apps.toml (it is a link into dotfiles, owned by another coordinator). Prove with a scratch config: copy the installed apps.toml into a temporary folder, add the GW2 entry, and run devserve with `DEVSERVE_CONFIG_DIR` pointing there. Put the final GW2 stanza in /home/rpmessner/dev/utils/skills-gw2/builds/sk-9ro.7/apps.toml for the coordinator to hand over. ~/.local/share/devserve/pg.env already exists (mode 600); read it only through devserve.
- The owner's preview rule: a preview never writes, spends or acts outside itself without a user click; outside reads are allowed. GW2 calls the Guild Wars 2 API and may have scheduled jobs (Oban or similar): with PREVIEW=1, anything that would write or act outside on a timer must be off; reads on a user click are fine. Report what you found and what you turned off.
- GW2's dev config must honour PORT, DATABASE_URL and PREVIEW=1 the way the recipe says, without changing behaviour when those are unset.
- Tests in the GW2 worktree need their own database: name it per checkout (for example via MIX_TEST_PARTITION if the config supports it; if not, say so and add the smallest change that does).

## Scope and boundaries
- Skills worktree: skills/devserve/configuration.md and SKILL.md (recipe fixes only), builds/sk-9ro.7/.
- GW2 worktree: config/, and the minimum elsewhere the preview rule requires. No refactors.
- A sibling build runs in ~/dev/games/wow-addons/wgn-devserve with a We Go Next preview (owner try-it-sk-9ro.3, ports 4120-4129): do not touch its preview, unit or database. `devserve ls` will show it.
- Off-limits: ~/dev/games/gw2 main checkout, ~/.config, ~/dev/dotfiles.

## Browser checks
After registering in the scratch config: from /home/rpmessner/dev/games/gw2-devserve run `DEVSERVE_CONFIG_DIR=<scratch> DEVSERVE_OWNER=try-it-sk-9ro.7 devserve up`; confirm the URL is in 4130-4139 and `devserve ls --json` (same DEVSERVE_CONFIG_DIR) shows this worktree and owner; load the home page and two more pages in a browser or with curl and record status codes and one screenshot into /home/rpmessner/dev/utils/skills/builds/sk-9ro.7/evidence/. Then `devserve down <unit> --drop-db` and show no unit and no database remain. Then bring it up once more and leave it running for the owner to try, with the exact command in the report.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- The list of recipe gaps is in the report and each is fixed in the recipe (or stated as not a recipe problem).
- GW2 preview up in range, pages load, teardown clean, then left running under owner try-it-sk-9ro.7.
- `mix precommit` in /home/rpmessner/dev/games/gw2-devserve passes (own test database); zero compile warnings.
- `python3 scripts/check.py`, `python3 -m unittest discover -s skills/devserve/scripts` in /home/rpmessner/dev/utils/skills-gw2, and `docket check` in /home/rpmessner/dev/utils/skills pass.

## Report back
At the standing-rules report path: what changed in each repo, the recipe gap list, evidence, review findings per axis, remaining work, commit SHAs per repo, final gate output. Include a `## Try it` block: the exact command to start the preview (with DEVSERVE_CONFIG_DIR until the entry is installed), URL, what the owner should see, and how to take it down. Then send the report path as specified above.
