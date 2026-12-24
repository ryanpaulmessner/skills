---
name: pr
description: "Use when writing a PR body."
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

<!-- house: adapt; from: mattpocock:skills/engineering/pr@49dd158. Edits: optional Try it section after Summary; explain omissions under Evidence. -->

Select `$TICKETS` per the `tickets` skill. Save the PR body to `$($TICKETS doc path pr <id>)`.

If the diff changes what a user sees, name each visual change in **both the title and Summary**, including a colour sweep or restyle beyond the original scope. Embed before/after captures under **Evidence**. Never leave the change only under **Not verified**.

For a marked build, include the plain lines below in their sections. List all build IDs once, copy one Design line per marked ticket from the brief and add one Visual change line and table row per change in `design_options[approved_option]`. Repeat rows for more states. Keep the body out of the reviewed commit. Omit these lines and the table for unmarked builds.

```markdown
## Summary

<diagram, diff-sketch, or tree>

Tickets: TICKET OTHER-TICKET
Design: TICKET QUESTION PROPOSAL OPTION
Visual change: TICKET/NAME: description

## Try it

<What to run or open and what you should see. If nothing can be tried, omit this section and say why in one line under Evidence.>

## Evidence

- **Before:** <screenshot/output/failing test run>
  **After:** <screenshot/output/passing test run>

Captured: BASE HEAD

| Change | Before | After |
| --- | --- | --- |
| TICKET/NAME | ![before](<url at commit>) | ![after](<url at commit>) |

## Merge Danger

**Door:** <one-way or two-way>

<optional: description>

**Blast Radius:** <one-word description>

<optional: potential ramifications of merge>
```

If the repo's builder rules or AGENTS.md ask for more sections (for example `## Staging check`), add them after Evidence, in the form those rules give.

## Sections

Skip all preambles and keep prose brief. Use the user's domain language from `GLOSSARY.md`.

### Summary

Pick the smallest view that makes the key point clear.

- Show logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

- Show runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- Show UI structure as a component tree, including state and module boundaries that matter:

```text
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- Show file responsibility or a broad refactor as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

- Show component interaction, control flow, or data flow with Mermaid:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

- Use `diff` when the point is what changes and the surrounding shape already exists. Match the diff shape to the topic.

For a component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

For a file-layout change:

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # expands the slash command
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

For a call-tree or call-stack change:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

For a state or control-flow change:

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

- Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target shape:

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1);
  return `use the ${skillName} skill`;
}
```

#### Guidance

Place each visual next to the short text it supports. Keep only the calls, files, props, states, and boundaries needed to answer the user's current question or the options to resolve the current discussion point.

You may use one of these, you may use several, it is unlikely you will use all of them. Use your judgement and don't overwhelm the user.

### Evidence

Concrete evidence that the change works. Show a before and after.

Screenshots are S-tier, and required when the change alters anything the user sees (a window, page, terminal layout, theme): the reviewer sees the change in the PR without running it (user, 2026-12-13).

- Embed captures in a Change / Before / After table, one row per `TICKET/CHANGE`. Put extra states below the table.
- Use full final base and head commit IDs for `Captured:`. Capture both revisions at the same width, theme and data, even for new UI (show the previous screen). Never reuse proposal URLs. Recapture after a push changes either revision.
- For `closeout.py publish` where pictures go to `pr-assets`, leave the table out of `pr.md`. Write `builds/<primary>/evidence/manifest.json`, e.g. `[{"change":"app-1/badge","before":"old.png","after":"new.png","extra":["hover.png"]}]`. Use PNG filenames in that folder or absolute paths, with distinct names per change. `extra` is optional. Match every selected design change exactly. `publish` pushes only listed pictures to the orphan `pr-assets` branch, checks the pinned blobs and inserts the table and extras. Check the rendered PR.
- **Local pictures** (`docket branch --json` names `code_repo`, or the main checkout’s committed `docket.toml` has `local_design_pictures = true`): no manifest and no `pr-assets`. Save each capture as a PNG under `builds/<ticket>/evidence/` in the ticket checkout, uncommitted, and embed it as `![after](builds/<ticket>/evidence/<name>/<file>.png)` in the Change / Before / After table: repo-relative, never a URL or `<img>`. Pictures stay on this machine and show in Docket. `publish` checks each file exists beneath the ticket checkout and pushes nothing. GitHub cannot render these paths.
- Without a manifest, where pictures go to `pr-assets`, provide the table yourself. Keep captures off the code branch. Embed `![after](https://github.com/<owner>/<repo>/blob/<full sha>/<ticket>/<name>/<file>.png?raw=true)` pinned to [`pr-assets`](#prepare-pr-assets) (never merge it). Require HTTP 200 for public images or check the private PR.
- Crop to the part that changed, or add one full-window capture for context plus crops. Caption each with what to look at.
- Captures of made-up data say so. Never capture the user's real private data into a public repo.
- No "before" exists for a new screen: say "new" in that cell.
- If a required capture is missing, stop before publishing and report the blocker.

Execution-based evidence is A-tier. Test results, console output. Show the exact test that now fails and passes, using pseudocode.

#### Prepare pr-assets

Never where pictures stay local (above). Leave the current checkout and index alone. Check both refs from the repo, recording each exit status.

```sh
git show-ref --exists refs/heads/pr-assets
git ls-remote --exit-code --heads origin refs/heads/pr-assets
```

Each returns 0 for present or 2 for absent. Stop on any other result, including an unreadable origin.

**Existing branch.** Fetch the remote tip if present. If only origin has `pr-assets`, start the local branch at that tip. Use a clean, separate worktree on `pr-assets` and keep the existing images and history. Stop on conflicting tips or a busy worktree. Never reset or recreate the branch.

**First use.** Proceed only if **both return 2**. Check `git worktree list --porcelain` and stop if another worktree already names `refs/heads/pr-assets`, even before its first commit. Replace `<new-parent>` with a fresh directory outside the checkout.

```sh
git worktree add --orphan <new-parent>/pr-assets
```

Git takes the branch name from the final directory. Omit `-b`, tracking flags (including `--no-track`) and any start point. In the new worktree, before staging, require `git branch --show-current` to print `pr-assets` and `git config --get-regexp '^branch\.pr-assets\.(remote|merge)$'` to print nothing and exit 1 (no upstream).

**Both cases.** Copy and `git add --` only the reviewed PNGs by exact path in the asset worktree. For design options use `TICKET/CHANGE/OPTION.png`. Docket matches the directory to the change key. Compare the entire `git diff --cached --name-status` with the reviewed list before committing. For two new options `a` and `b` across changes `frame` and `result`, only these four additions should appear.

```text
A	TICKET/frame/a.png
A	TICKET/frame/b.png
A	TICKET/result/a.png
A	TICKET/result/b.png
```

Stop on any mismatch, including `TICKET/a/frame.png`. After the first commit, `git rev-list --parents -n 1 HEAD` must print just the commit ID (no parents).

### Merge Danger

Describe whether it's a one-way or two-way door. You can walk back through two-way doors, but not one-way doors. A PR that is cheap to roll back is lower risk. Changes that involve destructive actions or hard-to-reverse decisions are one-way doors.

The blast radius is the potential impact or scope of the changes introduced by this PR. Consider all possibilities. Examples are layout shift, breakages for consumers, mobile responsiveness, etc.
