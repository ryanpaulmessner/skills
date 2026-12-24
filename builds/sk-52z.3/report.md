# sk-52z.3: What should a Pi build's starting context hold?

Research for map sk-52z (Pi build-session setup, aimed at build speed). Read-only. No model calls, no hc, no docket writes.

## Answer in brief

A dispatch build on Pi starts with about **77,100 characters** of fixed prompt: **16.6k tokens on openai-codex** (586 of 700 builds), **29.4k on Anthropic** and **19.0k on Google**. Two sources carry 61% of it, and builds never use either:

- **pi-subagents' tool schemas and skills.** 24.6k characters, 32%. `subagent`, `bg_wait` and `subagent_supervisor` were called 0 times in 700 builds.
- **The skill list.** 24.4k characters, 32%. It lists 53 skills. Builds read about 5, and the brief already names them by path.

Before the first edit, builds also read about 50k characters of overhead. Three items make up most of it, and each is triggered by a standing instruction rather than by the task:

- `hc --skill`: 25k characters, read in 87% of builds.
- `jev_find_skill` results: 5k characters, 82% of builds. The query is the skill names the brief already gave, and the scores are a mock classifier's P=0.00.
- `flow/SKILL.md`: 6.3k characters, 71% of builds.

Proposed set: launch builds with `--no-skills`, pass `--skill` for each skill the brief names plus a per-repo default, and leave pi-subagents out. Keep the AGENTS.md chain, scope its "start with `flow`" line to coordinators and chats, and replace "Read `hc --skill`" with the hc forms a build needs. On openai this cuts the fixed prompt from about 16.6k to about 6.6k tokens, and tokens at the first edit from about 49k to about 31k.

**Speed claim, stated honestly:** the measured overhead turns cost a median of 7.6 model-seconds per openai build (mean 10.7 s). The rest of the gain comes from re-sending fewer cached tokens on each of a median 59 turns, and that has not been measured. This is a seconds-scale lever on builds that take 11 to 45 minutes. Its size has to come from the sk-52z.1 re-runs.

## Method

- **Ground truth: Pi session logs**, `~/.pi/agent/sessions/*/*.jsonl`. Pi writes the system prompt as a `message` of role `system`. It has a `sections` map (`preamble`, `tools`, `rules`, `docs`, `project_context`, `skills`, `model`, `cwd`) and a `toolsAdded` array that holds the full tool schemas. The first assistant `usage` gives the prompt tokens: `input + cacheRead + cacheWrite`.
- **Which sessions count as builds:** those whose first user message reads `builds/<id>/brief*.md`, which is how dispatch launches them. This gave **700 sessions** from 2026-11-22 to 2026-12-19 (696 of them since 12-12). 167 ran in skills worktrees and the rest in docket, dotfiles, music and WoW worktrees. Read-only test sessions don't get that message, so they are excluded.
- **Token estimates per source:** each source's characters (measured exactly from `sections` and `toolsAdded` in session `xr69-publish-round`, 2026-12-19, current config) divided by the chars-per-token ratio calibrated from the logs. The ratio is total prompt characters over first-turn prompt tokens for each provider. It is very stable: openai-codex **4.64** (range 4.64 to 4.72, n=470), google **4.07**, anthropic **2.63** (2.63 to 2.64, n=58). The ratio applies to the whole prompt, so per-source numbers assume uniform density. JSON schemas and paths probably tokenize worse than prose. No offline Claude or OpenAI tokenizer is available (`tiktoken` is not installed).
- **What counts as use:** a `read` call, or a `cat`/`sed`/`head` in bash, on a `SKILL.md` path. Counted once per session.
- Scripts are in `/tmp/claude-1000/s/360064684456/scratchpad/` (`scan.py`, `sys.py`, `use.py`, `startup.py`, `s523_turns.py`). Their data is in `s523_builds.json`.

## 1. Fixed starting context, by source

Characters are exact for the 2026-12-19 build. The openai and anthropic columns use the ratios above. "c/4" is the `scripts/check.py` method.

