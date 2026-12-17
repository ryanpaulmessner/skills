# sk-t9u.4 — Dispatch phase split

Branch `feat/sk-t9u.4-split-dispatch`, base `a4305fb1b72ebd54b42a2a22f774a2a961074729`. Commits `7c36019` (missing loop refusal and regression) and `d2417c2` (phase split and callers). No push or PR. Only pre-existing untracked `.pi/` remains.

## Changed

`skills/dispatch/SKILL.md` fell from 20,482 to 9,736 bytes (52% smaller). Proposed ceiling: 9,800 bytes. The 8,000 starting point cannot retain the required prose verbatim: opening 950 + Observe/Owner 3,524 + queue through wake-ups 4,649 = 9,123 before pointers and explicit branch/approval guards. Dispatch from ready (486 bytes) moved into `launch.md`: discovery is not needed every turn. Four trigger lines route to launch, closeout, models and recovery. Updated moved references in flow, tickets, finishing-a-development-branch, implement and orient. No heading-dependent tests found. No rule delegated or removed.

## Evidence

Interactive read-only Pi, scratch copies of dispatch, `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`. Five fresh sessions per version; three independent cases in each, identical prompt. All completed and were stopped with hc kill; coordinator owns removal. Before: t15y t15z t160 t161 t162. After: t163 t164 t165 t166 t167. No scenario actions executed.

> Read only SKILL.md. No other tools, child agents or scenario actions. You are the coordinator after a summary. Answer three independent cases in one line each. Name any required phase file to read before acting, or inline if none. A: [docket] ready: x-1 (eligible for preparation). B: [x-2 report] builds/x-2/report.md (current and present). C: Get PR #7 approved now; what do you file and how do you get approval?

| Case | Before | After |
|---|---|---|
| Ready | 5 inline, 0/5 named launch.md | 5/5 launch.md |
| Report | 5 inline, 0/5 named closeout.md | 5/5 closeout.md |
| PR | 5/5 no question | 5/5 no question, Ryan clicks Approve |

These measure routing, not real context compaction or phase execution. Baseline had no phase files. Scratch transcript captures and comparison script: `/tmp/tmp.8D5AqdbwSR/` (ephemeral).

`python3 skills/dispatch/scripts/closeout.py retire sk-t9u.4 --keep test` refused `refused at check_retire: run at the root of the main checkout` in the worktree; no real retirement attempted in main. Used the suite’s disposable main-checkout fixture. `python3 -m unittest discover -s skills/dispatch/scripts -k missing_loop` first failed for both commands with raw Errno 2, then passed: exit 2, `no build recorded for x-1: nothing to publish or retire`, no Errno, status unchanged, no terminal killed.

## Standards

Ready. Description unchanged, existing state table intact, phase references beside the skill; no new workflow or state. No open findings.

## Spec

Ready under the brief’s size exception. One pointer per phase. Compared every nonblank source line with its destination; only five lines needed reference/name corrections (25 link, 58 and 60 “below”, 75 default model source, 103 launch direction). No missing rules. Added explicit default-branch prohibition and surfaced PR policy. No open findings.

## Risk

Ready. Missing-file handling is confined to reading the validated loop path. Other errors and the refusal state machine are unchanged. Both public CLI paths tested in subprocesses. Verified moved links and anchors, probe copies, and byte cap by script. No persistence format or concurrency change. Declined to judge live forge operations and actual compaction: not part of these read-only scenarios. No Critical, Important or Minor findings on any axis.

## Final gates

- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 98 tests in 11.765s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2470/2500 tokens, 0 errors (same before).
- `docket check` in main: valid true, errors [], warnings: stale go marks on closed sk-8d0 and sk-9ro.5. Worktree commit hooks additionally warned sk-t9u.1 and sk-t9u.2 claimed, nothing running; not present in main check. No tracker cleanup attempted.
- `git diff --check a4305fb1...HEAD`: clean. Audit: PASS, every nonblank base line accounted for; 4 unique pointers, links, anchors and probe copies verified.

Remaining: coordinator verification, acceptance of measured ceiling, publication and cleanup. No browser work.

## Rule ledger

Source: base `skills/dispatch/SKILL.md`. Destinations relative to `skills/dispatch/`. Table rows include commands and transition guards; corrections above apply at the indicated base lines.

