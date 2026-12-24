# sk-i4k.5 report: SkillOpt source audit and install

Status: **complete**. The audit passed, SkillOpt is installed outside the repo, and the audit section is committed.

Commit: `58536b50ce59ce049ce7d5da89f1595421b707b3` on `docs/sk-i4k.5-skillopt-audit` (`docs(sk-i4k.5): record SkillOpt source audit at pin 1bbd797`). One file: `research/skillopt.md`, +24 lines. Not pushed.

## What changed

- Installed SkillOpt from source at the pin into `~/.local/share/skillopt/venv` (outside the repo). Python 3.12.16, `uv venv` + `uv pip install` from a scratch clone at `1bbd79713ced71f8e1e82a8ece8b55f57f7dcfdc`. The scratch clone is at `/tmp/skillopt-audit.ofev/src`.
- Audit record: `builds/sk-i4k.5/run-record/audit.json` (outside the repo).
- Dated audit section appended to `research/skillopt.md` (commit above).
- No other repo files changed. The untracked `.pi/` was already there.

## Evidence

Import check (the Done-when command):

```
$ ~/.local/share/skillopt/venv/bin/python -c "import skillopt, sys; print(skillopt.__file__)"
~/.local/share/skillopt/venv/lib/python3.12/site-packages/skillopt/__init__.py
skillopt.__version__ == 0.2.0
```

Installed package vs pinned source: identical `skillopt/` tree, except two non-Python data files the wheel does not package (`envs/alfworld/vendor/config_tw.yaml`, `envs/_template/config_template.yaml`). The house shape does not use them.

Audit results at the pin (full citations in `run-record/audit.json` and `research/skillopt.md`):

| Assumption | Result | Evidence |
|---|---|---|
| Gate is strict `>`, ties reject | pass | `skillopt/evaluation/gate.py:205`; reject at `:223` |
| Slow update off by config | pass | `optimizer.use_slow_update`; `trainer.py:1833`; block `:1832-2211`. Base default true (`configs/_base_/default.yaml:99`) |
| Meta update off by config | pass | `optimizer.use_meta_skill`; `trainer.py:2214`. Base default true (`default.yaml:105`) |
| One epoch | pass | `train.num_epochs`; `trainer.py:930` |
| One batch of four | pass | `train.batch_size`, `train.train_size`; steps `ceil(4/(4*1))=1` at `trainer.py:953` |
| Failure-only reflection | pass, **with caveat** | `reflect.py:594`; flag read from the adapter, `envs/base.py:263`. Not from YAML (see caveat 1) |
| One worker | pass | `gradient.analyst_workers`; merge `trainer.py:1425`, reflection `envs/base.py:262` |
| One patch | pass | `optimizer.learning_rate`=1, `lr_scheduler: constant`, `lr_control_mode: fixed`; `trainer.py:977-978`, `:935`, clip `:1476`; adapter `envs/base.py:265` |
| Gate on | pass | `evaluation.use_gate`; `trainer.py:1116`. Off = force-accept, `trainer.py:1672-1690` |
| Gate metric soft | pass | `evaluation.gate_metric`; `trainer.py:1117` (default hard) |

Config keys for the house shape: `train.num_epochs=1`, `train.batch_size=4`, `train.train_size=4`, `train.accumulation=1`, `gradient.merge_batch_size=2`, `gradient.analyst_workers=1`, `optimizer.learning_rate=1`, `optimizer.min_learning_rate=1`, `optimizer.lr_scheduler=constant`, `optimizer.lr_control_mode=fixed`, `optimizer.use_slow_update=false`, `optimizer.use_meta_skill=false`, `evaluation.use_gate=true`, `evaluation.gate_metric=soft`, `evaluation.sel_env_num=0`, `evaluation.test_env_num=0`, `evaluation.eval_test=true`. The adapter (not YAML) must set `failure_only=True`, `analyst_workers=1`, `edit_budget=1`.

**Caveats** (the audit passes, but a naive config would misbehave):

1. `gradient.failure_only` is inert. `config.py:154` maps it into cfg, but no trainer code reads it. Reflection reads the adapter attribute (`envs/base.py:263`).
2. Two worker settings and two edit budgets. Set both the YAML and adapter values.
3. Base defaults are large (`num_epochs: 4`, `batch_size: 40`, `analyst_workers: 16`, `learning_rate: 4`, `lr_scheduler: cosine`, slow and meta on). Override every one.

## Gates

At HEAD `58536b5` (closeout run after the commit):

```
python3 scripts/check.py
  -> 68 skills, always-on ~2469/2500 tokens, 0 errors (exit 0)
nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts
  -> Ran 698 tests — OK
uv run --python 3.9 --no-project python -m unittest discover -s skills/dispatch/scripts
  -> Ran 698 tests — OK (earlier, run as the Python 3.9 interpreter directly, 400.9 s; the uv run wrapper exceeded my 900 s shell limit)
```

Closeout record (`closeout.py gate sk-i4k.5`, literal brief commands, passing HEAD `58536b5`):

```
check_gate sk-i4k.5: ok
gates docs/sk-i4k.5-skillopt-audit: ok
```

## Blocked (resolved)

The first attempt to append the audit section with `cat >>` in a `cd`-compound command was refused by the shell guard:

```
cd ~/dev/utils/i4k5-audit && cat >> research/skillopt.md <<'EOF'
...
EOF
→ BLOCKED: Owner action or unclear target: ask the owner through a docket question.
```

Resolved per coordinator instruction (t2j7): the guard cannot tell where a heredoc in a `cd`-compound command writes, so it refused. The section was appended with the edit tool after reading the file's end, then committed as `58536b5`. The file was not otherwise touched.

## Review notes

Scope: the diff against `2369424` is one file, `research/skillopt.md` (+24 lines).

- **Standards:** the appended section follows the file's existing style: dated heading, file:line citations, bulleted findings. No edits to the existing content.
- **Spec:** all brief audit assumptions hold (table above). Install done per decision 10. The audit section is recorded in `research/skillopt.md` and `run-record/audit.json`.
- **Risk:** no persistence, wire-format, public-API, concurrency, or shared-config change. The risk is the config trap in caveats 1-3: a house config that sets only YAML silently gets a different reflection shape. Carry this into the sk-i4k.4 runner.
- **Fixed:** the blocked append (resolved as above). **Open:** none.
- Review ran in this session, no subagents.

## Unverified

- Nothing was run: no SkillOpt execution and no model calls (the brief forbids them).
- The house adapter's own `failure_only`, worker, and edit-budget wiring is sk-i4k.4's job. This audit checks only the pinned SkillOpt.

## Remaining work

None for this brief.

## Try it

Not user-facing. No preview unit, walkthrough, or browser checks apply.
