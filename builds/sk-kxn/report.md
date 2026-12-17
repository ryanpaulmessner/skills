# sk-kxn — fallback policy

## Changed

- `skills/dispatch/SKILL.md`: step 3 owns billing, automatic same-session Astra → Opus fallback, hold/Opus-limit exceptions, reset handling, and the three-fix-round Fable policy. Step 4 LIMITED and step 6 review returns link there. Includes tested `/model` → `/bifrost pin` keystrokes, footer verification, and accepted cache cost.
- `skills/dispatch/scripts/pi-wait`: LIMITED includes `provider=… model=…` when the visible footer exposes both. Exit 5 and the following error line remain unchanged. Missing/narrow/custom footer leaves bare LIMITED; the skill requires current-session inspection rather than guessing from launch metadata.
- `skills/dispatch/scripts/test_pi_wait.py`: Astra identity, switched Opus identity, missing-provider and prose cases, inherited by both window/pane test classes.
- `skills/implement/SKILL.md`: replaced conflicting Pi three-round-stop and model-tier guidance with pointers; non-Pi guidance retained.

No commits, pushes, merges, ticket creation/closure, real board asks, or live-pane input. The pre-existing untracked `.pi/` was not staged or edited by this work.

## Evidence

### TDD

Existing public seam: shell CLI against fake tmux, as directed by the brief.

RED: `python3 -m unittest discover -s skills/dispatch/scripts -p test_pi_wait.py -k limited_identifies` failed twice (window/pane): expected `LIMITED provider=openai-codex model=gpt-6-astra`, got bare `LIMITED`.

GREEN: focused pi-wait suite initially passed 27 tests after the implementation; expanded suite is included in the final 75-test gate below. The other three additions characterize the same parser slice's Opus/unknown/prose behavior.

### Model switching

Read installed Pi command/model/keybinding docs and footer implementation. Started only a scratch server (`tmux -L fp-test`) with an isolated agent directory under this build's evidence directory, dummy API keys, no session persistence and only Bifrost loaded. No inference request was sent.

Observed `/model anthropic/claude-opus-5-5` change the same session's footer to `(anthropic) claude-opus-5-5`; then Escape, C-u, literal `/bifrost pin`, 0.5-second delay, separate Enter produced `Bifrost pinned` and `Bifrost · pinned`. Immediate Enter initially left command text in the editor; the documented read/confirm step covers this. Evidence: `evidence/model-switch.txt`.

Stopped the probe process by PID 85792 and killed only the `fp-test` server by socket. Final check: `no server running on /private/tmp/tmux-504/fp-test`.

`pi --list-models fable` lists only:

```
anthropic  claude-fable-5
anthropic  claude-fable-5-1
```

**Coordinator action: resolve Fable 5.2's exact ID when available.** The policy leaves an explicit placeholder and reports an unavailable-model blocker rather than silently replacing Ryan's requested version. Evidence: `evidence/fable-models.txt`.

### Guidance checks

Baseline failure is documented in retro finding 3: three usage-limit cards on 11-10 all answered Switch to Opus, and two three-round review stalls answered use Fable 5.2. Chosen form: observable condition/action bullets plus one model-switch recipe. No fresh subagent/raw agent pressure rollouts were run (brief forbids subagents); these are historical baseline observations, not invented before/after reps.

Five typed Jev scenario checks on the new policy selected: same-session Opus (1.00 confidence), hold and ask (1.00), ask when Opus also limited (1.00), existing Opus/new Astra after reset (0.98), retain session/report missing Fable 5.2 rather than substitute (1.00). These are bounded policy-classification checks, not live coordinator behavior proof.

Static pointer check: single policy anchor, two dispatch pointers and two implement pointers resolve; the old unconditional whole-build cache-pin rule is absent.

## Copies and follow-up

Inside this repo, the only other live skill copies found were implement's Review between tickets and Model tier bullets; both now point to dispatch. Dispatch's former unconditional LIMITED-card rule and cache-pin sentence were replaced, not retained alongside the new policy.

Historical records left intact: `tickets/sk-tjc.md` records the old LIMITED notification acceptance requirement; `tickets/sk-k9j.md` records launch/pinning experiments; `tickets/sk-nd2.md` records an upstream billing-policy conflict. These are historical tickets, not current coordinator guidance. Research/draft mentions of Astra are not policy copies.

Separate implementation worth coordinator awareness: `pi/foreman-wait/README.md` and `pi/foreman-wait/index.ts` describe/implement automatic usage-limit attention notices. This is not a duplicate model policy and was not changed; if enabled, it may still emit a transient usage-limit notice before coordinator fallback. Its enablement and board behavior need a separate follow-up if the goal extends to suppressing those notices too.

Outside this repo (coordinator removes/replaces; not touched):

- `/Users/ryanmessner/dev/foreman/handoffs/foreman-board.md`, billing facts block.
- `/Users/ryanmessner/.claude/projects/-Users-ryanmessner-dev-work/memory/feedback-pi-astra-only.md`.
- `/Users/ryanmessner/dev/work/.claude/skills/slice-loop`.

Point those to dispatch's `#billing-and-fallback`; do not copy its rules again.

## Review

Sequential self-review against `25637f8c1a35d82397b21e22af1f874060f3784c`, including the requested uncommitted work (HEAD equals base). Details: `review.md`.

- **Standards:** no Critical/Important findings; none left open or fixed during review.
- **Spec:** no Critical/Important findings; Fable 5.2 catalog dependency explicitly disclosed as allowed by the brief.
- **Risk:** extra stdout fields retain status/error contracts and bare fallback. No exact-line automated consumer found in this repo. External consumers were not audited; compare exit 5 or the first token, not the whole LIMITED line.

Not verified: real provider quota/billing or an inference continuation (no paid request needed for command probe); live coordinator adherence beyond the static/scenario checks; external files/consumers. No unrelated production changes made to address test-environment issues.

## Final gates

Use a canonical scratch directory plus a Git ceiling: the default macOS TMPDIR produced nine assertion failures from `/var` versus `/private/var` path spelling in pi-window/ready-repos tests. Scratch under the build directory alone then made the non-git test discover the enclosing repo; the Git ceiling isolates it. One subsequent run hit the existing timing-sensitive IDLE test (`PiPaneWaitTest.test_screen_unchanged_for_the_idle_limit_exits_idle_with_last_lines`, bare IDLE before fixture text). Full rerun passed without code changes.

```sh
export TMPDIR=/Users/ryanmessner/dev/utils/skills/builds/sk-kxn/evidence/scratch
export GIT_CEILING_DIRECTORIES="$TMPDIR"
python3 -m unittest discover -s skills/dispatch/scripts
```

```
Ran 75 tests in 64.308s
OK
```

`/opt/homebrew/bin/python3 scripts/check.py`:

```
67 skills, always-on ~2499/2500 tokens, 0 errors
```

`git diff --check`: clean. Saved outputs: `evidence/tests.txt`, `evidence/check.txt`.
