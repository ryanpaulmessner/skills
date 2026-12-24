"""Retire on a ticket repo whose code lives in another repo: staging steps and stacked pull requests."""
import json
import sys
import unittest

import test_closeout as base

STACKED = 'https://github.com/demo/alpha/pull/2'
REPLACEMENT = 'https://github.com/demo/alpha/pull/3'
WRAPPER = '''
import json, os, sys
from pathlib import Path
root = Path.home()
tool, args = Path(sys.argv[0]).name, sys.argv[1:]
stacked = json.loads(os.getenv('STACKED_PR', 'null'))
mine = False
if tool == 'gh' and args[:2] == ['pr', 'list'] and '--base' in args:
    mine = True
    print(json.dumps([stacked] if stacked else []))
elif tool == 'gh' and args[1] in ('edit', 'close') and args[2] == '2':
    mine = True
elif tool == 'gh' and args[:2] == ['pr', 'create'] and stacked:
    mine = True
    (root/'body').write_bytes(Path(args[args.index('--body-file') + 1]).read_bytes())
    print('https://github.com/demo/alpha/pull/3')
elif tool == 'docket' and args[:2] == ['pull', 'show'] and stacked and args[2] == stacked['url']:
    mine = True
    print(json.dumps(dict(version=1, pull=args[2], head=stacked['headRefOid'], approved=False,
                          reason=os.getenv('STACKED_REASON', 'missing'))))
elif tool == 'docket' and args[:2] == ['pull', 'checkout'] and stacked and args[2] == stacked['url']:
    mine = True
    print(json.dumps(dict(checkout=str(root/'demo'), reason='tracked')))
if mine:
    with (root/'calls').open('a') as calls: print(tool, *args, file=calls)
    sys.exit()
os.execv(str(root/'plain'/tool), [str(root/'plain'/tool), *args])
'''


