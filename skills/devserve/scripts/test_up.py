"""CLI against linked worktrees, a private tmux server and stub database tools."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import devserve_data
from test_devserve import d

SCRIPT = Path(__file__).with_name('devserve').resolve()


@unittest.skipUnless(shutil.which('tmux'), 'requires tmux')
class UpTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.main = self.root / 'main'
        self.tree = self.root / 'feature'
        self.socket = str(self.root / 'tmux.sock')
        self.env = dict(os.environ, DEVSERVE_CONFIG_DIR=str(self.root), DEVSERVE_OWNER='builder',
                        DEVSERVE_STATE_DIR=str(self.root / 'state'), DEVSERVE_BACKEND='tmux',
                        DEVSERVE_TMUX_SOCKET=self.socket, XDG_RUNTIME_DIR=str(self.root),
                        PATH=str(self.root) + os.pathsep + os.environ['PATH'])
        self.addCleanup(subprocess.run, ['tmux', '-S', self.socket, 'kill-server'], capture_output=True)
        secrets = self.root / 'secrets'
        secrets.write_text(f'PGHOST={self.root}/no-postgres\nPGPASSWORD=p@ss/word\nPGSSL_PASSWORD=ssl-canary\nAPP_VALUE="private value"\n'
                           'DATABASE_URL=postgres://old:secret@host/db\n')
        secrets.chmod(0o600)
        for name in ('systemctl', 'psql'):
            tool = self.root / name
            tool.write_text('#!/bin/sh\nexit 0\n')
            tool.chmod(0o700)
        for folder in ('web', 'api'):
            app = self.main / folder
            app.mkdir(parents=True)
            (app / 'server.py').write_text('''import os, socket, time
s = socket.socket()
s.bind(('127.0.0.1', int(os.environ['PORT'])))
s.listen()
time.sleep(60)
''')
        for args in (['init', '-q'], ['add', '.'],
                     ['-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'stub'],
                     ['worktree', 'add', '-qb', 'feature', str(self.tree)]):
            subprocess.run(['git', *args], cwd=self.main, check=True)
        self.register('web')

    def register(self, *folders):
        (self.root / 'apps.toml').write_text(''.join(f'''[[apps]]
name = "{folder}"
path = "{self.main / folder}"
ports = [{41000 + i*100}, {41099 + i*100}]
env_file = "{self.root / 'secrets'}"
env = {{ PATH = {json.dumps(self.env['PATH'])} }}
data = "fresh"
migrate = ["test", "-f", "server.py"]
seed = ["true"]
start = ["{sys.executable}", "server.py"]
''' for i, folder in enumerate(folders)))

    def cli(self, *args, cwd=None, status=0):
        result = subprocess.run([sys.executable, SCRIPT, *args], env=self.env, cwd=cwd or self.tree,
                                text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stderr if status else result.stdout

    def test_root_and_app_share_one_preview(self):
        url = self.cli('up')
        row, = json.loads(self.cli('ls', '--json'))['previews']
        self.assertEqual(row['owner'], 'builder')
        self.assertEqual(row['worktree'], str(self.tree / 'web'))
        self.assertNotIn('diagnostic', row)
        self.assertEqual(self.cli('up', cwd=self.tree / 'web'), url)
        self.assertEqual(self.cli('up', cwd=self.tree / 'api'), url)
        self.assertEqual(json.loads(self.cli('ls', '--json'))['previews'], [row])
        self.cli('down', row['unit'], '--drop-db')
        self.assertEqual(json.loads(self.cli('ls', '--json'))['previews'], [])

    def test_gc_protects_app_and_legacy_root_identities(self):
        hashes = devserve_data.worktree_hashes(d, {'path': str(self.main / 'web')})
        for path in (self.tree, self.tree / 'web'):
            self.assertIn(hashlib.sha256(str(path).encode()).hexdigest(), hashes)

    def test_rollback_failure_preserves_migration_diagnostic(self):
        (self.root / 'psql').write_text('''#!/bin/sh
if test -f "$DEVSERVE_CONFIG_DIR/migrated"; then
    echo "rollback unavailable: $PGPASSWORD" >&2
    exit 2
fi
''')
        (self.root / 'test').write_text('''#!/bin/sh
touch "$DEVSERVE_CONFIG_DIR/migrated"
echo "missing migration" >&2
exit 3
''')
        (self.root / 'test').chmod(0o700)
        error = self.cli('up', status=1)
        self.assertIn('migrate failed', error)
        self.assertIn('missing migration', error)
        self.assertIn('rollback unavailable: ***', error)

    def test_setup_failures_name_step_and_redact_both_streams(self):
        fail = self.root / 'fail'
        fail.write_text('''#!/bin/sh
echo "diagnostic: $DATABASE_URL $PGPASSWORD"
echo "detail: $PGSSL_PASSWORD $APP_VALUE" >&2
exit 7
''')
        fail.chmod(0o700)
        for step in ('migrate', 'seed', 'start', 'create database'):
            with self.subTest(step=step):
                self.register('web')
                if step == 'create database':
                    shutil.copy(fail, self.root / 'psql')
                else:
                    config = self.root / 'apps.toml'
                    config.write_text('\n'.join(f'{step} = ["{fail}"]' if line.startswith(step + ' =') else line
                                                for line in config.read_text().splitlines()))
                error = self.cli('up', status=1)
                row, = json.loads(self.cli('ls', '--json'))['previews']
                logs = self.cli('logs', row['unit'])
                for secret in ('postgres:', 'postgresql:', 'p@ss/word', 'p%40ss%2Fword', 'ssl-canary', 'private value'):
                    self.assertNotIn(secret, error + logs)
                self.assertIn(step + ' failed', error)
                self.assertIn('diagnostic: *** ***', error)
                self.assertIn('detail: *** ***', error)

    def test_ambiguous_root_lists_worktree_folders(self):
        self.register('web', 'api')
        error = self.cli('up', status=1)
        for folder in ('web', 'api'):
            self.assertIn(str(self.tree / folder), error)
        nested = self.tree / 'api' / 'src'
        nested.mkdir()
        self.cli('up', cwd=nested)
        row, = json.loads(self.cli('ls', '--json'))['previews']
        self.assertEqual(row['app'], 'api')
        self.cli('down', row['unit'], '--drop-db')

    def test_unrelated_repo_lists_registered_paths(self):
        self.register('web', 'api')
        subprocess.run(['git', 'init', '-q', 'other'], cwd=self.root, check=True)
        error = self.cli('up', cwd=self.root / 'other', status=1)
        for folder in ('web', 'api'):
            self.assertIn(str(self.main / folder), error)

    def test_env_file_export_false_and_extra_ports_and_v1_state(self):
        # env_file with substitution: allowed when env_file_export = false; psql gets PG*, app gets extra_ports only.
        secrets = self.root / 'secrets'
        secrets.write_text('PGHOST=127.0.0.1\nPGPASSWORD=secret-pw\nAPP_SECRET="${OTHER_VAR}"\nPLAIN_SECRET=hidden\n')
        secrets.chmod(0o600)
        seen_pg = self.root / 'seen-pg'
        (self.root / 'psql').write_text(f'#!/bin/sh\necho "$PGHOST:$PGPASSWORD" > "{seen_pg}"\nexit 0\n')
        (self.root / 'psql').chmod(0o700)
        seen_env = self.root / 'seen-env.json'
        (self.tree / 'web' / 'server.py').write_text(f'''import json, os, socket, time
with open({str(seen_env)!r}, 'w') as fh:
    json.dump({{k: os.environ.get(k) for k in ('PORT', 'EXTRA_ONE', 'EXTRA_TWO', 'APP_SECRET', 'PLAIN_SECRET', 'DATABASE_URL')}}, fh)
s = socket.socket()
s.bind(('127.0.0.1', int(os.environ['PORT'])))
s.listen()
time.sleep(60)
''')
        (self.root / 'apps.toml').write_text(f'''[[apps]]
name = "web"
path = "{self.main / 'web'}"
ports = [41000, 41099]
env_file = "{secrets}"
env_file_export = false
extra_ports = ["EXTRA_ONE", "EXTRA_TWO"]
timeout = 30
env = {{ PATH = {json.dumps(self.env['PATH'])} }}
data = "fresh"
migrate = ["test", "-f", "server.py"]
seed = ["true"]
start = ["{sys.executable}", "server.py"]
''')
        self.cli('up')
        row, = json.loads(self.cli('ls', '--json'))['previews']
        self.assertEqual(seen_pg.read_text().strip(), '127.0.0.1:secret-pw')
        env_data = json.loads(seen_env.read_text())
        self.assertEqual(env_data['PORT'], str(row['port']))
        self.assertEqual(env_data['EXTRA_ONE'], str(row['port'] + 1))
        self.assertEqual(env_data['EXTRA_TWO'], str(row['port'] + 2))
        self.assertIsNone(env_data['APP_SECRET'])
        self.assertIsNone(env_data['PLAIN_SECRET'])
        self.assertIn('secret-pw', env_data['DATABASE_URL'])
        # State file is version 1 and logs live under logs/.
        state_file = self.root / 'state' / 'previews.json'
        written = json.loads(state_file.read_text())
        self.assertEqual(written['version'], 1)
        self.assertIn(row['unit'], written['previews'])
        self.assertTrue((self.root / 'state' / 'logs' / (row['unit'].removesuffix('.service') + '.log')).exists())
        self.cli('down', row['unit'], '--drop-db')
        self.assertEqual(json.loads(self.cli('ls', '--json'))['previews'], [])
