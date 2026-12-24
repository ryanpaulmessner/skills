from datetime import datetime
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import model_fallback as fb


REAL_AGY_QUOTA_SCREEN = (
    '● Edited 1 file (test_recheck.py) (ctrl+o to expand)\n'
    '\n'
    "⚠ You've reached your Google AI Ultra quota limit. Resets 3:32 PM.\n"
    'Upgrade your plan:\n'
    'https://antigravity.google/g1-upgrade?utm_campaign=argon_cli_limit\n'
    'Error ID: 5121387a-b7e7-4cbf-a525-6eec966a3026-47\n'
    '\n'
    '────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────\n'
    '> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)\n'
    '────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────\n'
    'Antigravity CLI  quota limit reached\n'
    'Quota limit reached  (Google AI Ultra)\n'
    '\n'
    '> Upgrade your plan\n'
    '  Higher rate limits and faster quota refreshes\n'
    '  Add AI credits\n'
    '  Purchase top-up credits in your browser\n'
    '  Switch model\n'
    '  Continue with another available model (/model)\n'
    '  Not now\n'
    '  Wait until quota resets 3:32 PM\n'
    '\n'
    'Keyboard: ↑/↓ Navigate  enter Select  esc Close\n'
    '\n'
    '                                                                                                     auto · Gemini 4 Carbon · medium\n'
)


class ModelFallbackTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name) / 'dispatch'
        patcher = patch.object(fb, 'STATE', self.state)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_parse_and_canonical_specs(self):
        self.assertEqual(fb.parse('google-ai-ultra/gemini-4-neon'), ('pi', 'google-ai-ultra/gemini-4-neon'))
        self.assertEqual(fb.parse('pi:google-ai-ultra/gemini-4-neon'), ('pi', 'google-ai-ultra/gemini-4-neon'))
        self.assertEqual(fb.parse('agy:gemini-4-neon-medium'), ('agy', 'gemini-4-neon-medium'))
        self.assertEqual(fb.canonical('pi:google-ai-ultra/gemini-4-neon'), 'google-ai-ultra/gemini-4-neon')
        self.assertEqual(fb.canonical('agy:gemini-4-neon-medium'), 'agy:gemini-4-neon-medium')
        self.assertEqual(fb.parse('claude:claude-sonnet-5-6'), ('claude', 'claude-sonnet-5-6'))
        self.assertEqual(fb.canonical('claude:claude-sonnet-5-6'), 'claude:claude-sonnet-5-6')
        for bad in ('', 'plain', 'agy:', 'agy:bad/slash', 'agy:has space', 'pi:noslash',
                    'claude:', 'claude:bad/slash', 'claude:has space'):
            with self.subTest(bad=bad):
                self.assertFalse(fb.valid(bad))
                with self.assertRaises(ValueError):
                    fb.canonical(bad)

    def test_default_order_holds_no_paid_model(self):
        self.assertEqual(fb.order(), ['claude:claude-sonnet-5-6', 'openai-codex/gpt-6.3-astra'])

    def test_agy_models_strips_spinner_and_parses_labels(self):
        raw = (
            '\r⠋ Fetching available models...\r⠙ Fetching available models...\r'
            'gemini-4-neon-medium          Gemini 4 Neon (Medium)\n'
            'gemini-4-neon-low             Gemini 4 Neon (Low)\n'
            'claude-opus-5-5-high          Claude Opus 5.5 (High)\n'
        )
        with patch.object(fb.subprocess, 'check_output', return_value=raw):
            models = fb.agy_models()
        self.assertEqual(models, {
            'gemini-4-neon-medium': 'Gemini 4 Neon (Medium)',
            'gemini-4-neon-low': 'Gemini 4 Neon (Low)',
            'claude-opus-5-5-high': 'Claude Opus 5.5 (High)',
        })

    def test_choose_falls_back_from_agy_neon_to_pi_and_filters_harness(self):
        self.state.mkdir(parents=True)
        (self.state / 'fallback').write_text(
            'agy:gemini-4-neon-medium\n'
            'google-ai-ultra/gemini-4-neon\n'
            'openai-codex/gpt-6.3-astra\n'
        )
        listed = {
            'agy:gemini-4-neon-medium',
            'google-ai-ultra/gemini-4-neon',
            'openai-codex/gpt-6.3-astra',
        }
        # New launch with agy Neon unlimited picks agy.
        self.assertEqual(fb.choose('sk-1', listed, {}), 'agy:gemini-4-neon-medium')
        # Marking agy Neon limited moves new launches to Pi.
        marks = fb.update('agy:gemini-4-neon-medium', 'Error: 429 rate limit exceeded')
        self.assertEqual(fb.choose('sk-1', listed, marks), 'google-ai-ultra/gemini-4-neon')
        # In-session Pi switch skips agy entries even when unlimited.
        self.assertEqual(
            fb.choose('sk-1', listed, {}, current='google-ai-ultra/gemini-4-neon', harness='pi'),
            'openai-codex/gpt-6.3-astra',
        )
        # Clearing limit restores agy.
        marks = fb.update('agy:gemini-4-neon-medium')
        self.assertEqual(fb.choose('sk-1', listed, marks), 'agy:gemini-4-neon-medium')

    def test_agy_quota_menu_and_empty_editor_detection(self):
        quota_menu = (
            'Individual quota reached. Resets in 4 hours.\n'
            '> Upgrade\n'
            '  Buy top-up credits\n'
            '  Switch model\n'
            '  Not now\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        quota_menu_in_rules = (
            '──────────\n'
            'Individual quota reached. Resets in 4 hours.\n'
            '> Upgrade\n'
            '  Buy top-up credits\n'
            '  Switch model\n'
            '  Not now\n'
            '──────────\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        empty_editor = (
            'All tests passed.\n'
            '──────────\n'
            '> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)\n'
            '──────────\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        empty_after_escape = (
            'Individual quota reached. Resets in 4 hours.\n'
            '──────────\n'
            '> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)\n'
            '──────────\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        draft_editor = (
            '──────────\n'
            '> /upgrade\n'
            '──────────\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        self.assertTrue(fb.agy_quota_menu(quota_menu))
        self.assertTrue(fb.agy_quota_menu(quota_menu_in_rules))
        self.assertFalse(fb.agy_quota_menu(empty_editor))
        self.assertFalse(fb.agy_quota_menu(empty_after_escape))

        self.assertFalse(fb.agy_editor_empty(quota_menu))
        self.assertFalse(fb.agy_editor_empty(quota_menu_in_rules))
        self.assertTrue(fb.agy_editor_empty(empty_editor))
        self.assertTrue(fb.agy_editor_empty(empty_after_escape))
        self.assertFalse(fb.agy_editor_empty(draft_editor))

    def test_agy_screen_and_refusal_recognize_quota_menu(self):
        model_map = {'gemini-4-neon-medium': 'Gemini 4 Neon (Medium)'}
        views = [
            (
                'Individual quota reached. Resets in 4 hours.\n'
                '> Upgrade\n'
                '  Buy top-up credits\n'
                '  Switch model\n'
                '  Not now\n'
                '? for shortcuts                                  auto · Gemini 4 Neon · medium\n',
                'Individual quota reached. Resets in 4 hours.',
            ),
            (
                '──────────\n'
                'Individual quota reached. Resets in 2h 30m.\n'
                '> Upgrade\n'
                '  Buy top-up credits\n'
                '  Switch model\n'
                '  Not now\n'
                '──────────\n'
                '? for shortcuts                                  auto · Gemini 4 Neon · medium\n',
                'Individual quota reached. Resets in 2h 30m.',
            ),
            (
                'Individual quota reached\n'
                'Resets in 4 hours\n'
                '> Upgrade\n'
                '  Buy top-up credits\n'
                '  Switch model\n'
                '  Not now\n'
                '? for shortcuts                                  auto · Gemini 4 Neon · medium\n',
                'Individual quota reached Resets in 4 hours',
            ),
        ]
        for view, expected in views:
            with self.subTest(expected=expected):
                with patch.object(fb.subprocess, 'check_output', return_value=view):
                    spec, body = fb.agy_screen('t9', model_map)
                self.assertEqual(spec, 'agy:gemini-4-neon-medium')
                error = fb.refusal(body)
                self.assertEqual(error, expected)
                self.assertIsNotNone(fb.reset_time(error))

        with self.assertRaises(ValueError):
            fb.refusal(['Example output:', 'Individual quota reached. Resets in 4 hours.'])

    def test_agy_screen_parses_footer_and_error(self):
        view = (
            'Error: 429 usage limit reached\n'
            '──────────\n'
            '> Auto mode: edits & safe commands auto-approved (shift+tab to cycle)\n'
            '──────────\n'
            '? for shortcuts                                  auto · Gemini 4 Neon · medium\n'
        )
        model_map = {
            'gemini-4-neon-medium': 'Gemini 4 Neon (Medium)',
            'gemini-4-neon-low': 'Gemini 4 Neon (Low)',
        }
        with patch.object(fb.subprocess, 'check_output', return_value=view):
            spec, body = fb.agy_screen('t9', model_map)
        self.assertEqual(spec, 'agy:gemini-4-neon-medium')
        self.assertEqual(fb.refusal(body), 'Error: 429 usage limit reached')

    def test_limit_hold_model_parses_and_canonicalizes_prefix(self):
        self.assertEqual(
            fb.limit_hold_model('limit:google-ai-ultra/gemini-4-neon'),
            'google-ai-ultra/gemini-4-neon',
        )
        self.assertEqual(
            fb.limit_hold_model('limit:google-ai-ultra/gemini-4-neon Waiting for reset'),
            'google-ai-ultra/gemini-4-neon',
        )
        self.assertEqual(
            fb.limit_hold_model('limit:pi:provider/model:tag Waiting for reset'),
            'provider/model:tag',
        )
        self.assertEqual(
            fb.limit_hold_model('limit:agy:gemini-4-neon-medium Waiting for reset'),
            'agy:gemini-4-neon-medium',
        )
        for non_limit in (
            None,
            '',
            'Waiting on limit:google-ai-ultra/gemini-4-neon',
            'limit:',
            'limit: google-ai-ultra/gemini-4-neon',
            'limit:not-a-model',
            'limit:agy:',
            'limit:agy:bad/slash',
        ):
            with self.subTest(non_limit=non_limit):
                self.assertIsNone(fb.limit_hold_model(non_limit))

    def test_update_accepts_explicit_until_timestamp(self):
        future = '2099-01-01T12:00:00Z'
        marks = fb.update('google-ai-ultra/gemini-4-neon', 'Manual limit', until=future)
        self.assertEqual(marks['google-ai-ultra/gemini-4-neon']['until'], '2099-01-01T12:00:00+00:00')
        self.assertEqual(marks['google-ai-ultra/gemini-4-neon']['reason'], 'Manual limit')
        self.assertIn('google-ai-ultra/gemini-4-neon', fb.limits())
        with self.assertRaises(ValueError):
            fb.update('google-ai-ultra/gemini-4-neon', 'Manual limit', until='2099-01-01T12:00:00')

    def test_real_captured_agy_screen_is_refused_with_clock_reset(self):
        model_map = {'gemini-4-carbon-medium': 'Gemini 4 Carbon (Medium)'}
        with patch.object(fb.subprocess, 'check_output', return_value=REAL_AGY_QUOTA_SCREEN):
            spec, body = fb.agy_screen('t9', model_map)
        self.assertEqual(spec, 'agy:gemini-4-carbon-medium')
        err = fb.refusal(body)
        self.assertEqual(err, "\u26a0 You've reached your Google AI Ultra quota limit. Resets 3:32 PM.")
        until = datetime.fromisoformat(fb.reset_time(err)).astimezone()
        self.assertEqual((until.hour, until.minute), (15, 32))

    def test_compact_reset_durations_without_spaces(self):
        for text, expected_min in (
            ('Individual quota reached. Resets in 1h53m.', 112),
            ('Individual quota reached. Resets in 1h54m0s.', 113),
        ):
            with self.subTest(text=text):
                parsed = fb.reset_time(text)
                self.assertIsNotNone(parsed)
                delta = datetime.fromisoformat(parsed) - datetime.now().astimezone()
                self.assertGreaterEqual(delta.total_seconds(), expected_min * 60)

    def test_quoted_new_agy_wording_is_not_refused(self):
        with self.assertRaises(ValueError):
            fb.refusal(['Example output:', "⚠ You've reached your Google AI Ultra quota limit. Resets 3:32 PM."])


if __name__ == '__main__':
    unittest.main()
