import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

SCRIPT = Path(__file__).with_name('file-design-question.py').resolve()
PREFIX = 'https://github.com/example/app/blob/' + 'a' * 40 + '/app-1/badge/'
BEFORE, BLUE, RED = (PREFIX + name + '.png?raw=true' for name in ('before', 'blue', 'red'))
QUESTION = 'app-q-0123456789abcdef'


class FileDesignQuestionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True)
        self.draft = {
            'title': 'Badge color', 'ask': 'Which badge mockup?', 'recommendation': 'Blue mockup',
            'design_options': {
                'Blue mockup': {'badge': {'after': BLUE, 'before': BEFORE}},
                'Red mockup': {'badge': {'after': RED}},
                'Neither': {},
            },
        }
        (self.repo / 'report.md').write_text(
            f'Image: {BEFORE}\nImage: {BLUE}\nImage: {RED}\n', encoding='utf-8')
        docket = self.repo / 'docket'
        docket.write_text(f'#!{sys.executable}\n' + textwrap.dedent('''\
            import json
            import os
            from pathlib import Path
            import sys

            verb, *args, json_flag = sys.argv[1:]
            assert json_flag == '--json'
            state = Path('question.json')
            if verb == 'hold':
                result = {}
            elif verb == 'step':
                result = []
            elif verb == 'stalled':
                result = {'skipped': [], 'tickets': []}
            elif (verb, args[0]) == ('question', 'ls'):
                result = [json.loads(state.read_text())] if state.exists() else []
            elif (verb, args[0]) == ('question', 'new'):
                assert not state.exists()
                flags = list(zip(args[1::2], args[2::2]))
                fields = dict(flags)
                result = {key: fields['--' + key] for key in ('ticket', 'kind', 'title', 'ask')}
                result.update(
                    id='app-q-0123456789abcdef', status='open',
                    options=[value for key, value in flags if key == '--option'],
                    evidence=[value for key, value in flags if key == '--evidence'],
                    design_options=json.loads(fields['--design-options']),
                    recommendation=fields.get('--recommendation'), supersedes=fields.get('--supersedes'),
                )
                state.write_text(json.dumps(result))
            elif (verb, args[0]) == ('question', 'show'):
                result = json.loads(state.read_text())
                assert args[1] == result['id']
                result['status'] = os.environ.get('SHOW_STATUS', result['status'])
            else:
                sys.exit('unexpected docket call: ' + repr(sys.argv))
            print(json.dumps(result))
        '''), encoding='utf-8')
        docket.chmod(0o755)

    def file(self, *args, **env):
        (self.repo / 'draft.json').write_text(json.dumps(self.draft), encoding='utf-8')
        return subprocess.run(
            [sys.executable, str(SCRIPT), 'app-1', '--draft', 'draft.json', '--report', 'report.md', *args],
            cwd=self.repo, env={**os.environ, 'PATH': f'{self.repo}{os.pathsep}{os.environ["PATH"]}',
                                'DISPATCH_OWNER_NAMES': 'Alex', **env},
            capture_output=True, text=True,
        )

    def test_files_reviewed_options_and_confirms_the_open_question(self):
        result = self.file()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {'ticket': 'app-1', 'id': QUESTION, 'status': 'open'})
        record = json.loads((self.repo / 'question.json').read_text())
        self.assertEqual(record['kind'], 'design')
        self.assertEqual(record['options'], ['Blue mockup', 'Red mockup', 'Neither'])
        self.assertEqual(record['evidence'], [BEFORE, BLUE, RED])
        self.assertEqual(record['design_options'], self.draft['design_options'])

    def test_refuses_owner_name_in_final_report_before_filing(self):
        report = self.repo/'report.md'
        report.write_text(report.read_text() + 'Raised by Alex in owner chat\n')
        result = self.file()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('report.md:4:', result.stderr)
        self.assertFalse((self.repo/'question.json').exists())

    def test_refuses_unpinned_or_unreviewed_image_before_filing(self):
        for url, diagnostic in (
            (BLUE.replace('a' * 40, 'pr-assets'), 'must be a pinned image'),
            (BLUE.replace('blue.png', 'unreviewed.png'), 'must match the reviewed Image:'),
        ):
            with self.subTest(url=url):
                self.draft['design_options']['Blue mockup']['badge']['after'] = url
                result = self.file()
                self.assertEqual(result.returncode, 1)
                self.assertIn(diagnostic, result.stderr)
                self.assertFalse((self.repo / 'question.json').exists())

    def test_retry_reuses_only_the_same_pictured_question(self):
        first = self.file()
        self.assertEqual(first.returncode, 0, first.stderr)
        retry = self.file()
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertEqual(retry.stdout, first.stdout)
        self.draft['design_options']['Neither mockup'] = self.draft['design_options'].pop('Neither')
        conflict = self.file()
        self.assertEqual(conflict.returncode, 1)
        self.assertIn(f'reuse or finish {QUESTION} first', conflict.stderr)
        self.assertEqual(conflict.stdout, '')

    def test_does_not_confirm_a_question_that_is_not_open(self):
        result = self.file(SHOW_STATUS='withdrawn')
        self.assertEqual(result.returncode, 1)
        self.assertIn('could not confirm the matching design question is open', result.stderr)
        self.assertEqual(result.stdout, '')
