import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('recheck.py')


class RecheckTest(unittest.TestCase):
    def make_env(self, *, go_state_payload, go_state_code=0, ready_rows=(),
                 coordinator_routes=None, hc_exit=0):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        repo = root / 'repo'
        repo.mkdir()
        bin_dir = root / 'bin'
        bin_dir.mkdir()
        state_dir = root / 'state'
        sends_log = root / 'sends.jsonl'

        routes = (coordinator_routes if coordinator_routes is not None
                  else {str(repo.resolve()): {'source': 'own', 'address': 't99'}})

        go_state = root / 'fake_go_state.py'
        go_state.write_text(
            f'#!{sys.executable}\n'
            'import json, sys\n'
            f'payload = {go_state_payload!r}\n'
            f'code = {go_state_code!r}\n'
            'if isinstance(payload, str):\n'
            '    print(payload, file=sys.stderr)\n'
            'else:\n'
            '    print(json.dumps(payload))\n'
            'sys.exit(code)\n'
        )
        go_state.chmod(0o755)

        docket = bin_dir / 'docket'
        docket.write_text(
            f'#!{sys.executable}\n'
            'import json, sys\n'
            'args = sys.argv[1:]\n'
            'if args == ["coordinator", "--json"]:\n'
            f'    print(json.dumps({routes!r}))\n'
            'elif args == ["ready", "--go", "--json"]:\n'
            f'    print(json.dumps({list(ready_rows)!r}))\n'
            'else:\n'
            '    print(f"unexpected docket args: {args}", file=sys.stderr)\n'
            '    sys.exit(2)\n'
        )
        docket.chmod(0o755)

        hc = bin_dir / 'hc'
        hc.write_text(
            f'#!{sys.executable}\n'
            'import json, sys\n'
            'args = sys.argv[1:]\n'
            'if args[:1] == ["send"]:\n'
            f'    with open({str(sends_log)!r}, "a") as fh:\n'
            '        fh.write(json.dumps({"target": args[1], "text": args[2], "args": args}) + "\\n")\n'
            f'    sys.exit({hc_exit!r})\n'
            'print(f"unexpected hc args: {args}", file=sys.stderr)\n'
            'sys.exit(2)\n'
        )
        hc.chmod(0o755)

        env = os.environ.copy()
        env['PATH'] = f'{bin_dir}:{env.get("PATH", "")}'
        env['XDG_STATE_HOME'] = str(state_dir)
        return root, repo, go_state, state_dir, sends_log, env

    def read_sends(self, sends_log):
        if not sends_log.exists():
            return []
        return [json.loads(line) for line in sends_log.read_text().splitlines() if line.strip()]

    def test_expired_limit_hold_wakes_coordinator_once(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={
                'board': 'work',
                'ready_to_resume': [{'id': 'sk-81o', 'model': 'openai-codex/gpt-6.3-astra', 'reason': 'limit:openai-codex/gpt-6.3-astra'}],
                'stale_holds': [{'id': 'sk-81o', 'reason': 'limit:openai-codex/gpt-6.3-astra', 'age_minutes': 5, 'limit_cleared': True, 'model': 'openai-codex/gpt-6.3-astra'}],
            },
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck')],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        sends = self.read_sends(sends_log)
        self.assertEqual(len(sends), 1)
        self.assertEqual(sends[0]['target'], 't99')
        self.assertEqual(sends[0]['text'], '[dispatch] recheck: ready_to_resume sk-81o')

    def test_active_limit_hold_sends_nothing(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={
                'board': 'empty',
                'limit_holds': [{'id': 'sk-81o', 'model': 'openai-codex/gpt-6.3-astra',
                                 'reason': 'limit:openai-codex/gpt-6.3-astra',
                                 'until': '2099-01-01T00:00:00+00:00'}],
                'stale_holds': [],
            },
            go_state_code=4,
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck')],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.read_sends(sends_log), [])

    def test_repeat_run_does_not_reannounce_same_state(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={
                'board': 'work',
                'ready_to_resume': [{'id': 'sk-81o', 'model': 'openai-codex/gpt-6.3-astra', 'reason': 'limit:openai-codex/gpt-6.3-astra'}],
                'stale_holds': [{'id': 'sk-81o', 'reason': 'limit:openai-codex/gpt-6.3-astra', 'age_minutes': 5, 'limit_cleared': True}],
            },
        )
        cmd = [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
               '--state-dir', str(state_dir / 'recheck')]
        first = subprocess.run(cmd, capture_output=True, text=True, env=env)
        second = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(len(self.read_sends(sends_log)), 1)

    def test_reannounces_after_state_clears(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={
                'board': 'work',
                'ready_to_resume': [{'id': 'sk-81o', 'model': 'openai-codex/gpt-6.3-astra', 'reason': 'limit:openai-codex/gpt-6.3-astra'}],
                'stale_holds': [],
            },
        )
        cmd = [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
               '--state-dir', str(state_dir / 'recheck')]
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        # Clear state
        go_state.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'print(json.dumps({"board": "empty", "stale_holds": []}))\nsys.exit(4)\n'
        )
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        # Reappear
        go_state.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'print(json.dumps({"board": "work", "ready_to_resume": [{"id": "sk-81o"}], "stale_holds": []}))\nsys.exit(0)\n'
        )
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        self.assertEqual(len(self.read_sends(sends_log)), 2)

    def test_stale_hold_and_unclaimed_produce_one_combined_line(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={
                'board': 'work',
                'ready_to_resume': [{'id': 'sk-81o', 'model': 'openai-codex/gpt-6.3-astra'}],
                'stale_holds': [
                    {'id': 'sk-81o', 'reason': 'limit:openai-codex/gpt-6.3-astra', 'age_minutes': 5, 'limit_cleared': True},
                    {'id': 'sk-st1', 'reason': 'rescope', 'age_minutes': 90},
                ],
            },
            ready_rows=[
                {'id': 'sk-81o', 'pickup': 'held'},
                {'id': 'sk-st1', 'pickup': 'held'},
                {'id': 'sk-x', 'pickup': 'unclaimed'},
                {'id': 'sk-b', 'pickup': 'building'},
            ],
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck')],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        sends = self.read_sends(sends_log)
        self.assertEqual(len(sends), 1)
        self.assertEqual(sends[0]['text'], '[dispatch] recheck: ready_to_resume sk-81o; stale_holds sk-st1; unclaimed sk-x')

    def test_unclaimed_only_wakes_once(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={'board': 'work', 'stale_holds': []},
            ready_rows=[{'id': 'sk-rel', 'pickup': 'unclaimed'}],
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck')],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        sends = self.read_sends(sends_log)
        self.assertEqual(len(sends), 1)
        self.assertEqual(sends[0]['text'], '[dispatch] recheck: unclaimed sk-rel')

    def test_shrinking_ready_set_does_not_rewake_and_resets_resolved_item(self):
        root, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={'board': 'work', 'stale_holds': []},
            ready_rows=[
                {'id': 'sk-a', 'pickup': 'unclaimed'},
                {'id': 'sk-b', 'pickup': 'unclaimed'},
            ],
        )
        cmd = [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
               '--state-dir', str(state_dir / 'recheck')]
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        self.assertEqual(len(self.read_sends(sends_log)), 1)

        # sk-b claimed, sk-a still unclaimed -> no new wake
        docket = root / 'bin' / 'docket'
        docket.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'if sys.argv[1:] == ["coordinator", "--json"]:\n'
            f'    print(json.dumps({{str({str(repo.resolve())!r}): {{"source": "own", "address": "t99"}}}}))\n'
            'elif sys.argv[1:] == ["ready", "--go", "--json"]:\n'
            '    print(json.dumps([{"id": "sk-a", "pickup": "unclaimed"}, {"id": "sk-b", "pickup": "building"}]))\n'
        )
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        self.assertEqual(len(self.read_sends(sends_log)), 1)

        # sk-b becomes unclaimed again -> wakes once
        docket.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'if sys.argv[1:] == ["coordinator", "--json"]:\n'
            f'    print(json.dumps({{str({str(repo.resolve())!r}): {{"source": "own", "address": "t99"}}}}))\n'
            'elif sys.argv[1:] == ["ready", "--go", "--json"]:\n'
            '    print(json.dumps([{"id": "sk-a", "pickup": "unclaimed"}, {"id": "sk-b", "pickup": "unclaimed"}]))\n'
        )
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        self.assertEqual(len(self.read_sends(sends_log)), 2)

    def test_go_state_exit_1_sends_nothing_reports_error_and_preserves_state(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={'board': 'work', 'ready_to_resume': [{'id': 'sk-81o'}], 'stale_holds': []},
        )
        cmd = [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
               '--state-dir', str(state_dir / 'recheck')]
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        self.assertEqual(len(self.read_sends(sends_log)), 1)

        # Simulate go-state exit 1 (unknown)
        go_state.write_text(f'#!{sys.executable}\nimport sys\nprint("go-state: docket down", file=sys.stderr)\nsys.exit(1)\n')
        err_proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertEqual(err_proc.returncode, 1)
        self.assertIn('docket down', err_proc.stderr)
        self.assertNotIn('Traceback', err_proc.stderr)
        self.assertEqual(len(self.read_sends(sends_log)), 1)

        # Recover with same state -> must NOT re-announce
        go_state.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'print(json.dumps({"board": "work", "ready_to_resume": [{"id": "sk-81o"}], "stale_holds": []}))\n'
        )
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        self.assertEqual(len(self.read_sends(sends_log)), 1)

    def test_hc_send_failure_does_not_record_announcement(self):
        root, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={'board': 'work', 'ready_to_resume': [{'id': 'sk-81o'}], 'stale_holds': []},
            hc_exit=9,
        )
        cmd = [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
               '--state-dir', str(state_dir / 'recheck')]
        failed = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertEqual(failed.returncode, 1)
        self.assertNotIn('Traceback', failed.stderr)
        self.assertEqual(len(self.read_sends(sends_log)), 1)

        # Now hc succeeds -> must retry and succeed
        hc = root / 'bin' / 'hc'
        hc.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'if sys.argv[1:2] == ["send"]:\n'
            f'    with open({str(sends_log)!r}, "a") as fh:\n'
            '        fh.write(json.dumps({"target": sys.argv[2], "text": sys.argv[3]}) + "\\n")\n'
            '    sys.exit(0)\n'
        )
        ok = subprocess.run(cmd, capture_output=True, text=True, env=env)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(len(self.read_sends(sends_log)), 2)

    def test_parked_skips_and_covered_wakes_global_address(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={'board': 'work', 'ready_to_resume': [{'id': 'sk-81o'}], 'stale_holds': []},
            coordinator_routes={str('placeholder'): {}},
        )
        # Parked repo
        _, parked_repo, parked_gs, parked_state, parked_sends, parked_env = self.make_env(
            go_state_payload={'board': 'work', 'ready_to_resume': [{'id': 'sk-81o'}], 'stale_holds': []},
            coordinator_routes={},
        )
        docket_p = Path(parked_env['PATH'].split(':')[0]) / 'docket'
        docket_p.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'if sys.argv[1:] == ["coordinator", "--json"]:\n'
            f'    print(json.dumps({{{str(parked_repo.resolve())!r}: {{"source": "parked"}}}}))\n'
            'elif sys.argv[1:] == ["ready", "--go", "--json"]:\n'
            '    print("[]")\n'
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(parked_repo), '--go-state', str(parked_gs),
             '--state-dir', str(parked_state / 'recheck')],
            capture_output=True, text=True, env=parked_env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.read_sends(parked_sends), [])

        # Covered repo
        docket_c = Path(env['PATH'].split(':')[0]) / 'docket'
        docket_c.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'if sys.argv[1:] == ["coordinator", "--json"]:\n'
            f'    print(json.dumps({{{str(repo.resolve())!r}: {{"source": "covered", "global_address": "t1dx"}}}}))\n'
            'elif sys.argv[1:] == ["ready", "--go", "--json"]:\n'
            '    print("[]")\n'
        )
        proc2 = subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck')],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc2.returncode, 0, proc2.stderr)
        sends = self.read_sends(sends_log)
        self.assertEqual(len(sends), 1)
        self.assertEqual(sends[0]['target'], 't1dx')

    def test_all_mode_checks_live_repos_and_skips_parked_and_global(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        repo_a = root / 'repo_a'
        repo_b = root / 'repo_b'
        repo_parked = root / 'repo_parked'
        for d in (repo_a, repo_b, repo_parked):
            d.mkdir()
        bin_dir = root / 'bin'
        bin_dir.mkdir()
        state_dir = root / 'state'
        sends_log = root / 'sends.jsonl'

        routes = {
            'global': {'source': 'global', 'address': 't1dx'},
            str(repo_a.resolve()): {'source': 'own', 'address': 't10'},
            str(repo_b.resolve()): {'source': 'covered', 'global_address': 't1dx'},
            str(repo_parked.resolve()): {'source': 'parked'},
        }
        go_state = root / 'fake_go_state.py'
        go_state.write_text(
            f'#!{sys.executable}\nimport json, os, sys\n'
            'name = os.path.basename(os.getcwd())\n'
            'if name == "repo_a":\n'
            '    print(json.dumps({"board": "work", "ready_to_resume": [{"id": "a-1"}], "stale_holds": []}))\n'
            'elif name == "repo_b":\n'
            '    print(json.dumps({"board": "work", "stale_holds": [{"id": "b-1", "reason": "rescope", "age_minutes": 70}]}))\n'
            'else:\n'
            '    print("should not check parked", file=sys.stderr); sys.exit(1)\n'
        )
        go_state.chmod(0o755)
        docket = bin_dir / 'docket'
        docket.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'if sys.argv[1:] == ["coordinator", "--json"]:\n'
            f'    print(json.dumps({routes!r}))\n'
            'elif sys.argv[1:] == ["ready", "--go", "--json"]:\n'
            '    print("[]")\n'
        )
        docket.chmod(0o755)
        hc = bin_dir / 'hc'
        hc.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'if sys.argv[1:2] == ["send"]:\n'
            f'    with open({str(sends_log)!r}, "a") as fh:\n'
            '        fh.write(json.dumps({"target": sys.argv[2], "text": sys.argv[3]}) + "\\n")\n'
        )
        hc.chmod(0o755)
        env = os.environ.copy()
        env['PATH'] = f'{bin_dir}:{env.get("PATH", "")}'
        env['XDG_STATE_HOME'] = str(state_dir)

        proc = subprocess.run(
            [sys.executable, str(SCRIPT), '--all', '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck')],
            capture_output=True, text=True, env=env, cwd=repo_a,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        sends = self.read_sends(sends_log)
        self.assertEqual(len(sends), 2)
        by_target = {row['target']: row['text'] for row in sends}
        self.assertEqual(by_target, {
            't10': '[dispatch] recheck: ready_to_resume a-1',
            't1dx': '[dispatch] recheck: stale_holds b-1',
        })

    def test_next_wake_uses_earliest_limit_reset_over_fallback_interval(self):
        from datetime import datetime, timedelta, timezone
        soon = (datetime.now(timezone.utc) + timedelta(seconds=90)).replace(microsecond=0)
        later = (datetime.now(timezone.utc) + timedelta(seconds=600)).replace(microsecond=0)
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={
                'board': 'empty',
                'limit_holds': [
                    {'id': 'sk-1', 'model': 'm/a', 'reason': 'limit:m/a', 'until': later.isoformat()},
                    {'id': 'sk-2', 'model': 'm/b', 'reason': f'limit:m/b resets at {soon.isoformat()}', 'until': None},
                ],
                'stale_holds': [],
            },
            go_state_code=4,
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck'), '--interval', '900'],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        output = json.loads(proc.stdout)
        expected = (soon + timedelta(seconds=1)).isoformat()
        self.assertEqual(output['next_wake'], expected)
        self.assertEqual(self.read_sends(sends_log), [])

    def test_watch_wakes_when_limited_json_changes_and_exits_on_sigterm(self):
        import signal
        import time
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={'board': 'empty', 'stale_holds': []},
            go_state_code=4,
        )
        dispatch_state = state_dir / 'dispatch'
        dispatch_state.mkdir(parents=True, exist_ok=True)
        limited = dispatch_state / 'limited.json'
        limited.write_text(json.dumps({'m/a': {'reason': '429', 'until': '2099-01-01T00:00:00+00:00'}}))

        watcher = subprocess.Popen(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck'), '--watch', '--interval', '60', '--poll-step', '0.05'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env,
        )
        try:
            time.sleep(0.2)
            self.assertEqual(self.read_sends(sends_log), [])
            # Simulate reset-limit: go-state now reports ready_to_resume AND limited.json updates
            go_state.write_text(
                f'#!{sys.executable}\nimport json, sys\n'
                'print(json.dumps({"board": "work", "ready_to_resume": [{"id": "sk-81o"}], "stale_holds": []}))\n'
            )
            limited.write_text('{}\n')
            deadline = time.monotonic() + 3.0
            while time.monotonic() < deadline and not self.read_sends(sends_log):
                time.sleep(0.05)
            sends = self.read_sends(sends_log)
            self.assertEqual(len(sends), 1)
            self.assertEqual(sends[0]['text'], '[dispatch] recheck: ready_to_resume sk-81o')
        finally:
            watcher.send_signal(signal.SIGTERM)
            _, stderr = watcher.communicate(timeout=5)
        self.assertEqual(watcher.returncode, 0, stderr)

    def run_watch(self, repo, go_state, state_dir, env, extra=(), timeout=10):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *extra, '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck'), '--watch', '--interval', '0.05',
             '--poll-step', '0.01', '--quiet'],
            cwd=repo, capture_output=True, text=True, env=env, timeout=timeout)

    def break_docket(self, root, flag):
        # docket fails while `flag` exists
        docket = root / 'bin' / 'docket'
        docket.write_text(
            f'#!{sys.executable}\n'
            'import json, os, sys\n'
            f'if os.path.exists({str(flag)!r}):\n'
            '    print("docket is down", file=sys.stderr)\n'
            '    sys.exit(1)\n'
            'args = sys.argv[1:]\n'
            'print(json.dumps([] if args[:1] == ["ready"] else {}))\n'
        )

    def test_watch_exits_nonzero_after_three_all_failed_passes(self):
        root, repo, go_state, state_dir, _, env = self.make_env(
            go_state_payload={'board': 'empty', 'stale_holds': []}, go_state_code=4)
        flag = root / 'down'
        flag.touch()
        self.break_docket(root, flag)
        proc = self.run_watch(repo, go_state, state_dir, env, ['--repo', str(repo)])
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertEqual(proc.stderr.count(f'recheck: {repo.resolve()}: docket is down'), 3, proc.stderr)
        self.assertIn('3 consecutive failed passes', proc.stderr)
        self.assertTrue(proc.stderr.rstrip().endswith('docket is down'), proc.stderr)

    def test_watch_good_read_resets_failure_count(self):
        import signal
        import time
        root, repo, go_state, state_dir, _, env = self.make_env(
            go_state_payload={'board': 'empty', 'stale_holds': []}, go_state_code=4)
        flag = root / 'down'
        self.break_docket(root, flag)
        watcher = subprocess.Popen(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck'), '--watch', '--interval', '0.05',
             '--poll-step', '0.01', '--quiet'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        try:
            # Alternate: two failed passes, then recover, repeatedly; never three in a row.
            for _ in range(4):
                flag.touch()
                time.sleep(0.07)  # at most two passes while down
                flag.unlink()
                time.sleep(0.12)
            self.assertIsNone(watcher.poll(), 'watcher exited despite resets')
        finally:
            watcher.send_signal(signal.SIGTERM)
            _, stderr = watcher.communicate(timeout=5)
        self.assertEqual(watcher.returncode, 0, stderr)

    def test_watch_partial_pass_is_not_a_failed_pass(self):
        import signal
        import time
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        good, bad = root / 'good', root / 'bad'
        good.mkdir()
        bad.mkdir()
        bin_dir = root / 'bin'
        bin_dir.mkdir()
        routes = {str(good.resolve()): {'source': 'own', 'address': 't1'},
                  str(bad.resolve()): {'source': 'own', 'address': 't2'}}
        go_state = root / 'go_state.py'
        go_state.write_text(
            f'#!{sys.executable}\nimport json, os, sys\n'
            'if os.path.basename(os.getcwd()) == "bad":\n'
            '    print("boom", file=sys.stderr)\n'
            '    sys.exit(1)\n'
            'print(json.dumps({"board": "empty", "stale_holds": []}))\n'
            'sys.exit(4)\n')
        docket = bin_dir / 'docket'
        docket.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'args = sys.argv[1:]\n'
            f'print(json.dumps({routes!r} if args[0] == "coordinator" else []))\n')
        docket.chmod(0o755)
        env = os.environ.copy()
        env['PATH'] = f'{bin_dir}:{env["PATH"]}'
        env['XDG_STATE_HOME'] = str(root / 'state')
        watcher = subprocess.Popen(
            [sys.executable, str(SCRIPT), '--all', '--go-state', str(go_state),
             '--state-dir', str(root / 'state' / 'recheck'), '--watch', '--interval', '0.05',
             '--poll-step', '0.01', '--quiet'],
            cwd=good, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        try:
            time.sleep(0.8)
            self.assertIsNone(watcher.poll(), 'partial passes must not stop the watcher')
        finally:
            watcher.send_signal(signal.SIGTERM)
            _, stderr = watcher.communicate(timeout=5)
        self.assertEqual(watcher.returncode, 0, stderr)

    def test_watch_sigterm_during_wait_exits_at_once(self):
        import signal
        import time
        _, repo, go_state, state_dir, _, env = self.make_env(
            go_state_payload={'board': 'empty', 'stale_holds': []}, go_state_code=4)
        watcher = subprocess.Popen(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck'), '--watch', '--interval', '60',
             '--poll-step', '5', '--quiet'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        time.sleep(1.0)  # first pass done, now waiting
        self.assertIsNone(watcher.poll())
        started = time.monotonic()
        watcher.send_signal(signal.SIGTERM)
        _, stderr = watcher.communicate(timeout=5)
        self.assertLess(time.monotonic() - started, 1.0)
        self.assertEqual(watcher.returncode, 0, stderr)

    def test_next_wake_reads_limited_json_and_isolated_mode_works(self):
        from datetime import datetime, timedelta, timezone
        soon = (datetime.now(timezone.utc) + timedelta(seconds=120)).replace(microsecond=0)
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={'board': 'empty', 'stale_holds': []},
            go_state_code=4,
        )
        dispatch_state = state_dir / 'dispatch'
        dispatch_state.mkdir(parents=True, exist_ok=True)
        (dispatch_state / 'limited.json').write_text(json.dumps({
            'openai-codex/gpt-6.3-astra': {'reason': '429', 'until': soon.isoformat()},
        }))
        proc = subprocess.run(
            [sys.executable, '-I', str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck'), '--interval', '900'],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        output = json.loads(proc.stdout)
        self.assertEqual(output['next_wake'], (soon + timedelta(seconds=1)).isoformat())
        self.assertEqual(self.read_sends(sends_log), [])

    def test_coordinator_change_wakes_new_coordinator_once(self):
        root, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={'board': 'work', 'ready_to_resume': [{'id': 'sk-81o'}], 'stale_holds': []},
        )
        cmd = [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
               '--state-dir', str(state_dir / 'recheck')]
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        docket = root / 'bin' / 'docket'
        docket.write_text(
            f'#!{sys.executable}\nimport json, sys\n'
            'if sys.argv[1:] == ["coordinator", "--json"]:\n'
            f'    print(json.dumps({{{str(repo.resolve())!r}: {{"source": "own", "address": "t100"}}}}))\n'
            'elif sys.argv[1:] == ["ready", "--go", "--json"]:\n'
            '    print("[]")\n'
        )
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        self.assertEqual(subprocess.run(cmd, capture_output=True, text=True, env=env).returncode, 0)
        sends = self.read_sends(sends_log)
        self.assertEqual([s['target'] for s in sends], ['t99', 't100'])

    def test_settled_holds_from_go_state_wake_as_ready_to_resume(self):
        _, repo, go_state, state_dir, sends_log, env = self.make_env(
            go_state_payload={
                'board': 'work',
                'stale_holds': [
                    {'id': 'sk-pr', 'reason': 'pr', 'age_minutes': 5, 'pull_request_approved': True},
                    {'id': 'sk-q', 'reason': 'q', 'age_minutes': 5, 'question_answered': True},
                    {'id': 'sk-s', 'reason': 's', 'age_minutes': 5, 'step_done': True},
                    {'id': 'sk-st', 'reason': 'rescope', 'age_minutes': 90},
                ],
            },
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--go-state', str(go_state),
             '--state-dir', str(state_dir / 'recheck')],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        sends = self.read_sends(sends_log)
        self.assertEqual(len(sends), 1)
        self.assertEqual(sends[0]['text'], '[dispatch] recheck: ready_to_resume sk-pr sk-q sk-s; stale_holds sk-st')


if __name__ == '__main__':
    unittest.main()
