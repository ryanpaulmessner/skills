# Round 2 findings: sk-rep

Standing rules of your brief still apply. Write the round 2 report to ~/dev/utils/skills/builds/sk-rep/report-r2.md and send its path.

## Goal
Round 2 on `builds/sk-rep/plan.md`: fix the two review findings below. Everything else in the plan stands.

## Read first
- builds/sk-rep/plan.md and builds/sk-rep/report.md (round 1)
- `docket show sk-rep`: role 1 is described as a loop that "speaks to you only through docket records"

## TDD seams and other skills
- No tdd: no code changes. `writing-for-people` for the edits.

## Decisions already made
- Finding 1 (Important): the table gives questions to Chat alone, so a build question or a close-out decision waits on a second session before the owner can see it ("If Chat's writer is unavailable, the request stays pending"). That makes the coordinator depend on Chat for its own asks, adds the loop-request and receipt machinery, and contradicts the ticket, where the coordinator speaks to the owner through docket records itself. Compare two writer rules side by side in section 1, with what each costs and what can go wrong in each:
  A. By record kind (the round 1 table).
  B. By source: Chat writes what the owner said (new tickets, instruction notes, lessons from his corrections, questions that come out of the conversation). The coordinator writes what its builds and close-outs need (questions, steps, holds, notes and lesson tickets from build work). One writer per action still holds because each ask has one source; "one ask = one record" is checked against the open records for the ticket before filing, by whichever role files.
  Recommend one and rewrite the table, the retirement paragraph in section 4, the worked day and the follow-up tickets to match the recommendation. If B wins, say what remains of loop requests (possibly nothing).
- Finding 2 (Important): "Your choice" has one choice. Add the other choices only the owner can make, each as a question with options and a recommendation, at most four: for example writer rule A or B if you judge it his call; one Chat per repo or one for all repos; which repo trials it first; whether Chat may be a Claude Code session while coordinators stay as they are.
- Keep the length near the current one: replace, do not append.

## Scope and boundaries
- Allowed: `builds/sk-rep/plan.md` in the main checkout and your round 2 report. Nothing else. Create no docket records. Start no sessions.

## Browser checks
None for this ticket; the lines below do not apply.

## Design
None: nothing a user sees changes.

## Done when
- Both findings are fixed in plan.md; the table still has every action with exactly one writer; the worked day and follow-up list agree with the recommended writer rule.
- `python3 scripts/check.py` passes.
