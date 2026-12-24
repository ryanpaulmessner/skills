import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('scores.py').resolve()


class ScoresCliTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)

    def loop(self, ticket, metadata, stages):
        path = self.repo / 'builds' / ticket / 'loop.md'
        path.parent.mkdir(parents=True)
        lines = [f'# Loop: {ticket}', '', *metadata]
        lines.extend('- Stage log: ' + json.dumps(dict(kind='stage', at=at, to=to)) for at, to in stages)
        path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        return path

    def run_report(self, *args):
        return subprocess.run([sys.executable, '-I', str(SCRIPT), *args], cwd=self.repo,
                              capture_output=True, text=True)

    def test_last_builds_are_grouped_by_harness_and_model(self):
        self.loop('z-old', ['- Harness: pi', '- Model: demo/old'],
                  [('2026-12-19T08:00:00Z', 'end')])
        saved = ['- Harness: pi', '- Model: demo/small', '- Fallback model: demo/large',
                 '- Scores: {"first_pass_clean": true, "fix_rounds": 0, '
                 '"minutes_to_publish": 10, "model_switches": 1}']
        saved_path = self.loop('a-saved', saved, [('2026-12-19T09:00:00Z', 'end')])
        before = saved_path.read_bytes()
        self.loop('b-legacy', ['- Harness: pi', '- Model: demo/large', '- Fix rounds: 2 (notes)'],
                  [('2026-12-19T01:00:00Z', 'build'), ('2026-12-19T07:00:00Z', 'publish'),
                   ('2026-12-19T07:01:00Z', 'end'), ('2026-12-19T09:20:00Z', 'build'),
                   ('2026-12-19T09:40:00Z', 'publish'), ('2026-12-19T09:43:00Z', 'correct'),
                   ('2026-12-19T09:44:00Z', 'publish'), ('2026-12-19T09:45:00Z', 'end')])
        self.loop('c-other', ['- Harness: pi', '- Model: demo/small', '- Switch harness: agy',
                              '- Switch model: demo/large', '- Fix rounds: 1'],
                  [('2026-12-19T09:50:00Z', 'build'), ('2026-12-19T09:55:00Z', 'correct'),
                   ('2026-12-19T10:00:00Z', 'publish'), ('2026-12-19T10:10:00Z', 'end')])
        self.loop('d-active', ['- Harness: pi', '- Model: demo/active'],
                  [('2026-12-19T11:00:00Z', 'end'), ('2026-12-19T11:01:00Z', 'build')])

        result = self.run_report('--last', '3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('| agy | demo/large | 1 | 0.0% | 1.0 | 10.0 | 1.0 |', result.stdout)
        self.assertIn('| pi | demo/large | 2 | 100.0% | 1.0 | 15.0 | 0.5 |', result.stdout)
        for excluded in ('demo/old', 'demo/active', 'demo/small'):
            self.assertNotIn(excluded, result.stdout)
        self.assertEqual(saved_path.read_bytes(), before)

    def test_missing_scores_do_not_count_as_zero(self):
        self.loop('a-stopped', ['- Harness: pi', '- Model: demo/large'],
                  [('2026-12-19T05:00:00Z', 'build'), ('2026-12-19T06:00:00Z', 'end')])
        self.loop('b-published', ['- Harness: pi', '- Model: demo/large', '- Fix rounds: 2'],
                  [('2026-12-19T07:00:00Z', 'build'), ('2026-12-19T07:15:00Z', 'correct'),
                   ('2026-12-19T07:30:00Z', 'publish'), ('2026-12-19T08:00:00Z', 'end')])
        result = self.run_report()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('| pi | demo/large | 2 | 0.0% (1/2) | 2.0 (1/2) | 30.0 (1/2) | 0.0 |', result.stdout)


if __name__ == '__main__':
    unittest.main()
