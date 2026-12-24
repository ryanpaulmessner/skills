# House skills for Claude Code and pi

A skill is a `SKILL.md` file that tells an agent how to do one job. Both Claude Code and pi read the same set here. It combines original skills with work from Matt Pocock, Superpowers, pstack, and [other sources](THIRD_PARTY_NOTICES.md). Where two sources cover the same job, we pick one approach or combine them. [catalog.toml](catalog.toml) records the source commits and what we kept or left out.

[Find a skill](#find-a-skill) · [Install](#install-the-skills) · [Make a change](#add-or-change-a-skill) · [Sync upstream](#review-upstream-changes) · [Find a build](#find-a-build)

## From idea to merge

Start with `flow` if you don't know which step comes next. For a bug, start with `diagnosing-bugs` and reproduce it first.

| Step | Skills | What happens |
| --- | --- | --- |
| Define the change | `tight-spec`, `design-pack` | Agree on the goal, exclusions, and acceptance checks. Review the design before approving the spec. |
| Plan the work | `to-tickets` | Split the approved spec into an epic and testable slices. Review the plan before work starts. |
| Build one slice | `dispatch`, `implement`, `tdd` | The Claude Code coordinator gives a pi session a brief and its own worktree. The builder tests the change and reports back. |
| Check the result | `verify-before-claiming`, `code-review` | The coordinator reruns the checks and compares the diff with the brief. |
| Try it | `devserve`, `walkthrough` | For user-facing work, try the preview and review the recording before publication. |
| Publish | `dispatch`, `pr` | Follow repo publication rules. In owner-managed forks, prepare the branch and PR draft locally for the owner to push and merge. |

## Find a skill

Each link opens the instructions. To see which steps you start yourself, look for the asterisks in [the workflow map](skills/flow/SKILL.md).

### Decide what to build

- [flow](skills/flow/SKILL.md) Choose the next skill for the task.
- [orient](skills/orient/SKILL.md) Check where a project stands before resuming work.
- [triage](skills/triage/SKILL.md) Turn incoming requests into briefs an agent can work from.
- [wayfinder](skills/wayfinder/SKILL.md) Identify decisions that block a project across sessions.
- [research](skills/research/SKILL.md) Answer a question from primary sources and save the findings.
- [grilling](skills/grilling/SKILL.md) Challenge the assumptions behind a plan.
- [prototype](skills/prototype/SKILL.md) Test a design idea with throwaway code.
- [tight-spec](skills/tight-spec/SKILL.md) Agree on scope and how to prove the change works.
- [design-pack](skills/design-pack/SKILL.md) Draw the data, states, flows, and screens for a spec.
- [to-tickets](skills/to-tickets/SKILL.md) Break the spec into tickets and record what blocks each one.

### Coordinate and ship work

- [tickets](skills/tickets/SKILL.md) Choose the repo's ticket tool and find document paths.
- [dispatch](skills/dispatch/SKILL.md) Launch and review pi builds in Herdr as the coordinator.
- [using-git-worktrees](skills/using-git-worktrees/SKILL.md) Isolate a branch in its own working directory.
- [implement](skills/implement/SKILL.md) Work through ready tickets one at a time.
- [devserve](skills/devserve/SKILL.md) Start, inspect, or remove a worktree's app preview.
- [walkthrough](skills/walkthrough/SKILL.md) Record, replay, or demonstrate a feature in Chrome.
- [handoff](skills/handoff/SKILL.md) Leave the next session enough context to continue.
- [pr](skills/pr/SKILL.md) Write the pull request description.
- [finishing-a-development-branch](skills/finishing-a-development-branch/SKILL.md) Decide how to integrate a tested branch.

### Design and change code

- [domain-modeling](skills/domain-modeling/SKILL.md) Define project terms and record architecture decisions.
- [principles](skills/principles/SKILL.md) Find an engineering rule that applies to a design choice.
- [codebase-design](skills/codebase-design/SKILL.md) Decide what a module exposes and where to test it.
- [improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md) Find modules that could hide more complexity.
- [diagnosing-bugs](skills/diagnosing-bugs/SKILL.md) Reproduce wrong behavior and isolate its cause.
- [tdd](skills/tdd/SKILL.md) Drive a fix or feature with a failing test.
- [no-comments](skills/no-comments/SKILL.md) Review comments in a diff and turn constraints into checks.

### Verify and review

- [verify-before-claiming](skills/verify-before-claiming/SKILL.md) Check a claim against the actual result before reporting it.
- [code-review](skills/code-review/SKILL.md) Review a branch against the standards and spec, or handle feedback.
- [security-audit](skills/security-audit/SKILL.md) Review code and services for security risks.
- [benchmark-checklist](skills/benchmark-checklist/SKILL.md) Check whether a performance measurement supports a claim.
- [create-verification-skill](skills/create-verification-skill/SKILL.md) Give a repo a repeatable way to drive its app like a user.
- [maintain-verification-skill](skills/maintain-verification-skill/SKILL.md) Compare those checks with the current app.
- [statechart](skills/statechart/SKILL.md) Check a TLA+ model and diagram paths to invalid states.
- [create-formal-verification-skill](skills/create-formal-verification-skill/SKILL.md) Set up checks for rules such as safe retries or ordering.
- [maintain-formal-verification-skill](skills/maintain-formal-verification-skill/SKILL.md) Reconcile the model and checks with changed code.

### Build and critique interfaces

- [information-architecture](skills/information-architecture/SKILL.md) Plan the navigation, labels, and content hierarchy.
- [pick-ui-library](skills/pick-ui-library/SKILL.md) Choose a frontend library.
- [ux-laws](skills/ux-laws/SKILL.md) Apply UX principles to sizing, grouping, and order.
- [ui-patterns](skills/ui-patterns/SKILL.md) Write interface copy and design empty, loading, and error states.
- [emil-design-eng](skills/emil-design-eng/SKILL.md) Refine component details and interactions.
- [apple-design](skills/apple-design/SKILL.md) Design gestures, spring motion, and layered interfaces.
- [break-ui](skills/break-ui/SKILL.md) Render a screen with extreme or missing data.
- [ux-critique](skills/ux-critique/SKILL.md) Evaluate a rendered screen or a multi-step interaction.

### Work on motion

- [animation-vocabulary](skills/animation-vocabulary/SKILL.md) Find the name for an effect you can describe.
- [find-animation-opportunities](skills/find-animation-opportunities/SKILL.md) Identify interactions where motion would help.
- [animate](skills/animate/SKILL.md) Implement a transition or animation.
- [animation-performance](skills/animation-performance/SKILL.md) Diagnose dropped frames.
- [review-animations](skills/review-animations/SKILL.md) Critique existing motion.
- [improve-animations](skills/improve-animations/SKILL.md) Audit motion across an app and prioritize fixes.

### Write, explain, and teach

- [writing-for-people](skills/writing-for-people/SKILL.md) Edit docs, commit messages, and other prose for human readers.
- [writing-for-agents](skills/writing-for-agents/SKILL.md) Write and test instructions for agents.
- [writing-fragments](skills/writing-fragments/SKILL.md) Collect raw material for an article.
- [writing-shape](skills/writing-shape/SKILL.md) Shape an article paragraph by paragraph.
- [writing-beats](skills/writing-beats/SKILL.md) Order ideas so readers meet each term before they need it.
- [show-me](skills/show-me/SKILL.md) Explain a topic with a diagram, sketch, or HTML example.
- [wait-what](skills/wait-what/SKILL.md) Ask for a different explanation of the last message.
- [teach](skills/teach/SKILL.md) Learn a concept over several sessions.
- [wizard](skills/wizard/SKILL.md) Build a Bash guide for steps only a person can perform.

### Maintain the tools and workflow

- [analyze-sessions](skills/analyze-sessions/SKILL.md) Search past agent chats for decisions or recurring problems.
- [retro](skills/retro/SKILL.md) Review what helped or hindered a session.
- [lessons](skills/lessons/SKILL.md) Turn a correction into a proposed check and a ticket.
- [correct](skills/correct/SKILL.md) Find recurring mistakes in a repo and prevent them in code or tests.
- [skills-sync](skills/skills-sync/SKILL.md) Review upstream changes and decide what to bring into this set.

## Install the skills

Clone this repo somewhere permanent. The links point to that checkout, so edits there affect both tools. You don't need the upstream repos to use the skills.
To check the catalog on a new machine, run `python3 scripts/check.py` and use the `git clone` commands it prints to fetch missing upstream repos.

From the repo root, preview the links with Python 3:

```sh
python scripts/link.py
```

Add `--codex-docket` to include the dedicated Codex home. To move from an older checkout, add `--replace-from <old-checkout>` and review the proposed removals. Claude Code reads `~/.claude/skills/` and pi reads `~/.agents/skills/`. After checking the preview, add `--apply` to the same command. It creates missing directories, applies the links, then checks the installed Docket contract and records launcher compatibility. If the check fails, the links stay installed and the command exits nonzero. The script skips real directories but replaces same-name symlinks. It removes stale links into this checkout or the explicitly replaced checkout and leaves unrelated broken links alone. Separately point Docket’s coordinator launcher at the permanent checkout’s `skills/dispatch/scripts/coordinator-start` before retiring the old checkout. New coordinators and owner chats default to Claude Code. Use `coordinator-start --pair --agent codex --chat-agent codex <repo>` for a Codex pair. Existing sessions stay in place.

Start a fresh session and ask the agent to use `flow` to pick a skill for a task. The links install instructions, not the tools they call. For example, `dispatch` needs Herdr. The optional [house-guard extension](pi/house-guard/) runs Claude Code's Bash hooks in pi, stops pi's edit and write tools from changing the docket owner's records, and requires separate setup.

## Add or change a skill

1. Look up the job in [catalog.toml](catalog.toml). If a skill already does it, edit that skill.
2. For a new job, create `skills/<name>/SKILL.md`. Match the front matter `name` to the lowercase, hyphenated directory name. Describe when to use it in one or two sentences. Keep long examples in `references/`.
3. Add a `[[skill]]` entry with `name`, `job`, `mode`, and `from`. For original work, use `mode = "own"` and `from = []`. Add one linked line under [Find a skill](#find-a-skill).
4. Try the task with and without the instructions. Check that the agent takes the intended action.

For the checks, use Python 3.9 or newer and Docket. Clone each catalog source from its `repo` URL into its `path` and check out its `pin`. Keep these copies read-only. The checker looks up files in those directories, not on GitHub.

Before committing, run:

```sh
python scripts/check.py
docket check
```

Look for `0 errors` within the token budget. The checker compares the catalog with skill directories and README links, checks source coverage, and estimates the cost of names and descriptions that agents always load. Docket checks the ticket records. If you added, renamed, or removed a skill, preview the links again from your permanent checkout.

### Optional catalog checks

Run `hooks/pre-commit` from the repo root to check what Git will commit. It runs the staged `scripts/check.py` in a temporary checkout, so unstaged fixes cannot hide errors. Missing catalog sources block the commit too. Only enable it in a trusted checkout.

To run it automatically, first check `git config --show-origin --get core.hooksPath`. If a path is configured, use that hook manager’s project-specific setup. Leave shared hooks and Git settings alone.

With Git’s default hooks directory and **no existing pre-commit hook**, run these commands from the permanent checkout. Worktrees share the hook.

```sh
hook="$(git rev-parse --git-path hooks)/pre-commit"
ln -s "$PWD/hooks/pre-commit" "$hook"
```

To undo, run `unlink "$hook"` only after checking that `readlink "$hook"` still points to the link target above.

If you already have a repository-local shell hook, keep it. Add `hooks/pre-commit || exit $?` on its own line after the existing checks pass, before the final `exit 0`, at the repo root. Remove just that line to undo.

Run `python3 scripts/linked_cost.py` separately to estimate the extra cost of linked skills in Claude Code, pi and the dedicated Codex profile. It reads Codex links from `$CODEX_DOCKET_HOME/skills`, defaulting to `~/.codex-docket/skills`. It creates no directories and prints totals only. A nonzero skipped count means some links, files or harness directories could not be read or parsed.

The estimate counts each distinct linked skill file once across all three directories. It excludes this checkout and its Git worktrees and assigns zero tokens to skills with `disable-model-invocation: true`. The house budget and commit check ignore local links.

During migration, links may still point to a separate clone. Pass its checkout root to exclude its `skills/` directory too. For example, if the previous clone is a sibling named `previous-clone`, run

```sh
python3 scripts/linked_cost.py --house-checkout ../previous-clone
```

Repeat `--house-checkout` for each additional clone. Work skills elsewhere still count even when their names match house skills.

## Review upstream changes

[skills-sync](skills/skills-sync/SKILL.md) uses [scripts/sync.py](scripts/sync.py) to fetch each source and compare its pin with the default branch on `origin`. The script writes [reports/YYYY-MM-DD.md](reports/) without changing the house skills.

- `adopt`: Copy the upstream version exactly, except for the provenance comment.
- `adapt` or `merge`: Review the diff against the house version. Keep the source references and commits in the provenance comment.
- `own`: The script skips these skills.

Review new skills and missing paths too. Record decisions in tickets and give each `[[drop]]` a reason. Advance a source's pin only after you decide every change from that source. An early bump hides pending changes from the next report.

## Measure a skill

[evals/code-review/](evals/code-review/README.md) holds a fixed benchmark for the [code-review](skills/code-review/SKILL.md) skill, built for a SkillOpt experiment ([spec](docs/specs/skillopt-first-experiment.md)):

- twelve seeded fixtures, split into train, selection and test sets;
- frozen gold labels;
- a deterministic scorer;
- a runner that refuses to start while an API key variable is set, proves the house hooks against a scratch fixture, and runs Codex rollouts under those hooks without user MCP servers.

Use it to compare two versions of the skill on the same fixtures before you change it.

## Chat and coordinator

Each repo runs two sessions in its Herdr space. `coordinator-start --pair <repo>` starts or focuses both; add `--chat-agent pi` to run chat on Pi.

- **Chat** (tab `chat`) is where Ryan talks. It answers from the records: tickets, questions, pull requests and build reports. It files work he asks for in his own words, and passes instructions such as "stop that build" to the coordinator. It never launches, steers or merges.
- **Coordinator** (tab `coordinator`) runs the loop: it launches builds, reviews reports, publishes, merges approved PRs and retires builds. A build's question reaches docket's Questions screen through the coordinator whether or not chat is open.

Either session can be closed and started again without losing work, because instructions and asks live in docket. `coordinator-start <repo> --issue <ticket>` opens a chat about one ticket; it ends when the ticket closes. [The trial](skills/dispatch/trial.md) records what has been checked and what is still unproven.

## Find a build

On a far machine, `coordinator-start --headless --json [--fresh | --resume-from ADDRESS] REPO` (or `--global` instead of `REPO`) returns the live terminal’s address without opening or focusing Herdr.

Start with the ticket ID in [tickets/](tickets/). The coordinator keeps the brief, builder's report, and review in `builds/<ticket-id>/`. Each build is started and finished by commands in [skills/dispatch/scripts/](skills/dispatch/scripts/): `launch.py` writes the brief from [one template](skills/dispatch/brief-template.md) and starts the session, `closeout.py` opens the PR, and after Ryan approves it retires the build, and `sync-main.py` brings the main checkout level after a merge. `coordinator-start <repo>` starts a repo's coordinator, or brings back the session of one whose terminal was closed (`--fresh` starts a new one); docket's window uses the same command. Ticket and question records reach `main` in their own PR at epic close or handoff, not in feature PRs. See [one build with review rounds](builds/sk-fol.1/). [Project specs](docs/specs/) describe the intended behavior across tickets. Older records also live in [briefs](docs/briefs/) and [sessions](docs/sessions/).