| Source | Chars | c/4 | openai tok | anthropic tok | Used by builds? |
|---|---:|---:|---:|---:|---|
| **Pi base prompt**: preamble 126, tool list 945, rules 1,447, docs 1,125, model 107, cwd 57 | 3,807 | 952 | 820 | 1,448 | Partly; see the notes below |
| **AGENTS.md chain**: `~/dev/AGENTS.md` 11,075 + worktree `AGENTS.md` 3,352 + wrapper | 14,702 | 3,676 | 3,169 | 5,590 | Yes; see §4 |
| **Skill list**, 53 entries plus header: | 24,405 | 6,101 | 5,260 | 9,279 | ~5 skills a build |
| ↳ house skills (42 model-invocable from `~/.agents/skills`) | 16,480 | 4,120 | 3,552 | 6,266 | see §3 |
| ↳ Omarchy 7 + superwhisper (`~/.pi/agent/skills`) | 6,276 | 1,569 | 1,353 | 2,386 | `omarchy` read in 20 of 700 (desktop/dotfiles); the others 0 |
| ↳ pi-subagents package skills (`pi-subagents`, `council-mode`) | 776 | 194 | 167 | 295 | 0 |
| ↳ repo `.agents/skills/beads` (tracked in git in this repo) | 552 | 138 | 119 | 210 | 2 reads; root AGENTS.md says "Never `bd`" |
| **Tool schemas** (`toolsAdded`): | 34,075 | 8,519 | 7,344 | 12,956 | |
| ↳ built-in `read bash edit write grep find ls` | 5,322 | 1,331 | 1,147 | 2,024 | Yes (grep in 67 sessions, ls 42, find 29) |
| ↳ **pi-subagents** `subagent` 18,871, `bg_wait` 4,491, `subagent_supervisor` 451 | 23,813 | 5,953 | 5,132 | 9,054 | **0 calls in 700 builds** |
| ↳ Omarchy extension `web_fetch`, `web_search` | 1,656 | 414 | 357 | 630 | 23 of 700 sessions |
| ↳ pi-jev `jev_find_tools`, `jev_find_skill`, `jev_evaluate` | 1,790 | 448 | 386 | 681 | find_skill: 578 sessions (redundant; §2); find_tools 4; evaluate 1 |
| ↳ pi-jev-route `jev_route_history`, `jev_supervision_status` | 860 | 215 | 185 | 327 | 0 |
| ↳ pi-jev-lens `recall` | 634 | 159 | 137 | 241 | 1,839 calls in 531 sessions (needed while lens truncates output) |
| **First user message** (dispatch launch line) | 113 | 28 | 24 | 43 | Yes |
| **Total** | **77,102** | 19,276 | **16,617** (measured median 16,631) | **29,316** (measured 29,416) | |

Notes on the Pi base prompt:

- **Rules lines:** 3 come from pi-jev (`jev_find_tools`, `jev_find_skill`, `jev_evaluate`; about 420 chars) and 4 from Omarchy's web tools (about 390). One is the pi-subagents line: "Do not invoke subagents unless…".
- **The `docs` block** (1,125 chars) points at Pi's own docs. Builds need it only when working on Pi extensions such as house-guard. It is built into Pi, and the only way to remove it found here is `--system-prompt`, which replaces the whole prompt.
- **The AGENTS.md chain** is the median across builds: `project_context` is 15,151 chars, and it varies with the repo's AGENTS.md. Pi reads `~/dev/AGENTS.md` and `<worktree>/AGENTS.md` and nothing else (both CLAUDE.md files are symlinks to them). The ancestor `~/dev/utils/` has none.

**The brief**, read in turn 1. The template `skills/dispatch/brief-template.md` is 7,167 chars. The 163 real `builds/*/brief.md` have a median of **9,314 chars** (max 13,024), about 2.0k openai or 3.5k anthropic tokens. Of that, about 6.3k is the same in every brief: Standing rules (median 3,982), Browser checks (~850, present even in non-UI builds), Report back (698), Build loop (325) and Tickets (244). About 3k is specific to the ticket.

**The check.py budget does not measure what Pi sends.** `scripts/check.py` counts `(len(name)+len(description))//4` over model-invocable house skills: **2,469 of 2,500**. Pi renders each skill as `<skill><name>…<description>…<location>~/.agents/skills/<name>/SKILL.md</location></skill>`. The house list therefore costs 16,480 chars, which is 4,120 by c/4, or 1.67× the budget figure. Another 7.6k chars (31% of the list) comes from outside this repo (Omarchy, superwhisper, pi-subagents, the repo-local beads skill) and is not budgeted at all. Pi does honour `disable-model-invocation: true`: the 26 such house skills (tight-spec, to-tickets, implement, handoff and others) are not listed.

## 2. Startup reads before the first edit