class LinkedRetireTest(unittest.TestCase):
    # The helpers only: inheriting would run every closeout test again.
    locals().update({name: value for name, value in vars(base.CloseoutTest).items()
                     if not name.startswith(('test', '__'))})

    def linked(self, merge=True):
        """Publish a build in a linked code repo; merge=True lands it on the work branch."""
        self.code, self.origin = self.root/'src', self.root/'src.git'
        self.git(self.root, 'clone', '-q', '--bare', self.repo, self.origin)
        self.git(self.root, 'clone', '-q', self.origin, self.code)
        for key, value in (('user.name', 'test'), ('user.email', 'test@example.org')):
            self.git(self.code, 'config', key, value)
        self.git(self.repo, 'worktree', 'remove', self.tree)
        self.git(self.code, 'worktree', 'add', '-qb', 'feat/x-1-demo', self.tree)
        self.env.update(CODE_CWD=str(self.code), BRANCHES=json.dumps(dict(
            code_repo=str(self.code), work_branch='main', default_branch='main')))
        (self.tree/'code').write_text('feature')
        self.git(self.tree, 'commit', '-qam', 'feature')
        self.cli(*base.PUBLISH, '--gate', 'true')
        self.tip = self.git(self.tree, 'rev-parse', 'HEAD')
        self.env.update(ANSWERS='[]', URL=base.PULL, PR_HEAD=self.tip, MERGED_SHA=self.tip, PRS=json.dumps([dict(
            url=base.PULL, state='MERGED', headRefName='feat/x-1-demo', headRefOid=self.tip, baseRefName='main')]))
        if merge:
            self.git(self.origin, 'update-ref', 'refs/heads/main', self.tip)
        (self.root/'holds').unlink(missing_ok=True)  # Docket ends the review hold when the pull merges.
        plain = self.root/'plain'
        plain.mkdir()
        for tool in ('gh', 'docket'):
            (self.root/tool).rename(plain/tool)
            path = self.root/tool
            path.write_text(f'#!{sys.executable}\n' + WRAPPER)
            path.chmod(0o755)

    def stack(self, *, file, start, content='stacked'):
        """Push a pull request that is based on this build's branch."""
        clone = self.root/'other'
        self.git(self.root, 'clone', '-q', self.origin, clone)
        for key, value in (('user.name', 'other'), ('user.email', 'other@example.org')):
            self.git(clone, 'config', key, value)
        self.git(clone, 'switch', '-qc', 'feat/x-2-next', start)
        (clone/file).write_text(content)
        self.git(clone, 'add', file)
        self.git(clone, 'commit', '-qm', 'next')
        self.git(clone, 'push', '-q', 'origin', 'feat/x-2-next')
        head = self.git(clone, 'rev-parse', 'HEAD')
        docs = self.repo/'builds/x-2'
        docs.mkdir()
        (docs/'loop.md').write_text('# Loop: x-2\n\n- Tickets: x-2\n- Branch: feat/x-2-next\n')
        (docs/'gates.json').write_text(json.dumps(dict(base='0' * 40, tip=head, gates=[
            dict(command=f'test -f {file}', exit=0, time='2026-12-17T00:00:00+00:00')])))
        self.env['STACKED_PR'] = json.dumps(dict(
            url=STACKED, number=2, state='OPEN', title='Next', body='Original body', baseRefName='feat/x-1-demo',
            headRefName='feat/x-2-next', headRefOid=head, isCrossRepository=False))
        return clone, head, docs/'gates.json'

    def edit_main(self, clone, content):
        self.git(clone, 'fetch', '-q', 'origin')
        self.git(clone, 'switch', '-q', '--detach', 'origin/main')
        (clone/'code').write_text(content)
        self.git(clone, 'commit', '-qam', 'edited on main')
        self.git(clone, 'push', '-q', 'origin', 'HEAD:refs/heads/main')

    def test_retire_files_the_staging_check_as_an_owner_step(self):
        self.linked()
        self.body.write_text(self.body.read_text() + '\n## Staging check\nOpen checkout and confirm the total.\n')
        self.cli(*base.RETIRE)
        self.assertIn('docket step create Staging check: Open checkout and confirm the total.', self.calls.read_text())

    def test_retire_files_no_step_when_no_staging_check_is_needed(self):
        self.linked()
        self.body.write_text(self.body.read_text() + '\n## Staging check\nNone.\n')
        self.cli(*base.RETIRE)
        self.assertNotIn('step create', self.calls.read_text())

    def test_retire_retargets_a_clean_stacked_pull_and_reruns_its_gates(self):
        self.linked()
        _, head, gates = self.stack(file='next', start='origin/feat/x-1-demo')
        out = self.cli(*base.RETIRE)
        calls = self.calls.read_text()
        self.assertIn('gh pr edit 2 --base main --repo demo/alpha', calls)
        self.assertNotIn('gh pr close', calls)
        self.assertIn('approval does not carry over', out)
        receipt = json.loads(gates.read_text())
        self.assertEqual((receipt['tip'], receipt['base']), (head, self.git(self.origin, 'rev-parse', 'main')))
        self.assertEqual(receipt['gates'][0]['exit'], 0)
        self.assertEqual(self.git(self.origin, 'rev-parse', 'feat/x-2-next'), head)

    def test_retire_leaves_an_unrecorded_stacked_pull_alone(self):
        self.linked()
        self.stack(file='next', start='origin/feat/x-1-demo')
        self.env['STACKED_REASON'] = 'unrecorded'
        self.cli(*base.RETIRE)
        calls = self.calls.read_text()
        self.assertNotRegex(calls, 'gh pr (edit|close) ')
        self.assertEqual(calls.count('gh pr create '), 1)  # This build's own.

    def test_retire_replaces_a_conflicting_stacked_pull_without_its_approval(self):
        self.linked()
        # The stacked branch carries an older copy of the lower change, which main has since edited.
        clone, head, gates = self.stack(file='next', start='origin/feat/x-1-demo')
        self.git(clone, 'switch', '-q', 'feat/x-2-next')
        self.git(clone, 'reset', '-q', '--hard', self.git(clone, 'merge-base', 'origin/main', f'{self.tip}^'))
        (clone/'code').write_text('feature')
        self.git(clone, 'commit', '-qam', 'older copy')
        self.git(clone, 'cherry-pick', head)
        head = self.git(clone, 'rev-parse', 'HEAD')
        self.git(self.origin, 'fetch', '-q', clone, '+feat/x-2-next:feat/x-2-next')
        pr = json.loads(self.env['STACKED_PR'])
        self.env['STACKED_PR'] = json.dumps(dict(pr, headRefOid=head))
        self.edit_main(clone, 'edited')
        out = self.cli(*base.RETIRE)
        new = self.git(self.origin, 'rev-parse', 'feat/x-2-next-rebased')
        calls = self.calls.read_text()
        self.assertIn('gh pr create --base main --head feat/x-2-next-rebased', calls)
        self.assertIn(f'gh pr close 2 --comment Replaced by {REPLACEMENT}', calls)
        self.assertIn('no approval carried over', out)
        self.assertIn('No approval carried over', (self.root/'body').read_text())
        self.assertEqual(json.loads(gates.read_text())['tip'], new)
        self.assertEqual(self.git(self.origin, 'rev-parse', 'feat/x-2-next'), head)

    def test_retire_never_pushes_a_replacement_to_another_address(self):
        self.linked()
        clone, head, _ = self.stack(file='next', start='origin/feat/x-1-demo')
        self.git(clone, 'switch', '-q', 'feat/x-2-next')
        self.git(clone, 'reset', '-q', '--hard', self.git(clone, 'merge-base', 'origin/main', f'{self.tip}^'))
        (clone/'code').write_text('feature')
        self.git(clone, 'commit', '-qam', 'older copy')
        self.git(clone, 'cherry-pick', head)
        head = self.git(clone, 'rev-parse', 'HEAD')
        self.git(self.origin, 'fetch', '-q', clone, '+feat/x-2-next:feat/x-2-next')
        self.env['STACKED_PR'] = json.dumps(dict(json.loads(self.env['STACKED_PR']), headRefOid=head))
        self.edit_main(clone, 'edited')
        self.env['PUSH_ORIGIN'] = 'git@github.com:parent/alpha.git'
        self.assertIn('origin push target differs from fetch', self.cli(*base.RETIRE, code=1))
        self.assertFalse(self.git(self.origin, 'branch', '--list', 'feat/x-2-next-rebased'))

    def test_retire_closes_a_stacked_pull_it_cannot_move_and_stops(self):
        self.linked()
        clone, _, _ = self.stack(file='code', start='origin/feat/x-1-demo')
        self.edit_main(clone, 'edited')
        self.assertIn('could not be cherry-picked', self.cli(*base.RETIRE, code=1))
        self.assertIn('gh pr close 2 --comment Cannot retarget onto main', self.calls.read_text())
        self.assertEqual(self.git(self.origin, 'branch', '--list', '*rebased'), '')


if __name__ == '__main__':
    unittest.main()
