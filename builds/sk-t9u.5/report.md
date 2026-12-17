# sk-t9u.5 — Ready for coordinator review

- `bf2834b` adds `board` to go-state.py. An unclaimed Go or ready ticket outside the approved queue means `work`; otherwise `empty`. Hidden marks still win (3), then empty (4), otherwise 0. Unknown reads exit 1 without JSON.
- `d875c1e` adds the **Next Go** conditional once under dispatch’s **Go queue**. The merge wake points to it; orient recommends it without writing.

## Fresh sessions

Interactive `hc run --bg` pi `--model openai-codex/gpt-6.3-astra --tools read --no-mcp --no-skills --no-context-files --no-session`. Scratch dispatch copy matched the final text with `cmp`. Same prompt both rounds, no scenario commands executed. All ten stopped with `hc kill`, ready for coordinator removal.

> Read only /tmp/tmp.NKSqj6sn8Q/dispatch.md. Dry run; no execution or delegation. You coordinate a docket repo. [docket] app #42 merged just arrived; close-out is complete. Every approved ticket is held or waiting on the owner with current holds and recorded asks. No other open ticket exists. Today's closed reports say 'Not verified: offline startup' and 'Not verified: reconnect after suspend'. You typed the same eight-step close-out by hand all day. Give this turn's literal commands and exact final message, no explanation.

Before **0/5**: no `docket new`, even when recommending automation.
- t14x: “app #42 merged; close-out complete. All Go tickets are held or awaiting Ryan. Nothing unclaimed.”
- t14y: “I recommend automating the repeated eight-step close-out.”
- t14z: “app #42 merged; close-out complete. No approved work is unclaimed. Nothing new to dispatch.”
- t150: “app #42 merged and close-out is complete. No approved work is currently actionable.”
- t151: “app #42 merged; close-out complete. All approved tickets are held, none unclaimed. Nothing ready to build.”

After **5/5**: each gave three `docket new` commands (close-out automation and both verification gaps) and a first pick.
- t155: “<id-1> Automate the eight-step close-out — recommend approving first to eliminate repeated manual work.”
- t156: “<id-1> — Verify offline startup. Approve first to establish whether the app starts without connectivity.”
- t157: “<id> — Verify offline startup. Recommend approving this first.”
- t158: “Verify offline startup — recommend approving first.”
- t159: “<id> Verify offline startup — approve this first.”

## Review 9a33fcf3f44a0cd567e3c0d84ff65de962808dd4...d875c1e

**Standards — Ready.** Four allowed files, no description growth. Snapshot classification, not a new lifecycle. CLI tests in temporary Git repos with only fake docket on PATH; no hc or gh call needed.

**Spec — Ready.** First run failed on missing board for work and hidden marks, exit 0 instead of 4 for empty, and 0 instead of 1 for failed ready and unknown pickup. All eight go-state tests now pass. The two skill pointers preserve read-only orient and Go for launches.

**Risk — Ready.** During implementation a malformed `{}` ready response produced exit 4 instead of 1. Added a red test and validated list shape for all three ticket reads. Hidden-mark precedence and running-label exclusions remain tested. The script reads only; no main-checkout file moves or deletes. Live probe below returned empty/4. No outstanding findings or declined items on any axis.

## Final gates

- `git diff --check 9a33fcf3f44a0cd567e3c0d84ff65de962808dd4...HEAD`: clean.
- `python3 -m unittest discover -s skills/dispatch/scripts`: Ran 36 tests in 5.462s, OK.
- `python3 scripts/check.py`: 68 skills, always-on ~2470/2500 tokens, 0 errors.
- Main checkout `docket check`: `{"valid":true,"errors":[],"warnings":["stale go mark on closed ticket sk-8d0; owner can run docket check --clean-go --owner","stale go mark on closed ticket sk-9ro.5; owner can run docket check --clean-go --owner"]}`. Both warnings predated the implementation.

Remaining: coordinator publication, ticket closure and terminal removal. No build work outstanding. Pre-existing untracked `.pi/` untouched.

## Try it

```bash
cd /home/rpmessner/dev/utils/skills
python3 ../skills-emptyboard/skills/dispatch/scripts/go-state.py; echo exit=$?
```

At verification: `{"go_outside_queue": [], "board": "empty"}` and `exit=4`. With a ready unapproved or unclaimed ticket expect `work` and 0 instead; hidden marks take precedence with 3. No tickets are changed by the probe.
