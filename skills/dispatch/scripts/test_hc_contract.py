import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().with_name('hc-contract.py')

# A local executable stand-in for hc 0.1.23. Only the protocol crossing the
# subprocess boundary is faked; the contract does its own comparison/cleanup.
FAKE = r'''
import base64, json, os, sys
from pathlib import Path

args = sys.argv[1:]
cmd = args[0]
record = Path(os.environ['RECORD'])
rows = json.loads(record.read_text()) if record.exists() else {}
broken = os.getenv('BROKEN')

def reply(**value):
    print(json.dumps(value))

def save():
    if rows:
        record.write_text(json.dumps(rows))
    else:
        record.unlink()

def labels():
    return dict(args[i+1].split('=', 1) for i, arg in enumerate(args) if arg == '--label')

def option(flag, default=None):
    return args[args.index(flag)+1] if flag in args else default

def find(target):
    for row in rows.values():
        if target in (row['address'], row['name']):
            return row
    sys.exit(3)

def screen(row, echo_only=False):
    text = []
    if 'received' in row:
        text.append(('' if echo_only else 'received: ') + row['received'])
    if row.get('keys_received'):
        text.append('keys received')
    if row['parent'] == 't9':
        text.append('ready')
    return '\n'.join(text)

if args == ['--version']:
    print('hc 0.1.23')
elif args[:2] == ['exec', '--']:
    print('  --session-id SESSION')
elif args[:4] == ['exec', '--json', '-i', '--']:
    stdout = sys.stdin.read() if broken != 'stdin' else '\n'
    stderr = 'hc stderr\n'
    if broken == 'exec':
        reply(code=0, stdout=stdout, stderr=stderr)
    else:
        reply(code=0, stdout=base64.b64encode(stdout.encode()).decode(),
              stderr=base64.b64encode(stderr.encode()).decode())
elif args[:2] == ['run', '--bg']:
    assert os.environ.get('HC_TERMINAL_ID') == 't8'
    parent = option('--parent', 't8')
    address = 't10' if parent == 't9' else 't9' if '--json' in args else 't11'
    launch_labels = labels()
    assert launch_labels['ticket'] == 'sk-d0k-check' and launch_labels['scratch'] == '1'
    argv = args[args.index('--')+1:]
    name = option('--name', '')
    # macOS runs /bin/sh as bash, so hc reports that name there.
    foreground = dict(name=os.getenv('FOREGROUND_NAME', 'sh'), argv=argv)
    if not foreground['name']:
        del foreground['name']
    row = dict(address=address, name=name, cwd=option('--cwd', os.getcwd()), state='live',
               labels=launch_labels, argv=argv, foreground=foreground,
               die_with_parent='--outlive-parent' not in args, parent=parent, status=None, turn=0)
    rows[address] = row
    save()
    if (address == 't9' and broken == 'run') or (address == 't10' and broken == 'child_run'):
        print('unparseable launch reply')
    else:
        reply(address=address, name=name, state='live')
elif cmd == 'ls' and '--json' in args:
    matches = [row for row in rows.values()
               if (row['state'] == 'live' or ('--all' in args and broken != 'history'))
               and all(row['labels'].get(k) == v for k, v in labels().items())]
    if broken == 'ls' and '--all' not in args:
        reply(terminals={'address': 't9'})
    else:
        reply(terminals=[dict({key: row[key] for key in ('address', 'name', 'state', 'cwd', 'parent')},
                              status=(row['status'] or {}).get('state')) for row in matches])
elif cmd == 'get':
    reply(**find(args[1]))
elif cmd == 'label':
    row = find(args[1])
    key, value = args[2].split('=', 1)
    if value:
        row['labels'][key] = value
    else:
        row['labels'].pop(key)
    save()
elif args[:2] == ['send', 't9']:
    find('t9')['received'] = args[2]
    save()
elif cmd == 'read' and args[1] == '--lines':
    print(screen(find(args[3]), echo_only=broken == 'send'))
elif args == ['read', 't9', '--json']:
    reply(complete=True, how='screen', text=screen(find('t9')))
elif args == ['wait', 't9', '--timeout', '1', '--json']:
    if broken == 'wait':
        reply(reason='exit', ended=True, terminal='t9', exit_code=0)
    elif os.getenv('BUSY_CALLER') and os.getenv('HC_TERMINAL_ID'):
        reply(reason='message', ended=False, terminal='t9', **{'from': 't7'})
    else:
        reply(reason='timeout', ended=False, terminal='t9', status=None, turn=0)
elif args == ['keys', 't9', 'esc']:
    find('t9')['escape'] = True
    save()
elif args == ['keys', 't9', '--', 'k', 'esc', 'enter']:
    row = find('t9')
    if row.get('escape') and broken != 'keys':
        row.update(keys_received=True, status=dict(app='hc-contract', state='working', msg='probe'))
    save()
elif args == ['interrupt', 't10']:
    if broken != 'interrupt':
        find('t10').update(state='finished', reason='exited', exit_code=42, signal=None, finished_ms=1)
        save()
elif cmd == 'kill':
    find(args[1])['state'] = 'finished'
    save()
elif cmd == 'rm':
    row = find(args[1])
    assert row['state'] == 'finished'
    del rows[row['address']]
    save()
else:
    sys.exit(f'unexpected hc arguments: {args}')
'''


