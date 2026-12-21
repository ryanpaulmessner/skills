import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('instruct.py').resolve()
FAKE = r'''
import json, os, sys
from pathlib import Path
root = Path.cwd()
a = sys.argv[1:]
notes = root/'notes'
with open('calls', 'a') as f: print(' '.join([Path(sys.argv[0]).name, *a]), file=f)
if Path(sys.argv[0]).name == 'docket':
    ticket = dict(id='x-1', status=os.getenv('STATUS','in_progress'), body=notes.read_text())
    if a[0] == 'note':
        if os.getenv('FAIL_SAVE'): sys.exit(1)
        if os.getenv('DROP_NOTE'): sys.exit(0)
        with notes.open('a') as f: print('- 2026-01-01 user: '+a[2], file=f)
    elif a[0] == 'show': print(json.dumps(ticket))
    elif a[0] == 'ls': print(json.dumps([ticket]))
    elif a[:3] == ['doc','path','loop']: print(root/'builds/x-1/loop.md')
    elif a[0] != 'hold': sys.exit(2)
else:
    coord = dict(address='t1', state='live', cwd=str(root), labels=dict(role='coordinator'))
    build = dict(address='t2', state='live', cwd=str(root/os.getenv('TREE','work')),
                 labels=dict(ticket='x-1'), status=dict(app='pi',state='idle' if Path('interrupted').exists() else 'working'))
    if a[0]=='ls':
        rows = [coord] if 'role=coordinator' in a else [build]
        if os.getenv('TWO'): rows.append(dict(build,address='t3'))
        if 'role=issue-chat' in a: rows = []
        if os.getenv('ISSUE_CHAT') and ('ticket=x-1' in a or 'role=issue-chat' in a):
            rows.append(dict(address='t4', state='live', cwd=str(root)))
        print(json.dumps(dict(terminals=rows)))
    elif a[0]=='get': print(json.dumps(coord if a[1]=='t1' else build))
    elif a[0]=='send': sys.exit(int(os.getenv('FAIL_WAKE',0)))
    elif a==['interrupt','t2']: Path('interrupted').touch()
    else: sys.exit(2)
'''