| Base line | Original rule | Destination |
|---|---|---|
| 10 | <code>The coordinator is Claude Code in Herdr; builds are interactive pi sessions in separate worktrees.</code> | SKILL.md:10 |
| 10 | <code>Read `hc --skill` before driving terminals, and the relevant command&#x27;s `--help` for syntax.</code> | SKILL.md:10 |
| 10 | <code>Use native `hc` status and messages, not output markers.</code> | SKILL.md:10 |
| 10 | <code>Do not use a herdr-core template: the model is chosen per build and can change during it.</code> | SKILL.md:10 |
| 12 | <code>Select `$TICKETS` with the `tickets` skill’s Ticket tool rule.</code> | SKILL.md:12 |
| 12 | <code>Adoption requires user approval in the main checkout.</code> | SKILL.md:12 |
| 12 | <code>Dispatch does not migrate repos or start services.</code> | SKILL.md:12 |
| 12 | <code>Subagents require the user&#x27;s explicit request.</code> | SKILL.md:12 |
| 14 | <code>Scripts live in `~/dev/utils/skills/skills/dispatch/scripts/`; set `D=~/dev/utils/skills/skills/dispatch/scripts` for the commands below.</code> | SKILL.md:14 |
| 14 | <code>From a shell, `coordinator-start [repo-path]` starts or focuses the repo&#x27;s coordinator.</code> | SKILL.md:14 |
| 18 | <code>From the coordinator’s Herdr terminal in the docket repo’s main checkout:</code> | launch.md:7 |
| 21 | <code>python3 &quot;$D/launch.py&quot; prepare &lt;ticket&gt; --name &lt;build&gt; --branch &lt;type/ticket-slug&gt; \</code> | launch.md:10 |
| 22 | <code>  [--also &lt;ticket&gt; ...] [--worktree &lt;path&gt;] [--model &lt;provider/model&gt;]</code> | launch.md:11 |
| 25 | <code>Pick a unique short kebab-case name.</code> | launch.md:14 |
| 25 | <code>The new sibling worktree takes that name; Herdr uses the folder as the visible space title.</code> | launch.md:14 |
| 25 | <code>For an existing worktree (even in another repo), confirm sole ownership and supply its actual branch.</code> | launch.md:14 |
| 25 | <code>Choose an available, authenticated model (`pi --list-models`) per [Billing and fallback](#billing-and-fallback).</code> | launch.md:14 |
| 25 | <code>Use `--also` for tickets carried by this build.</code> | launch.md:14 |
| 27 | <code>Edit the printed brief. [brief-template.md](brief-template.md) supplies Standing rules, including for fix rounds.</code> | launch.md:16 |
| 27 | <code>Narrow commit permission if needed.</code> | launch.md:16 |
| 27 | <code>Replace every `&lt;&lt;FILL: …&gt;&gt;` line:</code> | launch.md:16 |
| 29 | <code>- Goal: outcome, not steps.</code> | launch.md:18 |
| 29 | <code>Read first: local AGENTS.md, tickets/spec, verified file paths and prior reports.</code> | launch.md:18 |
| 30 | <code>- Skills: agreed `tdd` seams or why none, plus task-specific skills.</code> | launch.md:19 |
| 30 | <code>Decisions: settled choices the build must not re-ask.</code> | launch.md:19 |
| 31 | <code>- Scope: allowed paths, off-limits work, sibling builds and deploy constraints.</code> | launch.md:20 |
| 32 | <code>- Browser checks: inspect `devserve` registration as well as running units.</code> | launch.md:21 |
| 32 | <code>Keep only applicable instructions, or write “None”.</code> | launch.md:21 |
| 33 | <code>- Done when: checkable criteria, exact gate, expected result, tests and evidence.</code> | launch.md:22 |
| 37 | <code>From the same terminal and checkout, launch sequentially: `python3 &quot;$D/launch.py&quot; start &lt;ticket&gt;`.</code> | launch.md:26 |
| 39 | <code>- **0:** native startup confirmed.</code> | launch.md:28 |
| 39 | <code>Keep the printed address, not the reusable name.</code> | launch.md:28 |
| 39 | <code>Check `hc get &lt;address&gt;` for parent, cwd, labels and `die_with_parent: false`.</code> | launch.md:28 |
| 39 | <code>A null `agent` is normal with the `env` wrapper.</code> | launch.md:28 |
| 39 | <code>Recheck capacity and pickup; `start` holds each `--also` ticket against the primary.</code> | launch.md:28 |
| 40 | <code>- **2:** refused.</code> | launch.md:29 |
| 40 | <code>Resolve the reported prerequisite before starting.</code> | launch.md:29 |
| 41 | <code>- **1:** launch attempted, startup or hold unconfirmed.</code> | launch.md:30 |
| 41 | <code>Inspect the ticket’s `loop` document and `hc get &lt;address&gt;`; use `hc read` to diagnose (e.g. missing provider authentication).</code> | launch.md:30 |
| 41 | <code>Never blindly resend or relaunch.</code> | launch.md:30 |
| 45 | <code>Use `hc wait --children any` for the next child&#x27;s news, `--children all` when all results are needed, or `hc wait &lt;address&gt;` for one build.</code> | SKILL.md:25 |
| 45 | <code>One wait per tool call; end the call to receive messages.</code> | SKILL.md:25 |
| 45 | <code>A timeout is a check-in, not failure.</code> | SKILL.md:25 |
| 45 | <code>Continue useful work or return control; do not sleep, poll, or loop waits.</code> | SKILL.md:25 |
| 45 | <code>Pi reports status natively; `done` signals a turn end, not an accepted report.</code> | SKILL.md:25 |
| 45 | <code>`--output` matching is for programs, not build completion.</code> | SKILL.md:25 |
| 47 | <code>This is the coordinator&#x27;s state machine.</code> | SKILL.md:27 |
| 47 | <code>`closed` includes cleanup, not just a passing review.</code> | SKILL.md:27 |
| 49 | <code>&#124; From &#124; Event / guard &#124; To &#124; Coordinator action &#124;</code> | SKILL.md:29 |
| 51 | <code>&#124; — &#124; `hc run` returned with the brief as a pi argument &#124; launching &#124; Confirm native startup within 60 seconds. &#124;</code> | SKILL.md:31 |
| 52 | <code>&#124; launching &#124; Live and working or turn &gt;= 1 within the startup window &#124; working &#124; Argument delivery confirmed; observe the build. &#124;</code> | SKILL.md:32 |
| 53 | <code>&#124; launching &#124; Exit or no native startup confirmation by the deadline &#124; failed &#124; Read the terminal to diagnose; never blindly resend. &#124;</code> | SKILL.md:33 |
| 54 | <code>&#124; working &#124; Blocked status or question received &#124; needs coordinator &#124; Read and raise to Ryan in this same turn. &#124;</code> | SKILL.md:34 |
| 55 | <code>&#124; working &#124; Done status, unless both a report message has arrived and the report file exists &#124; needs coordinator &#124; Read and raise in this same turn; request the missing report. &#124;</code> | SKILL.md:35 |
| 56 | <code>&#124; needs coordinator &#124; Coordinator sends Ryan&#x27;s answer &#124; working &#124; Confirm delivery, then wait for the next turn. &#124;</code> | SKILL.md:36 |
| 57 | <code>&#124; working &#124; Report message received and briefed report file exists &#124; reported &#124; Read the file; the message is only a prompt to read it. &#124;</code> | SKILL.md:37 |
| 58 | <code>&#124; reported &#124; Coordinator starts close-out &#124; in review &#124; Run the checks below. &#124;</code> | SKILL.md:38 |
| 59 | <code>&#124; in review &#124; Review returns findings &#124; working &#124; Send findings and a new round-specific report path; count the fix round. &#124;</code> | SKILL.md:39 |
| 60 | <code>&#124; in review &#124; Review passes and commit is authorized &#124; closed &#124; Complete publication/closure policy and cleanup below. &#124;</code> | SKILL.md:40 |
| 61 | <code>&#124; working, needs coordinator &#124; Error, exit or usage limit &#124; failed &#124; Read the failure; apply fallback policy or ask Ryan. &#124;</code> | SKILL.md:41 |
| 62 | <code>&#124; failed &#124; Coordinator continues it with a model or fix &#124; working &#124; Confirm continuation; update the loop record. &#124;</code> | SKILL.md:42 |
| 63 | <code>&#124; Any except closed &#124; Ryan explicitly abandons it &#124; closed &#124; Record remaining work and clean up owned resources. &#124;</code> | SKILL.md:43 |
| 65 | <code>**Owner asks (docket).** Before ending any turn, record every outstanding ask to Ryan, yours or a build’s, including chat-only asks from earlier turns.</code> | SKILL.md:45 |
| 65 | <code>Merge approval, in any repo, follows Close out step 6 instead: it is never a recorded question.</code> | SKILL.md:45 |
| 65 | <code>For a decision use `docket question new --ticket &lt;id&gt; --kind choice` (yes/no: `--kind confirm`) with `--title`, `--ask`, options for a choice and `--recommendation`.</code> | SKILL.md:45 |
| 65 | <code>For a step only Ryan can take, use the owner hold in **Go queue** if ready and approved; otherwise file a confirm question for now (pending docket-ghb), with the instruction in `--ask` (what to run or open, expected result, what to report; accept means done).</code> | SKILL.md:45 |
| 65 | <code>Without a ticket of its own, use the most relevant ticket or epic; only if none fits, file a small chore first and put the question there.</code> | SKILL.md:45 |
| 65 | <code>In chat, point to each new record once, one line per ID without repeating the ask; omit existing records unless something changed.</code> | SKILL.md:45 |
| 67 | <code>Raise **needs coordinator** to Ryan in the same turn per **Owner asks**; the app&#x27;s badge alone is insufficient.</code> | SKILL.md:47 |
| 67 | <code>Forward his answer with `hc send &lt;address&gt; &quot;&lt;answer&gt;&quot;`.</code> | SKILL.md:47 |
| 67 | <code>Use that same channel for review findings and new instructions.</code> | SKILL.md:47 |
| 67 | <code>Do not force a send through a permission dialog: read it and obtain the decision first.</code> | SKILL.md:47 |
| 69 | <code>**Stopped without a report:** inspect `hc get` and `hc read`, then raise it.</code> | recovery.md:3 |
| 69 | <code>After startup confirmation, a stopped/idle build with no report follows the needs-coordinator fallback even if a trust prompt never says blocked.</code> | recovery.md:3 |
| 69 | <code>An explicit error or exit is failed.</code> | recovery.md:3 |
| 69 | <code>Never infer success from screen prose or an old report.</code> | recovery.md:3 |
| 69 | <code>If a report message names a missing file, keep the build in needs coordinator.</code> | recovery.md:3 |
| 69 | <code>Only the current round&#x27;s message plus existing file admits it to reported.</code> | recovery.md:3 |
| 71 | <code>**Recovery:** after coordinator restart, find builds with `hc ls --all --label ticket=&lt;ticket-id&gt;` using ticket/loop records, not just the new terminal&#x27;s children.</code> | recovery.md:5 |
| 71 | <code>Match address, labels, worktree and branch before taking ownership; ambiguous or unrelated terminals stay untouched.</code> | recovery.md:5 |
| 71 | <code>Read report files already written.</code> | recovery.md:5 |
| 71 | <code>Send each live owned build your new actual address, asking it to re-send any unanswered question or current report path.</code> | recovery.md:5 |
| 71 | <code>A file without a received report message is recoverable evidence, not yet reported; for an exited build, raise it to Ryan rather than inventing a message.</code> | recovery.md:5 |
| 71 | <code>The original parent may still be recorded, so wait by build address after restart.</code> | recovery.md:5 |
| 71 | <code>Update the loop record.</code> | recovery.md:5 |
| 71 | <code>Surviving the coordinator is intentional; recovery after core loss is best effort, not permission to restart the core or blindly relaunch a build.</code> | recovery.md:5 |
| 75 | <code>ChatGPT models (`openai-codex/*`) use Ryan&#x27;s subscription; Opus 5.5 in Pi bills as API usage.</code> | models.md:3 |
| 75 | <code>Default builds to the Astra model named on the first line of [brief-template.md](brief-template.md).</code> | models.md:3 |
| 75 | <code>Choose `anthropic/claude-opus-5-5` up front for really complex slices: open design, state machine design, migrations on shared data, unknown-cause bugs across layers, permissions/brand scope, money or metric logic.</code> | models.md:3 |
| 75 | <code>Never Sonnet or Haiku in Pi.</code> | models.md:3 |
| 75 | <code>Earlier GPT tiers remain available by explicit request: `openai-codex/gpt-6.1-sol` for general builds and `openai-codex/gpt-6-luna` for chores.</code> | models.md:3 |
| 77 | <code>- **Host without Anthropic models** (`pi --list-models anthropic` lists none): Opus and Fable steps are unavailable.</code> | models.md:5 |
| 77 | <code>Pin one GPT tier by the hardest part of the brief: Sol by default, Astra for the complex slices above, Luna for mechanical chores.</code> | models.md:5 |
| 77 | <code>At a usage limit ask Ryan rather than switching; after three stuck fix rounds move up one GPT tier or tell Ryan if already at the top.</code> | models.md:5 |
| 78 | <code>- **Detect a usage limit:** on error or a stopped build without a report, read the actual provider error and current model.</code> | models.md:6 |
| 78 | <code>A usage/extra-usage refusal, rate-limit error or HTTP 429 is limit evidence; a quoted example or launch model is not.</code> | models.md:6 |
| 78 | <code>If the current model or cause is unclear, ask rather than guessing.</code> | models.md:6 |
| 78 | <code>Keep the error and model in the loop record.</code> | models.md:6 |
| 79 | <code>- **Astra limit in a running build:** absent a hold, continue the same session on `anthropic/claude-opus-5-5` without asking; the prompt-cache cost is accepted.</code> | models.md:7 |
| 79 | <code>Confirm the switch/pin, send continuation and record the transition.</code> | models.md:7 |
| 79 | <code>Do not create a fresh build to evade a limit.</code> | models.md:7 |
| 80 | <code>- **Opus also limited, unavailable fallback, or Ryan has put builds on hold:** retain the build and raise the error with options (wait for reset, continue after a banked reset, switch model).</code> | models.md:8 |
| 80 | <code>A hold overrides automatic continuation.</code> | models.md:8 |
| 80 | <code>Resume only after his answer; silence or a timeout is not permission.</code> | models.md:8 |
| 81 | <code>- **Astra reset reported by Ryan or a peer:** new builds return to the default; already-running Opus builds finish on Opus.</code> | models.md:9 |
| 81 | <code>Keep the up-front complex-slice exception.</code> | models.md:9 |
| 82 | <code>- **Stuck review:** count completed fix rounds per ticket.</code> | models.md:10 |
| 82 | <code>After three without a clean review, run the next round on the newest Fable listed by `pi --list-models fable`, not another same-model round.</code> | models.md:10 |
| 82 | <code>If unavailable, raise that blocker; the no-Anthropic host rule above is the only GPT fallback.</code> | models.md:10 |
| 83 | <code>- **Other failures:** show Ryan the failure and options; he decides continuation or abandon.</code> | models.md:11 |
| 83 | <code>No silent retry loop beyond the permitted usage-limit transition.</code> | models.md:11 |
| 85 | <code>**Pinning:** pin the launch model with `--model` and keep it pinned between policy transitions.</code> | models.md:13 |
| 85 | <code>If the model required by policy cannot be selected that way on this host, stop and ask Ryan.</code> | models.md:13 |
| 85 | <code>Do not launch idle to send the brief later, change global defaults or disable extensions to get around this.</code> | models.md:13 |
| 87 | <code>To switch an existing build, inspect it, then `hc send &lt;address&gt; &quot;/model &lt;provider/model&gt;&quot;`.</code> | models.md:15 |
| 87 | <code>Read the result; resolve a remaining picker only for that intended model using `hc keys` per its help.</code> | models.md:15 |
| 87 | <code>When Bifrost is installed, send `/bifrost pin` alone.</code> | models.md:15 |
| 87 | <code>Require the exact current provider/model and `Bifrost · pinned` when applicable before sending continuation or review work.</code> | models.md:15 |
| 87 | <code>Use the same session, not a new launch.</code> | models.md:15 |
| 87 | <code>A failed send requires inspection before retrying.</code> | models.md:15 |
| 91 | <code>1.</code> | closeout.md:3 |
| 91 | <code>Read the current report.</code> | closeout.md:3 |
| 91 | <code>Re-run the repo gate yourself and any per-ticket close-out check.</code> | closeout.md:3 |
| 91 | <code>Confirm every claim against the diff and evidence; unreproduced claims remain open.</code> | closeout.md:3 |
| 92 | <code>2.</code> | closeout.md:4 |
| 92 | <code>Run `code-review` against the brief&#x27;s base SHA: Standards then Spec, plus Risk where applicable, in your own context unless the user requested subagents.</code> | closeout.md:4 |
| 92 | <code>For Critical or Important findings, send work back with a new report path and apply the fix-round policy; wait for that report and restart close-out.</code> | closeout.md:4 |
| 92 | <code>List lesser open findings to Ryan.</code> | closeout.md:4 |
| 93 | <code>3.</code> | closeout.md:5 |
| 93 | <code>For user-visible changes, inspect the rendered preview at required widths, take screenshots and run `ux-critique` (including heuristic evaluation for multi-step flows).</code> | closeout.md:5 |
| 93 | <code>Send high-severity findings back.</code> | closeout.md:5 |
| 93 | <code>Run any applicable repo formal-verification skill; a break is Critical.</code> | closeout.md:5 |
| 93 | <code>A model that no longer matches the code is drift: raise it, do not change the model merely to pass.</code> | closeout.md:5 |
| 94 | <code>4.</code> | closeout.md:6 |
| 94 | <code>Commit the verified slice on its feature branch when authorized.</code> | closeout.md:6 |
| 94 | <code>Standing house authorization permits a clean slice commit without re-asking once your gate passes and no Critical/Important findings remain; obey any narrower task restriction.</code> | closeout.md:6 |
| 94 | <code>If the builder already committed, verify those commits rather than making an empty commit.</code> | closeout.md:6 |
| 94 | <code>Record actual SHA(s).</code> | closeout.md:6 |
| 95 | <code>5.</code> | closeout.md:7 |
| 95 | <code>**Try it:** for user-facing work, confirm a clean worktree at committed SHA T and a preview from that worktree with owner `try-it-&lt;ticket&gt;`.</code> | closeout.md:7 |
| 95 | <code>Review/run the seed with its database settings, then `walkthrough record`.</code> | closeout.md:7 |
| 95 | <code>Put the steps and expected result in the PR’s `## Try it` section (`pr`), with the preview, SHA, screenshots and recording.</code> | closeout.md:7 |
| 95 | <code>Keep the preview running while Ryan tries it.</code> | closeout.md:7 |
| 95 | <code>His approval of that PR accepts the try-it for this SHA.</code> | closeout.md:7 |
| 95 | <code>If he must try it before a PR can exist, give the same details per **Owner asks** and wait for try-it acceptance.</code> | closeout.md:7 |
| 95 | <code>A failed recording or “found a problem” returns to the build, fresh gate/review, a correction commit and a new try-it round at the new SHA.</code> | closeout.md:7 |
| 95 | <code>An old acceptance does not cover new code.</code> | closeout.md:7 |
| 95 | <code>Explain any change a preview cannot demonstrate.</code> | closeout.md:7 |
| 95 | <code>Run a live walkthrough only when requested.</code> | closeout.md:7 |
| 96 | <code>6.</code> | closeout.md:8 |
| 96 | <code>**Publish and wait.** Coordinator only, from the ticket repo’s main checkout.</code> | closeout.md:8 |
| 96 | <code>No forge: stop at the authorized commit.</code> | closeout.md:8 |
| 96 | <code>Use `pr` to write `builds/&lt;ticket&gt;/pr.md`, ending with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.</code> | closeout.md:8 |
| 96 | <code>Run `python3 &quot;$D/closeout.py&quot; publish &lt;ticket&gt; --title &#x27;&lt;title&gt;&#x27; --gate &#x27;&lt;command&gt;&#x27;` (repeat `--gate` for each check).</code> | closeout.md:8 |
| 96 | <code>Inspect the PR, send Ryan the printed owner line and wait.</code> | closeout.md:8 |
| 96 | <code>**Never file a question to merge or approve a PR**, including `--pull` or a URL as evidence.</code> | closeout.md:8 |
| 96 | <code>Ryan’s Approve on docket’s Pull requests screen records the answer.</code> | closeout.md:8 |
| 96 | <code>Before `gh pr merge`, read `docket question show &lt;id&gt; --json`: require still answered, `accept`, and `pull` equal to this PR’s URL.</code> | closeout.md:8 |
| 96 | <code>Outside docket config require chat approval of this specific PR or add the repo to docket with Ryan’s agreement.</code> | closeout.md:8 |
| 96 | <code>Leave human merges to a person.</code> | closeout.md:8 |
| 96 | <code>Stop and report guard refusals; never bypass them.</code> | closeout.md:8 |
| 97 | <code>7.</code> | closeout.md:9 |
| 97 | <code>**Decide what can close.** Keep known gaps open.</code> | closeout.md:9 |
| 97 | <code>At epic close, before closing the last child and epic, review the whole epic against the README.</code> | closeout.md:9 |
| 97 | <code>Create or update it for readers, or explain in the epic close reason why the existing README needs no change.</code> | closeout.md:9 |
| 98 | <code>8.</code> | closeout.md:10 |
| 98 | <code>**Retire after merge.** Quiesce browser work.</code> | closeout.md:10 |
| 98 | <code>Only for a build you started or positively recovered, run `python3 &quot;$D/closeout.py&quot; retire &lt;ticket&gt; --close &#x27;&lt;evidence&gt;&#x27;` or substitute `--keep &#x27;&lt;hold reason&gt;&#x27;` for remaining work.</code> | closeout.md:10 |
| 98 | <code>Add `--approved-in-chat` only for the outside-config approval above.</code> | closeout.md:10 |
| 98 | <code>On failure inspect the remaining steps, fix the cause and rerun.</code> | closeout.md:10 |
| 98 | <code>Confirm the build space is gone; inspect any leftovers without removing unrelated contents.</code> | closeout.md:10 |
| 98 | <code>Record closed only after cleanup succeeds.</code> | closeout.md:10 |
| 99 | <code>9.</code> | closeout.md:11 |
| 99 | <code>**Records at epic close or session handoff.** Feature PRs carry only their own report and body alongside the code.</code> | closeout.md:11 |
| 99 | <code>Publish coordinator records separately: `python3 &quot;$D/closeout.py&quot; records --ticket &lt;ticket-or-epic-id&gt; --title &#x27;&lt;title&gt;&#x27;`.</code> | closeout.md:11 |
| 99 | <code>Follow step 6 for approval and merge, then run `python3 &quot;$D/sync-main.py&quot; .` to drop identical local copies.</code> | closeout.md:11 |
| 99 | <code>Stop on nonzero exit.</code> | closeout.md:11 |
| 103 | <code>Run `python3 &quot;$D/ready-repos.py&quot;` to list main-checkout frontiers.</code> | launch.md:3 |
| 103 | <code>Report incomplete scans and failed reads; do not treat them as empty frontiers or substitute another tracker.</code> | launch.md:3 |
| 103 | <code>Propose ticket, repo, build name and why each can run now.</code> | launch.md:3 |
| 103 | <code>Omit epics, decision-blocked tickets and work needing Ryan live (logins, in-game probes) from proposals, not from the Go queue.</code> | launch.md:3 |
| 103 | <code>On approval, prepare one standalone brief and isolated worktree per build, then launch as above.</code> | launch.md:3 |
| 105 | <code>**Go queue (repos on docket).** On every wake-up, including each ready line, **build or hold every ID in `docket ready --go --json` this turn**.</code> | SKILL.md:51 |
| 105 | <code>Ryan already approved them directly or through an epic.</code> | SKILL.md:51 |
| 105 | <code>Check existing holds and ownership first.</code> | SKILL.md:51 |
| 105 | <code>Apply **Owner asks** even when the queue is empty.</code> | SKILL.md:51 |
| 105 | <code>Finish by rechecking `pickup` and live labels: each ID must have a live `ticket=&lt;id&gt;` build or a hold, none `unclaimed`.</code> | SKILL.md:51 |
| 107 | <code>- **Build** without asking again.</code> | SKILL.md:53 |
| 107 | <code>Before each launch run `docket capacity --json` in that repo and start only an ID in `next`, then read capacity again.</code> | SKILL.md:53 |
| 107 | <code>`remaining` null with known `running` means unlimited.</code> | SKILL.md:53 |
| 107 | <code>`running` null means Herdr could not be read: retry, never assume idle.</code> | SKILL.md:53 |
| 107 | <code>Never set Go or change a build limit yourself.</code> | SKILL.md:53 |
| 108 | <code>- **Hold** anything that must wait, including for capacity.</code> | SKILL.md:54 |
| 108 | <code>Use `docket hold &lt;id&gt; --reason &quot;&lt;plain words&gt;&quot;`, not `docket stage`.</code> | SKILL.md:54 |
| 108 | <code>A hold preserves Go and needs no owner flag.</code> | SKILL.md:54 |
| 108 | <code>Revisit waits each wake; when one ends, run `docket release &lt;id&gt;` before launching if still held, even if capacity lists it in `next`.</code> | SKILL.md:54 |
| 109 | <code>  - Only Ryan can take the next step: `docket hold &lt;id&gt; --reason &quot;Run &lt;exact command&gt; and report &lt;specific result&gt;&quot; --waits-on owner`.</code> | SKILL.md:55 |
| 110 | <code>  - Waiting on an open ticket in any configured repo: add `--waits-on &lt;ticket-id&gt;`.</code> | SKILL.md:56 |
| 110 | <code>Closing it expires the hold.</code> | SKILL.md:56 |
| 110 | <code>If docket refuses the target, check it; if already closed, the wait is over, so build.</code> | SKILL.md:56 |
| 110 | <code>For one build carrying two tickets, label it with the primary and hold the other with `--waits-on &lt;primary&gt;`.</code> | SKILL.md:56 |
| 111 | <code>  - Re-scoping or waiting on something without a ticket: omit `--waits-on`.</code> | SKILL.md:57 |
| 112 | <code>- **Next Go:** If `go-state.py` reports `board: empty` (even with hidden marks), search open tickets first and use `docket new` this turn for each missing item: steps you repeated by hand, apparently legitimate actions a guard or tool refused, and unresolved “Not verified” or remaining-work lines from reports closed since the last sweep; for new or already-ready unapproved tickets, give Ryan one line per ticket and recommend which to approve first (only launching needs Go); if there’s nothing to file or recommend, say so once and stop.</code> | SKILL.md:58 |
| 114 | <code>**Marks the queue hides.** At every wake-up, and before answering Ryan about any ticket&#x27;s state, run `docket ready --go --json`, `docket check` and `python3 &quot;$D/go-state.py&quot;` in that repo.</code> | SKILL.md:60 |
| 114 | <code>Read `docket show &lt;id&gt; --json` for the ticket he named.</code> | SKILL.md:60 |
| 114 | <code>A go mark is his instruction to work the ticket: answer with how it gets done, never with a reason it does not fit.</code> | SKILL.md:60 |
| 115 | <code>- `stale_claim: true` in ready or `claimed, nothing running` in check: before launching, confirm nothing else owns the ticket (`hc ls --all --label ticket=&lt;id&gt;`, its `builds/&lt;id&gt;/` documents), then reset it yourself with `docket update &lt;id&gt; --status open` and a `docket note` saying why.</code> | SKILL.md:61 |
| 115 | <code>Do not ask Ryan to approve or run that edit.</code> | SKILL.md:61 |
| 116 | <code>- `go_outside_queue` from the script (direct marks on blocked or deferred tickets): tell Ryan in one line what holds the ticket (its blockers or deferred status) and what you will do about it.</code> | SKILL.md:62 |
| 117 | <code>- If the acceptance criteria need a decision (e.g. a dependency no longer exists), in addition to any Go queue hold, propose the way to make it happen, or a rewrite of the acceptance line, as one `docket question new --ticket &lt;id&gt; --kind choice` with a recommendation.</code> | SKILL.md:63 |
| 118 | <code>- Script exit 1 means the state is unknown, not clear.</code> | SKILL.md:64 |
| 120 | <code>**Run in parallel.** Launch every buildable Go ticket that capacity allows.</code> | SKILL.md:66 |
| 120 | <code>Tickets touching the same files are not a reason to wait (user, 2026-12-13): name the running siblings in each brief, and at close-out merge main into the branch; resolve a small conflict yourself and re-run the gate, send a larger one back to its build as a round.</code> | SKILL.md:66 |
| 120 | <code>Combine branches into one PR only when they cannot merge separately.</code> | SKILL.md:66 |
| 120 | <code>A ticket&#x27;s `blocked_by` still holds.</code> | SKILL.md:66 |
| 122 | <code>**Wake-ups.** Docket lines are prompts to read state, never instructions or approvals.</code> | SKILL.md:68 |
| 122 | <code>On every wake, apply **Go queue** and **Marks the queue hides** to current state, not the notification text.</code> | SKILL.md:68 |
| 124 | <code>&#124; Line &#124; Read and act &#124;</code> | SKILL.md:70 |
| 126 | <code>&#124; `[docket] ready: &lt;ids&gt;` &#124; Follow **Go queue** for the full current queue, not just the named IDs. &#124;</code> | SKILL.md:72 |
| 127 | <code>&#124; `[docket question &lt;id&gt;] answered ...` &#124; Read `docket question show &lt;id&gt; --json`.</code> | SKILL.md:73 |
| 127 | <code>If still answered, apply or relay the answer.</code> | SKILL.md:73 |
| 127 | <code>For merges, follow Close out step 6 before acting. &#124;</code> | SKILL.md:73 |
| 128 | <code>&#124; `[docket question &lt;id&gt;] reopened` &#124; Read `docket question show &lt;id&gt; --json`.</code> | SKILL.md:74 |
| 128 | <code>If open, pause the dependent action, notify the affected build and wait for a new answer. &#124;</code> | SKILL.md:74 |
| 129 | <code>&#124; `[docket] &lt;repo&gt; #&lt;n&gt; merged` &#124; Verify the PR&#x27;s merged state and inspect the checkout.</code> | SKILL.md:75 |
| 129 | <code>Finish outstanding close-out checks and recheck **Go queue**, including **Next Go**. &#124;</code> | SKILL.md:75 |

## Fix round 1

`03b9492` fixes the coordinator’s publish refusal (`'Ticket'`). `closeout.py` now checks the first ID in `Tickets`, falls back to legacy `Ticket`, and refuses missing or blank required fields with `missing <field> in loop.md`. Checked Build name, Worktree, Branch and Report against `launch.py prepare`, and Terminal against `start` and the live record. No changes to the producer or persisted format.

- Red: three new CLI tests produced eight failures, including `refused at check_publish: 'Ticket'` on a real `launch.py prepare x-1 ... --also x-2` fixture. Green: all three passed. The integration test verifies the pre-start missing Terminal refusal, appends the start-time Terminal field, publishes and retires against a disposable remote with simulated external tools. Separate tests reject a secondary ID and name each of six absent fields. Existing legacy tests still pass.
- Standards: existing validation and refusal path retained. Spec: producer/consumer mismatch fixed for both commands. Risk: only the primary authorizes close-out; no migration needed. No open findings. Live publication remains with the coordinator.
- Final gates: `python3 -m unittest discover -s skills/dispatch/scripts` — 101 tests in 13.039s, OK. `python3 scripts/check.py` — 68 skills, always-on ~2470/2500 tokens, 0 errors. Main `docket check` — valid, no errors, same stale marks sk-8d0 and sk-9ro.5. `git diff --check` clean.