Measured over all 700 builds up to the first `edit` or `write` call. "Frac" is the share of builds that read the item before their first edit.

| Read | Frac (openai, n=593) | Median chars | ~openai tok | Trigger |
|---|---:|---:|---:|---|
| Brief | 1.00 | 9,175 | 1,977 | launch line |
| SKILL.md files | 0.99 | 10,143 | 2,186 | brief "Skills" section and AGENTS.md "start with `flow`" |
| `hc --skill` | 0.94 | 25,217 | 5,435 | brief standing rule 1: "Read `hc --skill` before driving terminals" |
| `jev_find_skill` results | 0.96 | 5,161 | 1,112 | pi-jev rule: "Use jev_find_skill when working on specialized tasks" |
| Code and other reads | — | 59,075 | 12,732 | the work itself |

**Medians at the first edit (openai):** 48.8k prompt tokens, 15 turns and 87 s wall time. Median whole build: 59 turns, peak context 90k tokens, 11.4 min (anthropic 45 min). Compaction ran in 7 of 700 builds, so starting-context size is not driving compaction today. That belongs to sk-52z.4.

**Turns spent only on overhead reads** (turns whose every tool call was a skill read, `hc --skill` or `jev_find_skill`): openai has a median of 2 turns, 7.6 model-seconds (mean 10.7 s). Anthropic and Google have a median of 0, because they batch these reads with work reads or skip them.

**`jev_find_skill` repeats what the brief says.** The top queries are `"tdd code-review verify-before-claiming"` (25 calls) and `"tdd"` (16), which are skill names the brief already gave with their paths. The results carry `P=0.00` scores for unrelated skills such as `animate`, `omarchy-make-plugin` and `create-formal-verification-skill`. This matches the map's note that jev runs a mock classifier without a TypeSafe key.

**`flow` is read in 494 of 700 builds** (71%) at a median of turn 4, but only 4 of 163 briefs mention it. The trigger is `~/dev/AGENTS.md` "Make these integral": "start with `flow` (the map)". The brief has already chosen the build's skills, so for a build this read is pure overhead (6,346 chars).

## 3. Which skills builds use

These are the sessions out of 700 that read each `SKILL.md`. The count includes skills-repo builds that read a skill in order to edit it.

- **Read in most builds:**
  - verify-before-claiming: 598
  - code-review: 589
  - flow: 494
  - tdd: 451
  - tickets: 356
- **Read often, depending on the ticket:**
  - writing-for-agents: 149 (90 of them in skills-repo builds)
  - ux-critique: 141
  - ui-patterns: 140
  - writing-for-people: 125
  - diagnosing-bugs: 106
  - design-pack: 89
  - principles: 60
  - ux-laws: 55
  - pr: 55
  - dispatch: 53 (46 in skills-repo builds)
- **Read sometimes:**
  - verify-merge-approval: 38
  - verify-form-engine (form-engine repo): 32
  - codebase-design: 21
  - omarchy: 20
  - research: 19
  - foreman: 17
  - orient: 16
  - lessons: 16
  - tight-spec: 15
  - devserve: 13
  - prototype: 9
  - to-tickets: 9
  - statechart: 8
  - security-audit: 8
  - walkthrough, grilling: ≤5 each
- **Never read in 700 builds, though listed:**
  - animation-performance
  - animation-vocabulary
  - apple-design
  - ask-sonner
  - break-ui
  - find-animation-opportunities
  - git-guardrails-claude-code
  - migrate-to-shoehorn
  - scaffold-exercises
  - setup-pre-commit
  - omarchy-contribute, omarchy-diagnose-crash, omarchy-make-app, omarchy-make-game, omarchy-make-plugin, omarchy-make-theme
  - superwhisper
  - pi-subagents, council-mode
- **Read 1 to 4 times in 700:**
  - animate 3
  - improve-animations 1
  - emil-design-eng 1
  - using-git-worktrees 1
  - finishing-a-development-branch 2
  - wizard 2
  - domain-modeling 2
  - analyze-sessions 2
  - beads 2
  - Coordinator skills (orient, dispatch outside the skills repo) are read occasionally, but a build has no use for them.

Builds find their skills through the brief's "Skills" section, not through the listing. Skills the listing hides (tight-spec 15, to-tickets 9, statechart 8, wayfinder 3) were read anyway when a brief or doc named them, which shows that path-based loading already works without the listing.