class Instructions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = dict(os.environ, HOME=tmp.name, XDG_CONFIG_HOME=tmp.name, XDG_DATA_HOME=tmp.name,
                        PATH=tmp.name+os.pathsep+os.environ['PATH'])
        subprocess.run(['git','init','-q'], cwd=self.root, env=self.env, check=True)
        for tool in ('hc','docket'):
            path = self.root/tool
            path.write_text(f'#!{sys.executable}\n'+FAKE)
            path.chmod(0o755)
        (self.root/'work').mkdir()
        self.notes = self.root/'notes'
        self.notes.write_text('## Notes\n')
        self.calls = self.root/'calls'
        self.loop = self.root/'builds/x-1/loop.md'

    def cli(self, *args, fail=False):
        p = subprocess.run([sys.executable,'-I',SCRIPT,*args], cwd=self.root, env=self.env,
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode != 0, fail, p.stdout+p.stderr)
        return (p.stdout+p.stderr).strip()

    def new(self, *args, **kw):
        result = self.cli('new','x-1','--text','change export',*args,**kw)
        if not kw:
            self.assertTrue(result.startswith('recorded '), result)
        return result

    def build(self):
        self.loop.parent.mkdir(parents=True)
        self.loop.write_text(f'# Loop: x-1\n- Tickets: x-1\n- Worktree: {self.root}/work\n'
                             '- Fix rounds: 1\n- Terminal: t2\n')

    def test_delivery_and_outcomes(self):
        key = self.new().split()[1]
        self.assertIn(f'[instruction {key}] change export', self.notes.read_text())
        self.assertEqual([s for s in self.calls.read_text().splitlines() if s.startswith('hc send')],
                         [f'hc send t1 [instruction {key}] x-1'])
        self.assertIn('recorded', self.cli('status',key))
        def outcome(value, **kw):
            return self.cli('outcome','x-1',key,value,'--evidence','lookup confirmed',**kw)
        outcome('done', fail=True)
        self.assertFalse(self.loop.exists())
        for value in ('seen','acting','paused','seen','acting','done'):
            outcome(value)
            self.assertIn(value, self.cli('status', key))
            self.assertIn(f'[instruction {key} {value}] lookup confirmed', self.notes.read_text())
        self.assertFalse((self.root/'builds').exists())
        self.assertNotIn('docket doc', self.calls.read_text())
        outcome('acting',fail=True)
        self.assertEqual(json.loads(self.cli('pending','--json')),[])

    def test_failed_save_and_missed_wake(self):
        self.env['FAIL_SAVE']='1'
        self.assertIn('unsaved',self.new(fail=True))
        self.assertNotIn('hc send',self.calls.read_text())
        del self.env['FAIL_SAVE']
        self.env['FAIL_WAKE']='1'
        result = self.new()
        self.assertIn('wake failed',result)
        self.assertIn(result.split()[1],self.cli('pending'))

    def test_closed_ticket_lists_only_unfinished_work(self):
        self.build()
        self.new('--stop')
        self.env['STATUS'] = 'closed'
        self.assertEqual(json.loads(self.cli('pending','--json')),[])
        key = self.new().split()[1]
        waiting = [dict(id=key,ticket='x-1',kind='ordinary')]
        for value in ('seen','acting'):
            self.assertEqual(json.loads(self.cli('pending','--json')),waiting)
            self.cli('outcome','x-1',key,value,'--evidence','checked')
        self.assertEqual(json.loads(self.cli('pending','--json')),waiting)
        self.cli('outcome','x-1',key,'done','--evidence','checked')
        self.assertEqual(json.loads(self.cli('pending','--json')),[])

    def test_stop_with_issue_chat(self):
        self.build()
        self.env['ISSUE_CHAT'] = '1'
        key = self.new('--stop').split()[1]
        self.cli('stop', 'x-1', key)
        interrupts = [line for line in self.calls.read_text().splitlines() if line.startswith('hc interrupt')]
        self.assertEqual(interrupts, ['hc interrupt t2'])

    def test_stop_once(self):
        self.build()
        key = self.new('--stop').split()[1]
        self.assertIn(f'[instruction {key} stop round 2 terminal t2]',self.notes.read_text())
        self.assertFalse((self.root/'interrupted').exists())
        for _ in range(2): self.cli('stop','x-1',key)
        calls = self.calls.read_text()
        self.assertEqual(calls.count('hc interrupt t2'),1)
        self.assertEqual(calls.count('docket hold x-1'),1)
        self.assertIn(f'[instruction {key} done] t2 state=live status=idle held', self.notes.read_text())
        self.assertNotIn('Instruction:', self.loop.read_text())
        attempt = calls.index(f'docket note x-1 [instruction {key} acting]')
        self.assertLess(calls.index('docket show x-1', attempt), calls.index('hc interrupt'))
        self.assertIn('done',self.cli('status',key))

    def test_no_interrupt_without_attempt_readback(self):
        self.build()
        key = self.new('--stop').split()[1]
        self.env['DROP_NOTE'] = '1'
        self.cli('stop', 'x-1', key, fail=True)
        self.assertNotIn('hc interrupt', self.calls.read_text())
        self.assertIn('recorded', self.cli('status', key))

    def test_stop_refuses_a_different_round_even_at_same_address(self):
        self.build()
        key = self.new('--stop').split()[1]
        with self.loop.open('a') as loop:
            loop.write('- Fix rounds: 2\n')
        self.cli('stop', 'x-1', key, fail=True)
        self.assertIn('paused', self.cli('status', key))
        self.assertNotIn('hc interrupt', self.calls.read_text())
        self.assertNotIn('docket hold', self.calls.read_text())

    def test_uncertain_stop_needs_lookup_not_replay(self):
        self.build()
        key = self.new('--stop').split()[1]
        with self.notes.open('a') as notes:
            notes.write(f'- 2026-01-01 user: [instruction {key} acting] interrupted before receipt\n')
        self.assertIn('paused', self.cli('stop', 'x-1', key))
        self.cli('stop', 'x-1', key)
        self.cli('outcome', 'x-1', key, 'seen', '--evidence', 'guess', fail=True)
        self.assertNotIn('hc interrupt', self.calls.read_text())
        self.cli('outcome', 'x-1', key, 'done', '--evidence', 'lookup idle and held')
        self.assertIn('done', self.cli('status', key))

    def test_ambiguous_then_replaced(self):
        self.build()
        self.env['TWO']='1'
        self.assertIn('clarifying question',self.new('--stop',fail=True))
        self.assertEqual(self.notes.read_text(),'## Notes\n')
        del self.env['TWO']
        key = self.new('--stop').split()[1]
        self.env['TREE']='other'
        self.cli('stop','x-1',key,fail=True)
        self.assertIn('paused',self.cli('status',key))
        self.assertNotIn('hc interrupt',self.calls.read_text())
