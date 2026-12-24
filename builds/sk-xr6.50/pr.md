## Summary

When a design round passes review, the factory runner now files the pictured design question for the owner and only then retires the round. Before, runner row 7 retired the round first, but `closeout.py` refuses to retire a design round until its question is open, and the writer worker only drafts the question; nothing filed it. The row could not run as written.

| | From | Event | To | Effects |
| --- | --- | --- | --- | --- |
| Before, row 7 | `design_review` | `verdict_pass` | `design_pick` | `retire_design_round`, `start_design_question_writer` |
| After, row 7 | `design_review` | `verdict_pass` | `writing_design_question` | `start_design_question_writer` |
| After, row 7a | `writing_design_question` | `design_question_written` | `filing_design_question` | `file_design_question` |
| After, row 7b | `filing_design_question` | `design_question_open` | `design_pick` | `retire_design_round` |

The filing step is a new script:

```sh
python3 "$D/file-design-question.py" TICKET --draft DRAFT.json --report REVIEWED-REPORT.md
# {"ticket": "TICKET", "id": "QUESTION", "status": "open"}
```

- It refuses a draft whose images are not pinned to a commit, do not belong to this ticket and change, or do not match the reviewed report's `Image:` lines in order.
- After filing it reads the question back and succeeds only if that exact question is open. Running it again with the same draft returns the same question; a different draft for an open question is refused.
- The writer worker still only drafts; its file now says what the draft contains.
- `closeout.py`'s rule is unchanged: a design round retires only with its question open or answered and its images verified. A coordinator's own design-round steps are unchanged.

## Evidence

Nothing to try by hand: runner rows and a runner-facing script.

- **Before:** `python3 -m unittest discover -s scripts -p test_check_factory.py -k files_an_open_question` failed: row 7's effects were `['retire_design_round', 'start_design_question_writer']`.

  **After:** the module passes (38 tests); `python3 scripts/check_factory.py` reports `11 stages, 9 workers, 0 errors`.

- `test_file_design_question.py`: 4 tests, OK — filing, unpinned or unreviewed images refused before any write, exact reuse and conflict, and refusal when the read-back is not open.
- Against real docket in a scratch repo: the script returned an open question ID, a rerun returned the same ID, and `docket question ls` showed exactly one open pictured question.

Not verified: image reachability on GitHub, and a live foreman runner taking the new rows; foreman adopts the two states, two events and the filing step at a pin bump.

## Merge Danger

**Door:** two-way

**Blast Radius:** runner

Nothing in dispatch calls the new script; coordinators file design questions as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
