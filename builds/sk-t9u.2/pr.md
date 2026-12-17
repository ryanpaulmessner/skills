## Summary

Launching a build is two commands. The standing rules every brief must carry live in one file, and a build cannot start with a blank brief, without capacity, or without its startup being checked.

```text
launch.py prepare <ticket> --name <build> --branch <type/ticket-slug> [--also <ticket>...] [--worktree <path>] [--model <m>]
  refuse: default-branch or detached target, a live terminal already labelled for the ticket, a name in use
  create the worktree and branch; resolve brief and report paths
  write the brief from brief-template.md: Standing rules filled, each task slot as <<FILL: name>>
  write the loop record; print the brief path

launch.py start <ticket>
  refuse: a <<FILL: left in the brief; ticket not in docket capacity's next; Herdr unreadable
  record the attempt, then hc run with ticket and space labels and the owner variable
  wait up to 60 s for native state live and (working or turn >= 1)
  hold each --also ticket on the primary
  exit 0 started · 2 refused · 1 started but unconfirmed (never relaunch blindly)
```

- `skills/dispatch/brief-template.md` is new: the brief template and the default model, `openai-codex/gpt-6.3-astra` (the skill's billing text named a stale `gpt-6-astra`).
- `SKILL.md` Prepare and brief and Launch now point at the command and the template; 86 lines changed, mostly the inline template leaving.
- The template gains the rules today's briefs grew: what to do when a guard refuses, stopping one's own test sessions, and no docket owner verbs from a build.

## Try it

From the skills checkout after merge, with any ticket id (it only reads and prints):

```sh
python3 skills/dispatch/scripts/launch.py start sk-0x2
```

You should see a refusal (exit 2) saying there is no prepared loop record for that ticket; nothing is created or started.

## Evidence

- **Before:** every launch on 2026-12-13 was hand-typed; one brief named test files that do not exist and standing rules drifted between briefs.
  **After:** 25 command-line tests in temporary repos (refusals, happy path, two-ticket hold, unconfirmed startup), each seen failing first; 58 dispatch script tests pass on the merged branch, rerun by the coordinator. `python3 scripts/check.py`: 0 errors, token budget unchanged.
- One real check through the real `hc` in a scratch docket repo, with `sleep 300` standing in for pi: `hc get` showed the name, `ticket` and `herdr.space` labels, the worktree as cwd and `die_with_parent: false`; `start` exited 1 after 60 s because a `sleep` never reports working, which is the unconfirmed-startup path.
- Review fixed three Important findings: a new explicit worktree path was refused, newline injection into loop-record fields, and startup status interpreted inline rather than as declared transitions.

**Not verified:** no real pi build has been launched with it yet; the coordinator will launch the next approved build (sk-t9u.4) with it and the ticket stays open until then. Capacity is a snapshot, not a reservation: launches must stay one at a time.

## Merge Danger

**Door:** two-way

**Blast Radius:** coordinators

`SKILL.md` no longer contains the brief template inline: a coordinator that does not read `brief-template.md` has no template.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