class HcContractTest(unittest.TestCase):
    def run_contract(self, **overrides):
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp, 'hc')
            stub.write_text(f'#!{sys.executable}\n' + FAKE)
            stub.chmod(0o755)
            record = Path(tmp, 'terminal')
            env = dict(os.environ, PATH=tmp, RECORD=str(record), HC_TERMINAL_ID='t8', **overrides)
            result = subprocess.run([sys.executable, SCRIPT], env=env, check=False,
                                    capture_output=True, text=True, timeout=15)
            self.assertFalse(record.exists(), f'the check left a terminal record behind: {result.stderr}')
            return result

    def assert_rejected(self, broken, message):
        result = self.run_contract(BROKEN=broken)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)
        return result.stderr

    def test_hc_0_1_23_contract_passes(self):
        result = self.run_contract()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('hc 0.1.23', result.stdout)
        self.assertIn('t9', result.stdout)

    def test_old_exec_plaintext_json_is_rejected(self):
        self.assert_rejected('exec', 'hc exec --json -i: expected base64 stdout and stderr')

    def test_exec_without_forwarded_stdin_is_rejected(self):
        self.assert_rejected('stdin', 'hc exec --json -i: expected exit 0, forwarded stdin')

    def test_caller_messages_do_not_interrupt_the_target_timeout(self):
        result = self.run_contract(BUSY_CALLER='1')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_wait_on_finished_terminal_names_the_reply(self):
        stderr = self.assert_rejected('wait', 'hc wait: expected a timeout on the live terminal')
        self.assertIn('{"ended": true, "exit_code": 0, "reason": "exit", "terminal": "t9"}', stderr)

    def test_wrong_label_listing_names_the_failed_call(self):
        self.assert_rejected('ls', 'hc ls --label')

    def test_history_must_include_finished_terminal(self):
        self.assert_rejected('history', 'hc ls --all: expected the finished child')

    def test_launch_without_parseable_reply_still_cleans_up(self):
        self.assert_rejected('run', 'hc run: invalid JSON')

    def test_unnamed_child_without_parseable_reply_still_cleans_up(self):
        self.assert_rejected('child_run', 'hc run: invalid JSON')

    def test_missing_key_delivery_is_rejected(self):
        self.assert_rejected('keys', 'hc keys: missing the key sequence acknowledgement')

    def test_noop_interrupt_is_rejected(self):
        self.assert_rejected('interrupt', 'hc interrupt: expected the child to handle SIGINT and exit 42')

    def test_shell_that_reports_as_bash_passes(self):
        result = self.run_contract(FOREGROUND_NAME='bash')
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_other_foreground_name_is_rejected(self):
        result = self.run_contract(FOREGROUND_NAME='zsh')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('hc get: expected turn, reported status and foreground command', result.stderr)

    def test_missing_foreground_name_is_rejected(self):
        result = self.run_contract(FOREGROUND_NAME='')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('hc get: expected turn, reported status and foreground command', result.stderr)

    def test_tty_echo_alone_does_not_prove_delivery(self):
        self.assert_rejected('send', 'missing the shell reply to hc send')
