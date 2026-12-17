import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('house_sync', Path(__file__).with_name('sync.py'))
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class FileTicketsTest(unittest.TestCase):
    def test_creates_ticket_files_and_preserves_sync_parent(self):
        from types import SimpleNamespace
        with patch.object(sync.subprocess, 'run', side_effect=[
            SimpleNamespace(stdout='[{"id":"sk-sync","type":"epic","status":"open","labels":["sync"]}]'),
            SimpleNamespace(stdout='{"id":"sk-new"}\n')
        ]) as run:
            sync.file_tickets([('Review source', 'Compare changes')], 'report.md')
        self.assertEqual(run.call_args_list[0].args[0], ['docket', 'ls', '--json'])
        cmd = run.call_args_list[1].args[0]
        self.assertEqual(cmd[:3], ['docket', 'new', 'Review source'])
        self.assertIn('sync', cmd)
        self.assertEqual(cmd[-2:], ['--parent', 'sk-sync'])
        body = cmd[cmd.index('--body') + 1]
        parts = [part.split('\n', 1) for part in body.split('## ')[1:]]
        self.assertEqual([heading for heading, _ in parts], [
            'For you', 'Why now', 'Touches', 'Leaves alone', 'How to check',
            'Risk or cost', 'Visual change'])
        self.assertTrue(all(answer.strip() for _, answer in parts))
        answers = dict(parts)
        self.assertIn('Compare changes', answers['For you'])
        self.assertIn('report.md', answers['Why now'])
        self.assertIn('Review source', answers['Touches'])
        self.assertEqual(answers['Visual change'].strip(), 'No')