Anthropic (Haiku) builds read a skill before their first edit in only 32% of runs, against 99% on openai. That is a quality signal for sk-0kq or sk-52z.1, outside this ticket.

## 4. What builds don't need from the AGENTS.md chain

Sizes of the sections of `~/dev/AGENTS.md` (11,075 chars):

- **Working agreement, 2,615:** relevant to builds.
- **Design preferences, 1,401:** relevant.
- **Workflow, 2,684:** mostly coordinator work: planning into tickets, rundowns, PR and merge commands, ticket filing, READMEs at epic close. Builds need about a third of it ("Verify empirically", "Capture gotchas"). The merge recipe and approval flow are irrelevant, because builds never push.
- **Make these integral, 946:** the "start with `flow`" line causes the flow read above. The `dispatch` description is coordinator-only.
- **Environment, 1,275:** relevant (the `rm` alias, secrets, hooks).
- **Suites, 1,178, and Elixir house rules, 603:** relevant only to the matching repo's builds. A skills, docket or dotfiles build doesn't need them.

About 3.5k chars (~750 openai tokens) does nothing for a typical build. That is small next to pi-subagents (24.6k) and the skill list (24.4k), and the file is shared with Claude Code coordinators through the CLAUDE.md symlink. So the recommendation is the one-line fix below, not a split file.

## 5. Proposed starting set

| Source | Today (chars) | Proposed | Proposed (chars) |
|---|---:|---|---:|
| Pi base prompt | 3,807 | unchanged; the jev, web and subagent rule lines follow whatever sk-52z.2 decides about their packages (pi-subagents line gone) | ~3,600 |
| AGENTS.md chain | 14,702 | keep both files; scope "start with `flow`" to coordinators and chats | ~14,700 |
| Skill list | 24,405 | `--no-skills`, plus `--skill` for each skill the brief's "Skills" section names (median about 5) and a per-repo default (skills repo: `writing-for-agents`) | ~2,000 |
| Tool schemas | 34,075 | drop pi-subagents (−23,813); jev-route, jev and lens tools per sk-52z.2 (keep `recall` while lens is loaded) | ≤10,300 |
| Brief | 9,314 | launch drops "Browser checks" and the "Design round" rule when the brief doesn't use them; replace "Read `hc --skill`" with the hc forms a build uses (`run --bg … --label`, `send`, `read`, `kill`) | ~8,000 |
| **Fixed prompt total** | **77,102** | | **~30,500** |

Expected effect on openai:

- **Fixed prompt:** 16.6k → ~6.6k tokens. Anthropic goes from 29.4k to ~11.6k.
- **Startup reads:** dropping the `hc --skill` (25.2k), `jev_find_skill` (5.2k) and `flow` (6.3k × 0.71) reads removes another ~34k chars, about 7.3k tokens, and a median of 2 turns.
- **Prompt at the first edit:** ~49k → ~31k tokens.

## 6. Loading the rest on demand

1. **Brief-named skills become listed skills.** In `skills/dispatch/scripts/launch.py`, the run command at line ~1336 (`['pi', '--model', model_name, prompt]`) gains:
   - `--no-skills`
   - `--skill ~/.agents/skills/<name>` for each skill named in the brief's "Skills" section, plus each repo default.

   Pi documents that "`--no-skills` disables discovered and configured skills. Explicit `--skill` paths still load" (`/usr/lib/pi-coding-agent/docs/cli.md`, Resources). Listed skills still load lazily: Pi adds only the name, description and path, and the model reads the file when it needs it (`docs/skills.md`, "Understand how skills load").
2. **One fallback line for unnamed skills,** in the brief's standing rules: "Need a skill the brief does not name? `grep -H '^description:' ~/.agents/skills/*/SKILL.md`, then read the one that fits." This costs nothing until it is used. It replaces both the 24k-char listing and `jev_find_skill`, whose scores are mock values today.
3. **Omarchy skills:** the coordinator names `omarchy` in the brief when a ticket touches `~/.config` or the desktop. That was 20 of 700 builds.
4. **hc:** the standing rules already spell out every hc form a build may use. Change rule 1 to: "Read `hc --skill` only if you must do something with terminals that these rules don't cover."
5. **Extensions:** use `-ne` and an explicit `-e` list per launch (house-guard plus whatever sk-52z.2 keeps), or package filters in settings. `docs/packages.md` supports `"skills": []` and `!pattern` filters on a package entry, and `docs/settings.md` supports `-path` and `!pattern` in resource arrays. Note that `-ne` also turns off Pi's built-in extensions (`builtin:mcp`, `codemode`, `tool-search`) and the Omarchy extension, which supplies the web tools, footer and backdrop. Each of these has to be added back explicitly if it is wanted.
6. **check.py:** to make the budget reflect real cost, count the rendered `<skill>` block, including `<location>`, rather than name plus description. This is a separate decision for the spec, and nothing here edits it.

