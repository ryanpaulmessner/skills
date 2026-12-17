## Summary

A new `walkthrough` skill. A walkthrough file describes a feature step by step for someone who did not build it: what each step shows, what changed, what to do and what to see. The same file is used three ways.

```text
walkthrough.cjs
  check  <file>                       shape only, no browser
  play   <file> --url <localhost>     visible Chromium + narration panel
           intro -> step: say / changed (highlighted) / see
           Next runs the step's actions, then waits for its check; Back revisits narration
           Collapse to a "Step N of M" tab; Move left / Move right; page stays clickable
  record <file> --url <localhost> --out <dir>
           headless 1440x900, saves .webm, exit 1 naming the step whose check is missing
SKILL.md
  how to write the file; live mode: Claude in Chrome, one step at a time, only when asked
```

- **Driver:** the Playwright 1.65.0 package and Chromium already on this machine. Nothing is downloaded.
- **Seed commands:** the file lists them, but the script never runs them.
- **`catalog.toml`:** lists the new skill.
- **`skills/foreman/SKILL.md`:** its description is shortened to keep the always-on skill descriptions within 2,500 tokens. The skill body is unchanged.

## Evidence

- **Before:** no way to play or record a feature walkthrough.
- **After:**
  - `node --test skills/walkthrough/scripts/test_*.cjs` with the browser tests on: 8 passed, 0 failed.
  - `scripts/check.py`: 67 skills, ~2499/2500 tokens, 0 errors.
  - `record` on a static page: exit 0 with a video. With the checked element removed: `Step 1 "Open the editor" failed (check: #editor-ready)`, exit 1.
  - Panel screenshots in light and dark: the intro, a step with a change highlighted, collapsed, and moved left with the app's top-right control still clickable.

## Merge Danger

**Door:** two-way. It adds a skill and changes one description.

**Blast Radius:** small. The skill acts only when run. The shorter `foreman` description could change when that skill is picked automatically; its trigger words (tickets, build sessions, approvals, close-out, adopt) are still there.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
