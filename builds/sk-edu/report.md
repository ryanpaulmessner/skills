# sk-edu — ready for coordinator review

Commit `b2402b2ce673560f227e68835a0b534ab0ae21ca` on `feat/sk-edu-ticket-approval-parts`. No push or PR. Ticket claimed, left open for coordinator close-out. No UI change.

`tickets` owns the docket-only proposal format and edit/refusal rules. Six callers point there. Sync now files review proposals and tests the command body; the real close-out fixture supplies a proposal. Installed and PR 180 binaries both accepted the changes.

## Red

In a scratch Git repo with temporary HOME/XDG config/data and a PATH-first symlink to docket-180, three callers failed: original `scripts/sync.py --no-fetch --file-tickets` (adopted skill description + Report path; inspected captured subprocess stderr), original `test_fix_round` (`docket new Fixture`), and a free-form ticket using the prior skill (`Remove duplicate logs and run the logging tests.`). Same refusal:

```
docket new: nothing saved. Missing: ## For you, ## Why now, ## Touches, ## Leaves alone, ## How to check, ## Risk or cost, ## Visual change.
Retry the same command with --body containing these headings in order.
For Yes, include design in --labels. For No, the ticket must not be marked design.
Put your answer below each heading. Replace the prompts, not the headings.
## For you
What will you see or be able to do?
## Why now
What makes it worth doing now?
## Touches
Where will behaviour change?
## Leaves alone
What is out of scope?
## How to check
What action gives what result?
## Risk or cost
What could go wrong or what will it cost?
## Visual change
Yes or No
```

New sync assertion against old code: one failure, empty heading list. Help and `--skill` agree with the brief and docket report. One nuance confirmed by independent export-label probe: `docket new: nothing saved. Invalid ## Visual change. Write Yes or No.` Even `Yes — button text changes.` fails.

## Fresh sessions

One prompt: remove an unused test helper and clarify visible account-menu copy. Tickets skill only, no scenario commands executed. Scored ordered answers and matching visual label, not shell execution or type flags.

- Before: 0/5 pairs. Two title-only, three `--description`; neither ticket had the parts. t1xt t1xv t1xw t1xx t1xy.
- First after: 0/5 pairs. All five gave No for the chore and design for copy but appended an explanation to Yes. Terminal Markdown rendering hid some heading markers. t1y0 t1y1 t1y2 t1y3 t1y4.
- Tightened: 5/5 pairs, 10/10 bodies. Bare one-word answers, explanation directed to Touches. t1yc t1yd t1yf t1yg t1yh. Requested fenced commands to see literal headings. First two batches used default gpt-6-astra with tools disabled; final batch used coordinator-specified gpt-6.3-astra with read only, so this is not a model-controlled comparison.

All 15 sessions stopped with hc kill. Suite terminals t1yq and t1ys exited 0. Coordinator owns removal.

## Green and gates

- Scratch source with adopted, adapted, unmapped and removed refs: `python3 scripts/sync.py --no-fetch --file-tickets` filed all four on each binary (180: tmp-ib3, tmp-fs4, tmp-ods, tmp-veu; installed: old-5oj, old-mju, old-w8q, old-fmi). Scratch checks valid. PR 180 accepted a separate visible export-label proposal with Details (tmp-ek9); added a note, read `show`, replaced the risk via `update --body`, asserted new risk, identical Notes and both design/docs labels via `show`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: installed 213 tests in 74.743s OK; isolated 180 213 in 107.152s OK, including real fixture. `nice -n 19 python3 -m unittest discover -s scripts`: 1 test OK each. Scratch copy compared byte-for-byte for all changed files.
- `python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors. No front matter changes. Main `docket check`: valid true, errors [], legacy_skipped 28; latest run warned `sk-mt0: claimed, nothing running`. `git diff c265a8f...HEAD --check` clean. Pre-existing untracked `.pi/` untouched.
- SKILL.md bytes: tickets 8037, dispatch 9798/9800, lessons 4161, orient 11039, skills-sync 2843, to-tickets 8511, wayfinder 14616.

## Standards

Ready. No open findings. Reviewed against c265a8f9ad291fc2db89e4852761e2dd05745c65 in-session. Single rule, no manifest edits, only Next Go changed in dispatch. Declined unrelated cleanup.

## Spec

Ready. Fixed important ambiguity in the visual answer after the first after-batch. Clarified epic content and map Notes ordering. No open in-scope findings. Out of scope: `skills/to-tickets/references/files.md:12` still shows raw spec input; SKILL.md explicitly overrides this for docket. `skills/triage/SKILL.md:69` also edits bodies and already selects the tickets skill and preserves content; consider an explicit pointer separately. No changes to these files or foreman.

## Risk

Ready. No open findings. Persistence risk was replacing Notes/labels on edits; verified preservation on 180. Both CLIs accepted the longer sync body and real fixture. No migration or service changes tested or intended. Remaining work: coordinator publication, closure and notifying docket when merged.
