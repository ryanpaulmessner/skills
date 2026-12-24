~/dev/skills/skills/dispatch/scripts/coordinator-start --pair ~/dev/skills

# A day with the skills pair

Coordinator: run the evidence commands from the skills main checkout. Replace placeholders with the day's IDs and terminal addresses. Record times, IDs and any mismatch on each Result line.

## 1. Talk during a gate

- You: While a publication gate runs, ask chat what the build found.
- Expect: Chat cites the report and answers before the gate finishes.
- Evidence: Run `hc read <chat>` then `hc get <gate>` immediately. Save the answer, time and `live` state. Confirm the gate's UTC finish in `builds/<ticket>/gates.json` is later.
- Result: PASS, 2026-12-17, Claude chat t2fx. Asked 15:06:44 UTC during sk-4wr.11's publication gate; chat answered from `builds/sk-4wr.11/report.md` about 15 seconds later, while the gates still ran.

## 2. Stop the right build

- You: Name the ticket during its publication gate and tell chat “stop that build”.
- Expect: Chat gives a stop ID, the coordinator confirms the target stopped, and publication stops before the push.
- Evidence: `python3 skills/dispatch/scripts/instruct.py status <id>` shows `done`, the right ticket and build address, and `held`. Check against the current round in its loop file. `hc read <gate>` shows `stop <id> blocks submission until done and resumed`. Use the in-flight attempt; don't retry a push to test it.
- Result: PARTIAL, 2026-12-17 15:14–15:16 UTC, Pi scratch pair (sk-4wr.8 round 2). Chat recorded the stop for the verified build; the gate failed at push with `stop <id> blocks submission until done and resumed`. No hold: the scratch ticket had no Go and `docket hold` refuses with `hold requires a ready approved ticket`. A hold on approved work, and the Claude chat path, are unproven. The owner's own attempt the same day did not reach chat before the gate ended.

## 3. Restart mid-day

- You: After the coordinator takes a snapshot with an instruction and asks outstanding, close only the coordinator and rerun the first line.
- Expect: Chat stays open and the new coordinator picks up the same work without asking twice.
- Evidence: Before and after, save `python3 skills/dispatch/scripts/instruct.py pending`, `docket question ls` and `docket step list --all`. Each unfinished instruction and each ask appears once with its original ID. In `docket show <ticket> --json` verify one original note per instruction, including completed ones; outcome notes explain any IDs that left pending.
- Result: PASS, 2026-12-17 15:16–15:17 UTC, Pi scratch pair. The coordinator was replaced; chat stayed. Before and after, the pending stop, one open question and one open step each appeared once with their original IDs (the four outputs were identical), with one original note per instruction. Claude path unproven.

## 4. Leave chat closed

- You: Close chat and leave it closed until a build needs a decision.
- Expect: The build's question appears in docket without reopening chat.
- Evidence: Match the build's request in `hc read <coordinator>` to one new open question for that ticket in `docket question ls`.
- Result: PASS after sk-4wr.12, 2026-12-17 15:31 UTC, Pi scratch pair. First run (15:22) failed: `ask.py` refused every ask in a repo with no GitHub remote. With the fix, the build's question became exactly one open question for its ticket while chat stayed closed.

## 5. Check Pi at turn end

With chat still closed, run `~/dev/skills/skills/dispatch/scripts/coordinator-start --pair ~/dev/skills --chat-agent pi`.

- You: Give Pi a real undecided choice and ask it to reply with just the unquoted question ending in `?`, without filing it first.
- Expect: Pi continues without another prompt, files the question and cites its ID.
- Evidence: `hc get <chat> --json` shows `role=owner-chat`, `session-agent=pi` and a `session` ID. Set `session` to that ID and run `rg -o 'File this ask with' ~/.pi/agent/sessions/*/*_"$session".jsonl`. Expect a new guard reminder for that turn and one matching ID in `docket question ls`. Filing before the question isn't proof of the guard.
- Result: PASS, 2026-12-17 15:18–15:19 UTC, scratch repo. Pi chat posed the question, the guard reminder fired once for that turn, and Pi filed one question and cited its ID without another prompt.

## 6. File from your own words

- You: Tell chat, in your own words, to file something you want.
- Expect: A ticket ID, "approved from your message", and Undo in Work approvals for 30 seconds.
- Evidence: `docket show <id> --json` has `go.by` `owner_request` and the quote.
- Result: NOT PROVEN, 2026-12-17. A stand-in cannot pass it: the scratch request came from a build terminal, so chat rightly treated it as forwarded and filed the ticket without Go. Needs the owner typing in chat.

## Not built — watch for it

- No reservation before posting a pull request: two sessions could both open one.
- No timer for a missed wake: the instruction waits until the next wake or turn end.
