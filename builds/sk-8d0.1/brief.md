# Brief: sk-8d0.1 and sk-9rl — pi guard: agents cannot act as the docket owner; lint-approval cases

## Standing rules
- You are a build session. Your coordinator is the Claude Code session in Herdr terminal t75. Read `hc --skill` before driving terminals.
- Work only in /home/rpmessner/dev/utils/skills-ownerguard on feat/sk-8d0.1-pi-owner-guard. One writer per worktree. Start no child agents.
- Never push, open a PR or merge. Commit policy: granular commits authorized here, one per ticket where they separate cleanly. The coordinator owns publication.
- Use only the ticket repo's offline ticket and document commands: `docket`, run in the main checkout /home/rpmessner/dev/utils/skills (see the `tickets` skill's Ticket tool rule). Never run a tracker's service verbs or start its units.
- Never run `hc` with `XDG_RUNTIME_DIR` changed.
- Never stop or restart herdr-core or quit Herdr. Never interrupt or kill a terminal you did not start. Terminal removal belongs to the coordinator. Send only to your coordinator.
- A question for Ryan goes to the coordinator: `hc send t75 "[sk-8d0.1 question] <question, options and recommendation>"`. Then wait for the answer in your own terminal; do not guess on anything that changes what gets built. If delivery fails, retain the question and report the blocker; silence is not an answer.
- Write your report to /home/rpmessner/dev/utils/skills/builds/sk-8d0.1/report.md, not inside this worktree. Then run `hc send t75 "[sk-8d0.1 report] /home/rpmessner/dev/utils/skills/builds/sk-8d0.1/report.md"`. A failed send does not erase the report: retain its path for recovery.
- If the coordinator re-announces its address, use that address for subsequent questions and reports.
- If a guard refuses one of your commands, do not route around it in any form. Report the exact command and refusal to the coordinator.

## Goal
In pi, an agent cannot act as the docket owner by any tool: not through bash (already enforced by the hooks house-guard runs; prove it), and not by writing the owner's records directly with pi's edit or write tools (not enforced today; build it). Separately, pi is proven to enforce the lint-approval rule.

## Read first
- AGENTS.md; `docket show sk-8d0.1` and `docket show sk-9rl` in /home/rpmessner/dev/utils/skills (notes included)
- pi/house-guard/index.ts and test.ts (how cases run through the real hook entry point; the branch-rule cases added in pull request 26 are the pattern)
- ~/.claude/hooks/docket-owner.py and test_docket_owner.py; lint-approval.py and test_lint_approval.py; block-dangerous-shell.sh and block-sensitive-commit.sh (how each is called). Read only: these belong to dotfiles.
- pi's extension API for tool_call events on its edit and write tools: probe the installed pi (its docs or a trace statement), do not guess event shapes.

## Tickets
sk-8d0.1 (primary) and sk-9rl. Start with `docket update <id> --status in_progress` for both in /home/rpmessner/dev/utils/skills.
The coordinator creates new tickets in the main checkout and closes them after verification. Report discovered work rather than creating tickets here.

## Skills
- `tdd`: every new case is seen failing first (for bash cases: fails when its expectation is inverted; for the edit/write guard: fails before the guard exists).
- `verify-before-claiming` before writing the report.
- `code-review` on your diff against 466d6e22cf9d7131bafaab6913a87f84c351e656: Standards, Spec and Risk (a guard that fails open is Critical). Run axes in this session. Fix Critical and Important findings, then re-run the gate.

## Decisions already made
- Both rules are installed and are called from the two scripts house-guard already runs: docket-owner.py from block-dangerous-shell.sh, lint-approval.py from block-sensitive-commit.sh. Direct call for either: `python3 -I <hooks>/<file> ` with stdin JSON {"cwd":"/abs","tool_input":{"command":"..."}}; exit 0 allows.
- The protected records are the owner's: go marks under <git common dir>/docket/go/, the build limit, hold-free question answers (a question file's answer and status), and anything else docket-owner.py treats as an owner write. Take the list from that script; do not invent one.
- The edit/write guard must have one source of truth for what is protected. First choice: house-guard asks docket-owner.py (for example by passing it an equivalent write the script already understands). If the script offers no usable way to judge a file path, stop and send a question with what you found; the coordinator will ask the hooks' owner for an entry point. Do not copy the path rules into TypeScript without that answer.
- Fail closed: if the decision script cannot run, the edit or write is blocked, as bash calls already are.
- Ordinary edits and writes (any file not an owner record, including ticket files and a question's body when creating one through docket) must pass.
- Tests use fixture repos and a scratch docket config; never touch this machine's real go marks, build limit or questions.

## Scope and boundaries
- Allowed: pi/house-guard/ only. AGENTS.md's house-guard line if what it says becomes untrue.
- Off-limits: ~/.claude/hooks, ~/dev/dotfiles, docket, any skill text.
- No sibling builds are running.

## Browser checks
None.

## Build loop
Send material blockers to the coordinator with `hc send`. Work until every done criterion holds. A partial report must say partial.

## Done when
- sk-8d0.1, through the real house-guard entry point in fixture repos: a docket verb with the owner flag is refused; a bash write to a go mark, the build limit and a question's answer is refused; a command that drives the owner window is refused if the hook covers it (report what it covers); ordinary docket verbs (ready, show, note, close, question new, hold) pass.
- sk-8d0.1: pi's edit and write tools aimed at each protected record are refused with a message naming the rule, and aimed at an ordinary file pass; with the decision script made unrunnable, they are refused.
- sk-9rl: cases showing pi refuses what lint-approval.py refuses and allows its normal case, per that ticket's acceptance lines.
- `node pi/house-guard/test.ts` prints all ok; each new case shown to fail when inverted (or before the guard existed).
- A real check in a live pi session started with the extension from this worktree (`pi -e /home/rpmessner/dev/utils/skills-ownerguard/pi/house-guard`, in a scratch repo): one refused write attempt and one allowed, quoted in the report. You may start that one session yourself as a program in your own terminal; it is not a child agent doing work.
- `python3 scripts/check.py` and `docket check` in /home/rpmessner/dev/utils/skills pass.

## Report back
At the standing-rules report path: what changed, evidence, review findings per axis, remaining work, commit SHA(s), final gate output. Then send the report path as specified above.
