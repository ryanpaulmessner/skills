---
id: sk-hsb
title: "Switch the Pi build model in one place"
type: feature
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR #163 merged; launch.py model show/set sets the host default for new builds (untracked state file, falls back to brief-template line 1); launch.py model show prints Default: google-ai-ultra/gemini-4-neon in the main checkout."
---

## For you
One place to change which model Pi builds use, so a usage limit means one command, not hand edits. New builds start on the chosen model, and you can see which model each running build is on.

## Why now
Raised in owner chat on 2026-12-17. All 114 recorded skills builds ran on openai-codex/gpt-6.3-astra. That default is hard-coded on the first line of skills/dispatch/brief-template.md. You wanted a different model (neon), but Pi on this host does not list it.

## Touches
- The build-model default: a single setting the dispatch launch reads, instead of the brief template's first line.
- A small command to show and set it. It checks the model against `pi --list-models` and refuses a name Pi does not offer.
- skills/dispatch/models.md: limit switching points at the command. Moving a running build stays the existing same-session switch.

## Leaves alone
Per-build `--model` pins, the complex-slice Opus rule, the stuck-review Fable rule.

## How to check
With fakes: set the default to a listed model; the next launch pins it and the loop records it. Setting an unlisted model is refused with the available names. Showing it prints the current default and each live build's model.

## Risk or cost
Small. Launch already pins `--model`; this moves where the name comes from.

## Visual change
No
