# sk-aol — Specified looks

Commit `ecd4ef9ffdcb85e807e056be2c481088b2733b8e` on `feat/sk-aol-specified-look`, reviewed against `27c734d83a2b6b2051fdf32fb2203fab050dea37`.

`launch.py` validates `Specified: the owner described the look` against live ticket data, records the marker in the loop and inserts the quoted lines into the brief before dispatch. `--self --design specified` skips the brief. With Specified and `--also`, lines follow ticket order. `closeout.py` requires manifest evidence for each specified ticket and matching Visual change lines without a pictured pick. Updated the two dispatch references.

## Evidence

- Real scratch Docket, isolated HOME and XDG config/data: `docket show app-0sv --json` returned `"visual":"specified","visual_quote":"Align left.\nKeep it blue."`. `docket doc show loop app-0sv --json` returned `"design":["Specified: the owner described the look"]` with no unknown lines.
- `docket ready --go --json` returned `[]` because the new ticket was in backlog. Pickup `"unclaimed"` is stated by the Docket coordinator, not observed here. Confirmed in Docket commit `eec288a`, `crates/docket-cli/tests/work_approval.rs:109`, `short_form_repair_and_visual_pickup`: the test asserts unclaimed for Specified and No, needs_design for Yes. Per t75, no scratch Go requested or attempted after the guard refusal below.
- Red: None launched the specified ticket; self rejected `specified`; publication tried to read design options from a quote. Green: CLI tests exercise refusals, multiline quote insertion and refresh, mixed self builds, missing manifest, missing Visual change, missing second ticket evidence, successful pinned pictures, and existing design picks. Seven focused checks rerun after commit: OK (7.308s). Local fixture remotes and fake GitHub only.

## Review notes

- Standards: no open findings. Reused atomic brief replacement, existing loop format and capture checks. No new dependencies or lifecycle states.
- Spec: no open findings. Checked marker/label mismatches, None, mixed tickets, no question lookup and per-ticket evidence. Existing manifest convention for a genuinely new screen (`before: new`) is unchanged.
- Risk: no open findings. Real Docket preserved the marker; the round test replaced a stale quote without adding a second Design record. Existing selected-option evidence tests still reject incomplete manifests. No real PR or real assets branch exercised.

## Final gates

- `nice -n 19 python3 scripts/check.py`: `68 skills, always-on ~2469/2500 tokens, 0 errors`.
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: `Ran 369 tests in 178.094s`, `OK`.
- `git diff --check 27c734d83a2b6b2051fdf32fb2203fab050dea37...HEAD`: clean. Main checkout `docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`. Commit hook also warned `sk-4wr.3: claimed, nothing running`.

Remaining: coordinator publication. No child terminals started. No ticket changes. No browser check required.

## Guard refusal (for dotfiles coordinator)

```text
BLOCKED: Owner action or unclear target: ask the owner through a docket question.
Command: s=$(mktemp -d); echo $s; src=$PWD/../skills; cd "$s"; export HOME=$PWD XDG_CONFIG_HOME=$PWD/config XDG_DATA_HOME=$PWD/data; git init -q; docket init --prefix sk; mkdir -p .git/docket/go; cp "$src/.git/docket/go/sk-4wr" .git/docket/go/; cp "$src/tickets/sk-4wr.md" tickets/; docket new 'Move title' --type chore --parent sk-4wr --body $'## For you\nMove the title.\n## How to check\nOpen the page.\n## Visual change\nSpecified\n> Align left.\n> Keep it blue.'; docket ready --go --json | head -c 1200
```
