from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest

from check_factory import parse_yaml_mapping

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_factory.py"

VALID_FACTORY = textwrap.dedent("""\
    schemaVersion: "0.2.0"
    name: demo
    repositories:
      - owner: acme
        name: app
    workerDefaults: {}
    blueprint:
      worker: coordinator
      start:
        to: select
      stages:
        select:
          worker: coordinator
          prompt: Pick work.
          gates:
            go:
              prompt: Confirm Go.
              outputs: go
              x-approval: go
          to: build
        build:
          worker: builder
          prompt: Build work.
          gates:
            design-question:
              prompt: Pick a design.
              outputs: picked or revise
              x-approval: design
            approve:
              prompt: Approve the PR.
              outputs: approved or changed
              x-approval: pull-approve
          to: end
""")

COORDINATOR_MD = textwrap.dedent("""\
    ---
    workerRole: foreman
    harness:
      type: claude-code
    ---
    Coordinate builds.
""")

BUILDER_MD = textwrap.dedent("""\
    ---
    workerRole: implement
    harness:
      type: agy
      model: gemini-4-carbon-medium
    ---
    Implement builds.
""")


class CheckFactoryCliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), *args],
            capture_output=True,
            text=True,
        )

    def make_factory(self, manifest=VALID_FACTORY, workers=None):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        (root / "factory.yaml").write_text(manifest, encoding="utf-8")
        if workers is None:
            workers = {"coordinator": COORDINATOR_MD, "builder": BUILDER_MD}
        for name, content in workers.items():
            wdir = root / "workers" / name
            wdir.mkdir(parents=True)
            (wdir / "worker.md").write_text(content, encoding="utf-8")
        return root

    def test_real_factory_passes(self):
        result = self.run_cli(str(ROOT / "factory"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)
        self.assertIn("11 stages", result.stdout)
        self.assertIn("9 workers", result.stdout)

    def test_research_edges_require_exact_ticket_label(self):
        manifest = (ROOT / 'factory' / 'factory.yaml').read_text(encoding='utf-8')
        workers = {p.parent.name: p.read_text(encoding='utf-8')
                   for p in (ROOT / 'factory' / 'workers').glob('*/worker.md')}
        for target in ('close-out', 'prepare'):
            match = re.search(rf'(?m)^(        - stage: {target}\n          when: [^\n]+\n)'
                              r'          x-house:\n            ticketLabel: wayfinder:research\n', manifest)
            self.assertIsNotNone(match, target)
            guarded, header = match[0], match[1]
            for condition in ('', '          x-house: wayfinder:research\n',
                              '          x-house:\n            ticketLabel: code\n'):
                with self.subTest(target=target, condition=condition):
                    broken = manifest.replace(guarded, header + condition)
                    self.assertNotEqual(broken, manifest)
                    result = self.run_cli(str(self.make_factory(broken, workers)))
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn(f"edge 'review' -> '{target}' requires x-house.ticketLabel: wayfinder:research",
                                  result.stdout)

    def test_every_row_entering_writing_pr_starts_the_pr_writer(self):
        manifest = parse_yaml_mapping((ROOT / "factory" / "factory.yaml").read_text(encoding="utf-8"))
        entries = [row for row in manifest["x-runner"]["rows"] if row["to"] == "writing_pr"]
        self.assertTrue(entries, "no rows enter writing_pr")
        for row in entries:
            with self.subTest(source=row["from"], event=row["event"]):
                self.assertIn("start_pr_writer", row["effects"])

    def test_design_review_files_an_open_question_before_retiring(self):
        manifest = parse_yaml_mapping((ROOT / 'factory' / 'factory.yaml').read_text(encoding='utf-8'))
        rows = manifest['x-runner']['rows']
        state = "design_review"
        for event, effects in (
            ("verdict_pass", ["start_design_question_writer"]),
            ("design_question_written", ["file_design_question"]),
            ("design_question_open", ["retire_design_round"]),
        ):
            row, = (r for r in rows if r["from"] == state and r["event"] == event)
            self.assertEqual(row["effects"], effects, event)
            state = row["to"]
        self.assertEqual(state, "design_pick")

    def test_held_owner_stop_has_a_guarded_resume_row(self):
        manifest = parse_yaml_mapping((ROOT / 'factory' / 'factory.yaml').read_text(encoding='utf-8'))
        rows = manifest['x-runner']['rows']
        self.assertEqual([row for row in rows if row['event'] == 'owner_resume'], [
            {'from': 'held', 'event': 'owner_resume', 'source': 'owner', 'guard': 'matching_owner_stop',
             'to': 'return_to', 'effects': ['instruct_resume', 'log_recovery']},
        ])
        self.assertEqual([row for row in rows if row['event'] == 'owner_hold'][0]['effects'],
                         ['log_hold', 'instruct_stop'])
        held_events = {event for row in rows
                       if row['from'] in ('held', '*') or isinstance(row['from'], list) and 'held' in row['from']
                       for event in (row['event'] if isinstance(row['event'], list) else [row['event']])}
        self.assertTrue({'ordinary', 'stop'}.isdisjoint(held_events))

    def test_runner_worker_requires_explicit_launch_fields(self):
        manifest = VALID_FACTORY + self.MERGE_TYPES + '  runnerWorkers:\n    - reviewer\n'
        for field, lines in (
            ('harness', ''),
            ('harness.model', 'harness:\n  type: pi\n  reasoningLevel: high\n'),
            ('harness.reasoningLevel', 'harness:\n  type: pi\n  model: anthropic/claude-opus-5-5\n'),
        ):
            with self.subTest(field=field):
                root = self.make_factory(manifest=manifest, workers={
                    'coordinator': COORDINATOR_MD, 'builder': BUILDER_MD,
                    'reviewer': f'---\nworkerRole: review\n{lines}x-house:\n  timeoutSeconds: 900\n---\nReview.\n',
                })
                result = self.run_cli(str(root))
                self.assertIn(f'workers/reviewer/worker.md: {field} is required', result.stdout)
                self.assertEqual(result.returncode, 1)

    RUNNER = textwrap.dedent("""\
        x-runner:
          initial: waiting
          stages:
            select: []
            build:
              - building
          end_states:
            - done
            - abandoned
          interrupts:
            asked: return_to
            held: return_to
          rows:
            - from: waiting
              event: go_ready
              source: world
              via: select
              guard: go_ready
              to: building
              effects: []
            - from: building
              event: retired
              source: runner
              guard: clear
              to: done
              effects: []
    """)

    def runner_result(self, runner, manifest=VALID_FACTORY):
        return self.run_cli(str(self.make_factory(manifest=manifest + runner)))

    def test_runner_rejects_pr_writing_without_starting_the_writer(self):
        runner = self.RUNNER.replace("building", "writing_pr")
        result = self.runner_result(runner)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("row 1 (go_ready): entering 'writing_pr' requires 'start_pr_writer'", result.stdout)

    def test_runner_row_names_state_with_no_stage(self):
        result = self.runner_result(self.RUNNER.replace("- building", "- other"))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("state 'building' has no stage", result.stdout)

    def test_runner_names_state_held_by_two_stages(self):
        result = self.runner_result(self.RUNNER.replace("select: []", "select:\n      - building"))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("state 'building' is held by both 'select' and 'build'", result.stdout)

    def test_runner_names_interrupt_declared_as_stage_state(self):
        for state in ("asked", "held"):
            with self.subTest(state=state):
                result = self.runner_result(self.RUNNER.replace("- building", f"- building\n      - {state}"))
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(f"interrupt '{state}' cannot belong to stage 'build'", result.stdout)

    def test_runner_names_cross_stage_row_without_edge(self):
        runner = self.RUNNER.replace("event: retired", "event: sent_back").replace("to: done", "to: selected")
        runner = runner.replace("select: []", "select:\n      - selected")
        result = self.runner_result(runner)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("row 2 (sent_back): no blueprint edge 'build' -> 'select'", result.stdout)

    def test_runner_names_blueprint_edge_without_row(self):
        manifest = VALID_FACTORY.replace("to: build", "to:\n        - stage: build\n          when: started\n"
                                         "        - stage: end\n          when: skipped")
        result = self.runner_result(self.RUNNER, manifest)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("blueprint edge 'select' -> 'end' has no runner row", result.stdout)

    def test_runner_does_not_count_internal_row_for_self_edge(self):
        manifest = VALID_FACTORY.replace("to: end", "to:\n        - stage: end\n          when: done\n"
                                       "        - stage: build\n          when: retry")
        retry = textwrap.indent(textwrap.dedent("""\
            - from: building
              event: retry
              source: world
              to: building
              effects: []
        """), "    ")
        result = self.runner_result(self.RUNNER + retry, manifest)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("blueprint edge 'build' -> 'build' has no runner row", result.stdout)
        self.assertEqual(self.runner_result(self.RUNNER + retry + "      reenter: true\n", manifest).returncode, 0)

    def test_runner_abandon_uses_house_extension_without_covering_close_edge(self):
        house = self.MERGE_TYPES + '  abandon:\n    from: "*"\n    to: end\n'
        manifest = VALID_FACTORY + house
        abandon = textwrap.indent(textwrap.dedent("""\
            - from: "*"
              event: abandoned
              source: owner
              to: abandoned
              effects: []
        """), "    ")
        runner = self.RUNNER + abandon
        result = self.runner_result(runner, manifest)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.runner_result(runner.replace("to: done", "to: building"), manifest)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("blueprint edge 'build' -> 'end' has no runner row", result.stdout)
        self.assertEqual(self.runner_result(runner, VALID_FACTORY).returncode, 1)

    def test_recovery_resume_requires_return_to(self):
        resume = textwrap.indent(textwrap.dedent("""\
            - from: held
              event: recovery_resume
              source: agent
              guard: return_to_or_edge
              to: target
              effects: []
        """), "    ")
        for destination in ("target", "building", "held"):
            with self.subTest(destination=destination):
                result = self.runner_result(self.RUNNER + resume.replace("to: target", f"to: {destination}"))
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("(recovery_resume): destination must be 'return_to'", result.stdout)

    def test_runner_names_row_missing_clear_guard(self):
        result = self.runner_result(self.RUNNER.replace("\n      guard: clear", ""))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("row 2 (retired): runner events require the 'clear' guard", result.stdout)

    def test_missing_approval_kind_fails_by_name(self):
        broken = VALID_FACTORY.replace(textwrap.indent(textwrap.dedent("""\
            design-question:
              prompt: Pick a design.
              outputs: picked or revise
              x-approval: design
        """), "        "), "")
        root = self.make_factory(manifest=broken)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("approval kind 'design' must map to exactly one gate, found 0", result.stdout)

    def test_two_gates_for_one_kind_fails_by_name(self):
        broken = VALID_FACTORY.replace(
            "          x-approval: go\n",
            "          x-approval: go\n        go-again:\n          prompt: Confirm again.\n          outputs: go\n          x-approval: go\n",
        )
        root = self.make_factory(manifest=broken)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("approval kind 'go' must map to exactly one gate, found 2", result.stdout)
        self.assertIn("select.gates.go", result.stdout)

    def test_nested_gate_also_counts_toward_kind(self):
        nested = textwrap.indent(textwrap.dedent("""\
            stages:
              nested:
                worker: builder
                prompt: Build nested work.
                gates:
                  go-again:
                    prompt: Confirm again.
                    outputs: go
                    x-approval: go
                to: end
        """), "      ")
        root = self.make_factory(manifest=VALID_FACTORY + nested)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("approval kind 'go' must map to exactly one gate, found 2", result.stdout)
        self.assertIn("build.stages.nested.gates.go-again", result.stdout)

    def test_gate_with_unknown_kind_fails(self):
        broken = VALID_FACTORY.replace("x-approval: pull-approve", "x-approval: merge")
        root = self.make_factory(manifest=broken)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("build.gates.approve", result.stdout)
        self.assertIn("unknown approval kind 'merge'", result.stdout)
        self.assertIn("approval kind 'pull-approve' must map to exactly one gate, found 0", result.stdout)

    def test_scorer_with_unknown_source_fails(self):
        root = self.make_factory(manifest=VALID_FACTORY + textwrap.dedent('''\
            x-house:
              scorers:
                minutes_to_publish:
                  description: Build-to-publish time.
                  source: imaginary_clock
        '''))
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('scorers.minutes_to_publish.source', result.stdout)
        self.assertIn("unknown source 'imaginary_clock'", result.stdout)

    def test_unreachable_stage_fails(self):
        orphan = textwrap.indent(textwrap.dedent("""\
            orphan:
              worker: coordinator
              prompt: Never reached.
              to: end
        """), "    ")
        root = self.make_factory(manifest=VALID_FACTORY + orphan)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL", result.stdout)
        self.assertIn("orphan", result.stdout)
        self.assertIn("unreachable", result.stdout.lower())

    def test_missing_worker_fails(self):
        broken = VALID_FACTORY.replace("worker: builder", "worker: ghost")
        root = self.make_factory(manifest=broken)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL", result.stdout)
        self.assertIn("ghost", result.stdout)
        self.assertIn("worker", result.stdout.lower())

    def test_unknown_key_without_x_prefix_fails(self):
        broken = VALID_FACTORY + "customRule: true\n"
        root = self.make_factory(manifest=broken)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL", result.stdout)
        self.assertIn("customRule", result.stdout)
        self.assertIn("x-", result.stdout)

    def test_unknown_key_in_stage_and_worker_fails(self):
        bad_stage = VALID_FACTORY.replace("prompt: Pick work.", "prompt: Pick work.\n      bogusKey: nope")
        bad_worker = COORDINATOR_MD.replace("workerRole: foreman", "workerRole: foreman\nnotAllowed: 1")
        root = self.make_factory(
            manifest=bad_stage,
            workers={"coordinator": bad_worker, "builder": BUILDER_MD},
        )
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("bogusKey", result.stdout)
        self.assertIn("notAllowed", result.stdout)

    MERGE_TYPES = textwrap.dedent("""\
        x-house:
          merge-types:
            protectedPaths:
              - agents/claude-hooks/
              - pi/house-guard/
              - factory/
              - .factory/
            types:
              production:
                owner_approve: true
                review: true
                gate: full
              personal:
                owner_approve: false
                review: true
                gate: full
    """)

    def merge_types_result(self, table):
        return self.run_cli(str(self.make_factory(manifest=VALID_FACTORY + table)))

    def test_merge_types_table_passes(self):
        result = self.merge_types_result(self.MERGE_TYPES)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_real_factory_has_merge_types(self):
        text = (ROOT / "factory" / "factory.yaml").read_text(encoding="utf-8")
        for name in ("production", "personal", "prototyping"):
            self.assertIn(f"      {name}:\n", text)

    def test_house_without_merge_types_fails(self):
        result = self.merge_types_result("x-house:\n  stageEvents:\n    - hold\n")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("merge-types", result.stdout)

    def test_type_missing_a_field_fails(self):
        for field in ("owner_approve", "review", "gate"):
            with self.subTest(field=field):
                table = "\n".join(
                    line for line in self.MERGE_TYPES.splitlines()
                    if not line.strip().startswith(field + ":")
                ) + "\n"
                result = self.merge_types_result(table)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(field, result.stdout)

    def test_bad_field_values_fail(self):
        result = self.merge_types_result(self.MERGE_TYPES.replace("gate: full", "gate: nope", 1))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("gate", result.stdout)
        result = self.merge_types_result(self.MERGE_TYPES.replace("review: true", "review: maybe", 1))
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_missing_production_type_fails(self):
        result = self.merge_types_result(self.MERGE_TYPES.replace("  production:", "  other:"))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("production", result.stdout)

    def test_production_must_need_owner_approve(self):
        result = self.merge_types_result(self.MERGE_TYPES.replace("owner_approve: true", "owner_approve: false"))
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_factory_must_be_protected(self):
        for path in ("factory/", ".factory/", "agents/claude-hooks/", "pi/house-guard/"):
            with self.subTest(path=path):
                result = self.merge_types_result(self.MERGE_TYPES.replace(f"      - {path}\n", ""))
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(path, result.stdout)

    def test_unknown_type_key_fails(self):
        result = self.merge_types_result(self.MERGE_TYPES.replace("gate: full", "gate: full\n        extra: 1", 1))
        self.assertEqual(result.returncode, 1, result.stdout)

    def test_x_prefixed_extension_keys_pass(self):
        extended = VALID_FACTORY + "x-extra:\n  note: allowed\n"
        ext_worker = BUILDER_MD.replace("workerRole: implement", "workerRole: implement\nx-note: ok")
        root = self.make_factory(
            manifest=extended,
            workers={"coordinator": COORDINATOR_MD, "builder": ext_worker},
        )
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 errors", result.stdout)

    def test_stage_cannot_reach_end_fails(self):
        broken = VALID_FACTORY.replace("to: end", "to: select")
        root = self.make_factory(manifest=broken)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("cannot reach 'end'", result.stdout)

    def test_missing_foreman_fails(self):
        not_foreman = COORDINATOR_MD.replace("workerRole: foreman", "workerRole: custom")
        root = self.make_factory(workers={"coordinator": not_foreman, "builder": BUILDER_MD})
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("foreman", result.stdout)

    def test_duplicate_yaml_key_fails(self):
        broken = VALID_FACTORY + "name: duplicate\n"
        root = self.make_factory(manifest=broken)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("duplicate key", result.stdout)

    def test_missing_required_keys_fail(self):
        broken = VALID_FACTORY.replace('schemaVersion: "0.2.0"\n', "")
        root = self.make_factory(manifest=broken)
        result = self.run_cli(str(root))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("schemaVersion", result.stdout)

    def test_default_cli_argument_checks_repo_factory(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("11 stages, 9 workers, 0 errors", result.stdout)

    def test_yaml_parser_matches_pyyaml_when_available(self):
        try:
            import yaml
        except ImportError:
            return
        import runpy
        mod = runpy.run_path(str(SCRIPT))
        f_text = (ROOT / "factory" / "factory.yaml").read_text(encoding="utf-8")
        self.assertEqual(mod["parse_yaml_mapping"](f_text), yaml.safe_load(f_text))
        for worker in sorted((ROOT / "factory" / "workers").glob("*/worker.md")):
            text = worker.read_text(encoding="utf-8")
            fm_block = text.split("---\n", 2)[1]
            self.assertEqual(mod["parse_frontmatter"](text), yaml.safe_load(fm_block))
