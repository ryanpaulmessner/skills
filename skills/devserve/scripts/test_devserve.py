import importlib.machinery
import importlib.util
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).with_name('devserve')
loader = importlib.machinery.SourceFileLoader('devserve', str(SCRIPT))
spec = importlib.util.spec_from_loader(loader.name, loader)
d = importlib.util.module_from_spec(spec)
loader.exec_module(d)


class ConfigTest(unittest.TestCase):
    def config(self, text):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'apps.toml'
            path.write_text(text)
            return d.load_config(path)

    def test_missing_config_means_no_apps_registered(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(d.load_config(Path(root) / 'apps.toml'), [])

    def test_valid_copy_and_overlap_rejected_with_both_names(self):
        app = '''[[apps]]
name = "stub"
path = "/tmp/main"
ports = [43000, 43010]
start = ["python3", "app.py"]
data = "copy"
source_database = "devserve_test_source"
migrate = ["true"]
'''
        self.assertEqual(self.config(app)[0]['name'], 'stub')
        for field in ('name', 'path', 'ports', 'start', 'data', 'source_database', 'migrate'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.config('\n'.join(line for line in app.splitlines() if not line.startswith(field + ' =')))
        with self.assertRaises(ValueError):
            self.config(app.replace('source_database = "devserve_test_source"', 'source_database = 12'))
        with self.assertRaisesRegex(ValueError, 'stub.*other'):
            self.config(app + app.replace('"stub"', '"other"'))
        with self.assertRaisesRegex(ValueError, 'stub.*other'):
            self.config(app + app.replace('"stub"', '"other"').replace('[43000, 43010]', '[43010, 43020]'))

    @patch.dict('os.environ', HOME='/tmp/test home')
    def test_home_anchors_expand_only_in_path_fields(self):
        app = '''[[apps]]
name = "stub"
path = "{home}/dev/app"
env_file = "{home}/.local/pg.env"
ports = [43000, 43010]
start = ["~/bin/start"]
migrate = ["$HOME/bin/migrate"]
data = "fresh"
seed = ["~/seed"]
env = {{ DIR = "$HOME/data" }}
'''
        absolute = self.config(app.format(home='/tmp/test home'))
        for anchor in ('~', '$HOME'):
            with self.subTest(anchor=anchor):
                self.assertEqual(self.config(app.format(home=anchor)), absolute)
                bare = self.config(app.format(home=anchor).replace('/dev/app', ''))
                self.assertEqual(bare[0]['path'], '/tmp/test home')
        nested = self.config(app.format(home='~/$HOME'))[0]
        self.assertEqual(nested['env_file'], '/tmp/test home/$HOME/.local/pg.env')
        for home in ('relative', '/tmp/%u'):
            with self.subTest(home=home), patch.dict('os.environ', HOME=home), self.assertRaises(ValueError):
                self.config(app.format(home='~'))
        for anchor in ('relative', '~root', '$HOMELESS', '$USER', '${HOME}'):
            with self.subTest(anchor=anchor), self.assertRaises(ValueError):
                self.config(app.format(home=anchor))
        self.assertEqual(absolute[0]['start'], ['~/bin/start'])
        self.assertEqual(absolute[0]['migrate'], ['$HOME/bin/migrate'])
        self.assertEqual(absolute[0]['seed'], ['~/seed'])
        self.assertEqual(absolute[0]['env'], {'DIR': '$HOME/data'})

    def test_required_fields_absolute_paths_and_types(self):
        app = '''[[apps]]
name = "stub"
path = "/tmp/main"
ports = [43000, 43010]
start = ["true"]
data = "fresh"
migrate = ["true"]
seed = ["true"]
'''
        for old, new in [('path = "/tmp/main"', 'path = "relative"'),
                         ('seed = ["true"]', ''), ('ports = [43000, 43010]', 'ports = [true, 43010]'),
                         ('start = ["true"]', 'start = "true"'),
                         ('name = "stub"', 'name = "../bad"')]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                self.config(app.replace(old, new))
        with self.assertRaises(ValueError):
            self.config(app + 'env_file = "relative"\n')

    def test_timeout_defaults_to_120_and_validates_bounds(self):
        app = '''[[apps]]
name = "stub"
path = "/tmp/main"
ports = [43000, 43010]
start = ["true"]
data = "fresh"
migrate = ["true"]
seed = ["true"]
'''
        self.assertEqual(self.config(app)[0]['timeout'], 120)
        self.assertEqual(self.config(app + 'timeout = 10\n')[0]['timeout'], 10)
        self.assertEqual(self.config(app + 'timeout = 3600\n')[0]['timeout'], 3600)
        for bad in ('9', '3601', 'true', '"120"'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.config(app + f'timeout = {bad}\n')

    def test_extra_ports_validation_and_defaults(self):
        app = '''[[apps]]
name = "stub"
path = "/tmp/main"
ports = [43000, 43010]
start = ["true"]
data = "fresh"
migrate = ["true"]
seed = ["true"]
env = { APP_ROLE = "web" }
'''
        self.assertEqual(self.config(app)[0]['extra_ports'], [])
        self.assertEqual(self.config(app + 'extra_ports = ["METRICS_PORT", "WS_PORT"]\n')[0]['extra_ports'],
                         ['METRICS_PORT', 'WS_PORT'])
        eight = ', '.join(f'"P{i}"' for i in range(8))
        self.assertEqual(len(self.config(app + f'extra_ports = [{eight}]\n')[0]['extra_ports']), 8)
        nine = ', '.join(f'"P{i}"' for i in range(9))
        for bad in (
            f'[{nine}]',           # more than 8
            '["A", "A"]',          # duplicate
            '["PORT"]',            # reserved
            '["DATABASE_URL"]',    # reserved
            '["PREVIEW"]',         # reserved
            '["NOTIFY_SOCKET"]',   # reserved
            '["DEVSERVE_PORT"]',   # DEVSERVE_ prefix
            '["APP_ROLE"]',        # repeats key in env
            '["bad-name"]',        # invalid identifier
            '"METRICS_PORT"',      # not a list
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.config(app + f'extra_ports = {bad}\n')

    def test_env_file_export_defaults_true_and_validates_bool(self):
        app = '''[[apps]]
name = "stub"
path = "/tmp/main"
ports = [43000, 43010]
start = ["true"]
data = "fresh"
migrate = ["true"]
seed = ["true"]
'''
        self.assertIs(self.config(app)[0]['env_file_export'], True)
        self.assertIs(self.config(app + 'env_file_export = false\n')[0]['env_file_export'], False)
        self.assertIs(self.config(app + 'env_file_export = true\n')[0]['env_file_export'], True)
        for bad in ('"true"', '1', '0'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.config(app + f'env_file_export = {bad}\n')

    def test_main_units_accepts_tcp_tmux_and_service(self):
        app = '''[[apps]]
name = "stub"
path = "/tmp/main"
ports = [43000, 43010]
start = ["true"]
data = "fresh"
migrate = ["true"]
seed = ["true"]
'''
        valid = 'main_units = ["tcp:4000", "tmux:main:0.0", "stub-web.service"]\n'
        self.assertEqual(self.config(app + valid)[0]['main_units'], ['tcp:4000', 'tmux:main:0.0', 'stub-web.service'])
        for bad in (
            '["tcp:80"]',          # below 1024
            '["tcp:70000"]',       # above 65535
            '["tcp:abc"]',         # non-numeric
            '["tmux:"]',           # empty target
            '["tmux:bad space"]',  # space in target
            '["plain-unit"]',      # missing .service / prefix
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.config(app + f'main_units = {bad}\n')


class PureTest(unittest.TestCase):
    @patch('getpass.getuser', return_value='os-user')
    def test_preview_owner_precedence(self, _user):
        for env, expected in [
            ({'DEVSERVE_OWNER': 'new'}, 'new'),
            ({}, 'os-user'),
            ({'DEVSERVE_OWNER': ''}, 'os-user'),
        ]:
            with self.subTest(env=env), patch.dict('os.environ', env, clear=True):
                self.assertEqual(d.preview_owner(), expected)

    def test_lifecycle_golden_and_reachability(self):
        import random
        from render_lifecycle import render
        self.assertEqual((SCRIPT.parent.parent / 'lifecycle.md').read_text(), render())
        states = {'absent'}
        for _ in range(5):
            states |= {target for (source, _), (target, _) in d.TRANSITIONS.items() if source in states}
        self.assertEqual(states, {'absent', 'starting', 'running', 'failed', 'stopped'})
        rng = random.Random(17)
        state = 'absent'
        for _ in range(500):
            event = rng.choice(['up', 'ready', 'error', 'down', 'drop'])
            before = dict(d.TRANSITIONS)
            try:
                target, effects = d.step(state, event)
                self.assertIn(target, states)
                self.assertIsInstance(effects, tuple)
                if 'drop' in effects:
                    self.assertIn(state, ('stopped', 'failed'))
                state = target
            except ValueError:
                self.assertNotIn((state, event), d.TRANSITIONS)
            self.assertEqual(before, d.TRANSITIONS)

    def test_names_are_bounded_safe_and_distinguish_same_basename(self):
        unit, db = d.names('stub', Path('/tmp/a/feature'))
        self.assertRegex(unit, r'^devserve-stub-feature-[a-f0-9]{12}\.service$')
        self.assertRegex(db, r'^stub_preview_feature_[a-f0-9]{12}$')
        self.assertNotEqual(d.names('stub', Path('/tmp/b/feature')), (unit, db))
        self.assertLessEqual(len(d.names('a'*20, Path('/tmp/' + 'b'*200))[1]), 63)

    def test_port_choice_takes_first_available(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        self.assertEqual(d.choose_port([port, port + 1], set()), port)

    def test_port_choice_skips_claims_and_real_listener(self):
        with socket.socket() as listener:
            listener.bind(('127.0.0.1', 0))
            port = listener.getsockname()[1]
            self.assertEqual(d.choose_port([port, port + 2], {port + 1}), port + 2)
            with self.assertRaisesRegex(ValueError, 'port'):
                d.choose_port([port, port + 1], {port + 1})

    def test_extra_ports_block_allocation_and_environment(self):
        # Width 3 claims [first, first+1, first+2] and avoids overlap with claimed ports.
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            base = probe.getsockname()[1]
        # Claim base+1 so [base, base+1, base+2] is blocked; [base+2, base+3, base+4] should be chosen.
        chosen = d.choose_port([base, base + 5], {base + 1}, width=3)
        self.assertEqual(chosen, base + 2)
        # If range cannot fit width 3 without overlapping claimed, raise ValueError.
        with self.assertRaisesRegex(ValueError, 'port'):
            d.choose_port([base, base + 3], {base + 1}, width=3)

        # Environment sets PORT and extra_ports to PORT+1, PORT+2, ...
        meta = {
            'app': 'stub',
            'unit': 'devserve-stub-tree-000000000000.service',
            'worktree': '/tmp/tree',
            'database': 'stub_preview_tree_000000000000',
            'port': 4500,
            'config': {'env': {'APP_ROLE': 'web'}, 'extra_ports': ['METRICS_PORT', 'WS_PORT']},
        }
        env = d.app_environment(meta)
        self.assertEqual(env['PORT'], '4500')
        self.assertEqual(env['METRICS_PORT'], '4501')
        self.assertEqual(env['WS_PORT'], '4502')
        cmd = d.service_command(meta)
        self.assertIn('--setenv=METRICS_PORT=4501', cmd)
        self.assertIn('--setenv=WS_PORT=4502', cmd)
        # Two previews with extra_ports never overlap.
        rows = [{'unit': 'u1', 'port': 4500, 'config': {'extra_ports': ['METRICS_PORT', 'WS_PORT']}}]
        self.assertEqual(d.claimed_ports(rows), {4500, 4501, 4502})
        self.assertEqual(d.claimed_ports(rows, exclude_unit='u1'), set())

    def test_env_file_export_true_and_false_with_substitutions(self):
        with tempfile.TemporaryDirectory() as root:
            env_file = Path(root) / 'app.env'
            env_file.write_text(
                'PGHOST=127.0.0.1\n'
                'PGPORT=5433\n'
                'PGUSER=alice\n'
                'PGPASSWORD=super-secret-pw\n'
                'APP_TOKEN=plain-token\n'
                'DYNAMIC_KEY="prefix_${OTHER_SECRET}"\n'
            )
            env_file.chmod(0o600)
            app_true = {'name': 'stub', 'env_file': str(env_file), 'env_file_export': True, 'env': {'APP_ROLE': 'web'}}
            with self.assertRaises(ValueError) as ctx:
                d.secret_env(app_true)
            self.assertIn('DYNAMIC_KEY', str(ctx.exception))
            self.assertNotIn('OTHER_SECRET', str(ctx.exception))
            self.assertNotIn('super-secret-pw', str(ctx.exception))

            # With env_file_export = False, substitutions are allowed, tools still get PG*, app does not get env_file values.
            app_false = dict(app_true, env_file_export=False)
            tools, exported = d.secret_env(app_false)
            self.assertEqual(tools, {'PGHOST': '127.0.0.1', 'PGPORT': '5433', 'PGUSER': 'alice', 'PGPASSWORD': 'super-secret-pw'})
            self.assertEqual(exported, {})
            meta = {
                'app': 'stub',
                'unit': 'devserve-stub-tree-000000000000.service',
                'worktree': root,
                'database': 'stub_preview_tree_000000000000',
                'port': 4500,
                'config': app_false,
            }
            app_env = d.app_environment(meta, tools=tools, exported=exported, base={})
            self.assertEqual(app_env['DATABASE_URL'], 'postgresql://alice:super-secret-pw@127.0.0.1:5433/stub_preview_tree_000000000000')
            self.assertEqual(app_env['APP_ROLE'], 'web')
            self.assertNotIn('APP_TOKEN', app_env)
            self.assertNotIn('DYNAMIC_KEY', app_env)
            self.assertNotIn('PGPASSWORD', app_env)
            # Systemd service_command omits EnvironmentFile when env_file_export is False.
            self.assertFalse(any(arg.startswith('--property=EnvironmentFile=') for arg in d.service_command(meta)))

            # Literal env_file with env_file_export = True exports all values and gives tools PG*.
            literal_file = Path(root) / 'literal.env'
            literal_file.write_text('PGUSER=alice\nPGPASSWORD=super-secret-pw\nAPP_TOKEN=plain-token\n')
            literal_file.chmod(0o600)
            app_lit = dict(app_true, env_file=str(literal_file))
            tools2, exported2 = d.secret_env(app_lit)
            self.assertEqual(tools2, {'PGUSER': 'alice', 'PGPASSWORD': 'super-secret-pw'})
            self.assertEqual(exported2['APP_TOKEN'], 'plain-token')
            app_env2 = d.app_environment(dict(meta, config=app_lit), tools=tools2, exported=exported2, base={})
            self.assertEqual(app_env2['APP_TOKEN'], 'plain-token')
            self.assertEqual(app_env2['PGPASSWORD'], 'super-secret-pw')

    def test_ls_reports_tcp_and_tmux_main_units_on_every_platform(self):
        import json
        import os
        import shutil
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as root:
            root = Path(root).resolve()
            state = root / 'state'
            state.mkdir(mode=0o700)
            # Bind one TCP listener and leave another closed.
            with socket.socket() as listener:
                listener.bind(('127.0.0.1', 0))
                listener.listen(1)
                open_port = listener.getsockname()[1]
                with socket.socket() as closed:
                    closed.bind(('127.0.0.1', 0))
                    closed_port = closed.getsockname()[1]
                sock_path = str(root / 'tmux.sock')
                main_units = [f'tcp:{open_port}', f'tcp:{closed_port}', 'stub.service']
                has_tmux = bool(shutil.which('tmux'))
                if has_tmux:
                    subprocess.run(['tmux', '-S', sock_path, 'new-session', '-d', '-s', 'mainapp', 'sleep', '30'], check=True)
                    self.addCleanup(subprocess.run, ['tmux', '-S', sock_path, 'kill-server'], capture_output=True)
                    main_units += ['tmux:mainapp:0.0', 'tmux:missing-session:0.0']
                (root / 'apps.toml').write_text(f'''[[apps]]
name = "stub"
path = "{root}"
ports = [43000, 43010]
start = ["true"]
data = "fresh"
migrate = ["true"]
seed = ["true"]
main_units = {json.dumps(main_units)}
''')
                env = dict(os.environ, DEVSERVE_CONFIG_DIR=str(root), DEVSERVE_STATE_DIR=str(state),
                           DEVSERVE_BACKEND='tmux', DEVSERVE_TMUX_SOCKET=sock_path)
                res = subprocess.run([sys.executable, str(SCRIPT), 'ls', '--json'], env=env, text=True, capture_output=True)
                self.assertEqual(res.returncode, 0, res.stderr)
                mains = {row['unit']: row['state'] for row in json.loads(res.stdout)['main_units']}
                self.assertEqual(mains[f'tcp:{open_port}'], 'active')
                self.assertEqual(mains[f'tcp:{closed_port}'], 'inactive')
                if has_tmux:
                    self.assertEqual(mains['tmux:mainapp:0.0'], 'active')
                    self.assertEqual(mains['tmux:missing-session:0.0'], 'inactive')
                if sys.platform != 'linux':
                    self.assertNotIn('stub.service', mains)

    def test_state_file_reads_both_formats_writes_v1_preserves_unknown_and_logs_dir(self):
        import json
        import os
        import devserve_tmux
        with tempfile.TemporaryDirectory() as root:
            root = Path(root).resolve()
            state = root / 'state'
            state.mkdir(mode=0o700)
            tree = root / 'wt1'
            tree.mkdir()
            unit1, db1 = d.names('stub', tree)
            tree2 = root / 'wt2'
            tree2.mkdir()
            unit2, db2 = d.names('stub', tree2)

            # 1. Old flat house format is readable and rewritten as versioned v1 on update.
            flat_entry = {
                'unit': unit1, 'app': 'stub', 'worktree': str(tree), 'database': db1,
                'branch': 'main', 'port': 43000, 'url': 'http://127.0.0.1:43000',
                'owner': 'tester', 'state': 'stopped', 'backend': 'tmux',
                'token': 'tok1', 'pane': '%1', 'socket': '', 'config': {'env': {}},
            }
            (state / 'previews.json').write_text(json.dumps({unit1: flat_entry}))
            with patch.dict(os.environ, {'DEVSERVE_STATE_DIR': str(state), 'DEVSERVE_TMUX_SOCKET': ''}):
                backend = devserve_tmux.Backend(d.core_api())
                self.assertIn(unit1, backend.read())
                self.assertEqual(backend.log_path(unit1), state / 'logs' / (unit1.removesuffix('.service') + '.log'))

                # 2. Add a v1 file with an unknown entry + an installed-command entry (no token/pane).
                installed_entry = {
                    'unit': unit2, 'app': 'stub', 'worktree': str(tree2), 'database': db2,
                    'branch': 'feat', 'port': 43005, 'url': 'http://localhost:43005',
                    'owner': 'owner', 'state': 'stopped', 'window': '@9', 'pane_pid': 99999,
                    'server': 12345, 'previous': 'absent', 'config': {'env': {}},
                }
                unknown_entry = {'future_schema': True, 'opaque': [1, 2, 3]}
                (state / 'previews.json').write_text(json.dumps({
                    'version': 1,
                    'previews': {
                        unit1: flat_entry,
                        unit2: installed_entry,
                        'future-unknown.service': unknown_entry,
                    },
                }))
                # Updating unit1 writes versioned v1 and preserves unknown_entry and installed_entry untouched.
                backend.update(unit1, state='failed')
                written = json.loads((state / 'previews.json').read_text())
                self.assertEqual(written['version'], 1)
                self.assertEqual(written['previews'][unit1]['state'], 'failed')
                self.assertEqual(written['previews'][unit2], installed_entry)
                self.assertEqual(written['previews']['future-unknown.service'], unknown_entry)

                # 3. rows() lists both house and installed entries, skips unknown without error.
                with patch.object(backend, 'windows', return_value={}):
                    rows = {r['unit']: r for r in backend.rows()}
                self.assertEqual(set(rows), {unit1, unit2})
                self.assertEqual(rows[unit2]['state'], 'stopped')
                self.assertNotIn('backend', rows[unit2])

                # 4. Refuses to stop or remove an entry without a house ownership token, naming installed command.
                for drop in (False, True):
                    with self.subTest(drop=drop), self.assertRaisesRegex(ValueError, r'installed devserve'):
                        backend.down(rows[unit2], drop)
                # Entry is untouched after refusal.
                after = json.loads((state / 'previews.json').read_text())
                self.assertEqual(after['previews'][unit2], installed_entry)

    def test_lifecycle_returns_effects_and_rejects_invalid_events(self):
        self.assertEqual(d.step('absent', 'up'), ('starting', ('prepare', 'launch')))
        self.assertEqual(d.step('starting', 'ready'), ('running', ()))
        self.assertEqual(d.step('starting', 'error'), ('failed', ('rollback',)))
        self.assertEqual(d.step('running', 'down'), ('stopped', ('terminate',)))
        self.assertEqual(d.step('stopped', 'drop'), ('absent', ('drop',)))
        with self.assertRaises(ValueError):
            d.step('absent', 'ready')

    def test_worker_honors_app_timeout_for_prepare_and_listener(self):
        import contextlib
        import io
        import sys
        with tempfile.TemporaryDirectory() as root:
            diag = Path(root) / 'diag'
            base_meta = {
                'app': 'stub',
                'unit': 'devserve-stub-tree-000000000000.service',
                'worktree': root,
                'database': 'stub_preview_tree_000000000000',
                'port': 59999,
                'state': 'absent',
                'diagnostic': str(diag),
            }
            sleep_cmd = [sys.executable, '-c', 'import time; time.sleep(5)']
            true_cmd = [sys.executable, '-c', 'pass']
            # Preparation step times out at app timeout
            meta_prep = dict(base_meta, config={
                'data': 'fresh', 'migrate': sleep_cmd, 'seed': true_cmd,
                'start': true_cmd, 'env': {}, 'timeout': 0.15,
            })
            with patch.object(d, 'create_database', return_value=False), contextlib.redirect_stderr(io.StringIO()):
                d.worker(meta_prep, publish=lambda _s: None)
            self.assertIn('migrate failed', diag.read_text())
            self.assertIn('timeout', diag.read_text())

            # Listener wait times out at app timeout
            diag.unlink()
            meta_listen = dict(base_meta, config={
                'data': 'fresh', 'migrate': true_cmd, 'seed': true_cmd,
                'start': sleep_cmd, 'env': {}, 'timeout': 0.15,
            })
            with patch.object(d, 'create_database', return_value=False), contextlib.redirect_stderr(io.StringIO()):
                d.worker(meta_listen, publish=lambda _s: None)
            self.assertIn('no listener after 0.15 seconds', diag.read_text())


if __name__ == '__main__':
    unittest.main()
