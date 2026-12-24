"""The shipped factory settings follow the owner's model rule (models.md, Claude models)."""
import os
from pathlib import Path
import re
import unittest
from unittest import mock

import model_fallback

FACTORY = Path(__file__).resolve().parents[3] / 'factory'
SONNET = 'claude:claude-sonnet-5-6'


class ShippedModels(unittest.TestCase):
    def setUp(self):
        with mock.patch.dict(os.environ):
            os.environ.pop('DISPATCH_FACTORY_DIR', None)
            self.house = model_fallback.house()

    def test_builds_start_on_sonnet_in_claude_code_however_complex(self):
        self.assertEqual(self.house['builder'], SONNET)
        self.assertEqual(self.house['complex'], SONNET)

    def test_a_usage_limit_never_switches_model(self):
        self.assertEqual(self.house['fallback'], [SONNET])
        self.assertEqual(self.house['complex_fallback'], SONNET)

    def test_opus_only_after_two_failed_rounds_and_never_through_pi(self):
        self.assertEqual(self.house['step_from'], SONNET)
        self.assertRegex(self.house['step_to'], r'^claude:claude-opus-')
        self.assertGreaterEqual(self.house['step_at'], 2)

    def test_stuck_review_asks_the_owner_first(self):
        self.assertTrue(self.house['stuck_ask'])

    def test_no_worker_uses_a_paid_model(self):
        for path in sorted((FACTORY / 'workers').glob('*/worker.md')):
            with self.subTest(path.parent.name):
                front = path.read_text().split('---\n')[1]
                self.assertRegex(front, r'(?m)^  type: claude(-code)?$')
                for model in re.findall(r'(?m)^  model: (.*)$', front):
                    self.assertEqual(model, 'claude-sonnet-5-6')


if __name__ == '__main__':
    unittest.main()