## Risks

- **A build may miss a skill it needs** because the brief didn't name it. The coordinator's brief-filling is then load-bearing. Mitigations: per-repo defaults (writing-for-agents in skills, verify-form-engine in form-engine) and the grep fallback line.
- **hc misuse** if builds stop reading `hc --skill`, for example improvising `--force`. The standing rules already forbid it and give the accepted forms. Watch the guard refusals in the re-runs.
- **Prompt cache:** a different skill list per build changes the end of the system prompt. Pi orders the sections preamble → tools → rules → docs → project_context → skills, so the shared prefix up to the AGENTS.md chain should stay cacheable across builds. Today Haiku's first turn already reads 12,867 cached tokens from that shared prefix. The tool-schema order in the API call is unverified.
- **`-ne` turns off more than packages** (built-ins and the Omarchy extension), so a forgotten `-e` drops a tool silently. Prefer an explicit list kept in one place in `launch.py`, with a check that compares it against settings.
- **Editing `~/dev/AGENTS.md`** (to scope `flow`) changes Claude Code coordinators too, through the CLAUDE.md symlink. Scope the line; don't delete it.
- **The speed gain may be too small to measure** against run-to-run variance. Keep the re-run set fixed (sk-52z.1), and count fix rounds and the quality of review findings alongside time.

## Unknowns

1. **Why Anthropic counts 2.63 chars per token** against 4.64 on openai, for identical prompt characters (77.1k → 29.4k vs 16.6k tokens). Possibilities are Pi adding text on the Anthropic OAuth path, the tokenizer, or how tool schemas are serialized. Not checked: no tokenizer offline and no model calls allowed.
2. **Per-source token counts** are chars divided by a ratio calibrated on the whole prompt. JSON schemas and paths probably differ from prose. Only whole-prompt totals are ground truth.
3. **The actual speed effect** of a smaller cached prefix on each turn's latency. It needs the sk-52z.1 re-runs.
4. **Quality effect** of hiding unlisted skills: there is no A/B data.
5. **Does `pi -e <dir>`** load an npm package's directory under `~/.pi/agent/npm/node_modules/<pkg>` with its manifest, the same way a `packages` entry does? Docs say `-e` takes "an extension file or directory"; packages are a separate mechanism. Not tested.
6. **What a build needs from `hc --skill`**, and whether hc can print a subset. Not run, because hc was off-limits. From session logs, the output is ~23.8–25.2k chars with sections: Delegate a task; Talk, wait, and collect results; Run programs; Other machines and files; Status, recovery, and cleanup.
7. **What enables `grep`, `find` and `ls`.** They are not Pi defaults, and `defaultTools` is absent from the visible settings keys. A package may activate them. sk-52z.2 should confirm.
8. **Omarchy and superwhisper skills appear in both `~/.agents/skills` and `~/.pi/agent/skills`.** Pi lists the `~/.pi/agent/skills` copy. A collision warning on each start is likely ("Name collisions keep the first discovered skill and produce a warning", `docs/skills.md`) but was not observed.
9. **Session classification:** the 700 builds are sessions whose first message reads a `builds/*/brief*.md`. Relaunched or recovered builds are counted as separate sessions, which may double-count some tickets. The log window starts 2026-11-22, and 696 sessions fall after 12-12, which suggests sessions were pruned. Earlier configurations are not represented.
10. **Why Haiku builds skip skill reads** (32% vs 99%): role, model behaviour, or brief differences. Not investigated.

## Follow-ups for the coordinator to file (not filed here)

- `.agents/skills/beads` is tracked in this repo and listed in every skills build, while root AGENTS.md says "Never `bd`". It is a candidate for removal.
- The `check.py` always-on budget undercounts rendered cost by 1.67× and ignores sources outside this repo.
- Overlap with sk-52z.2: the keep or drop decision for each jev package and the Omarchy extension. This report supplies their prompt and schema costs and call counts.
