import unittest

import loop_record


class LoopRecordTest(unittest.TestCase):
    def test_only_word_characters_and_spaces_in_field_names(self):
        for separator in ('-', '.', '/', '\t', '\u00a0', '🚀'):
            with self.subTest(separator=separator):
                text = f'- Base SHA: abc\n- Base{separator}SHA: ignored\n'
                self.assertEqual(loop_record.fields(text), {'Base SHA': 'abc'})

    def test_last_nonempty_value_wins(self):
        text = '- Report: old\n- Report: new: path-a\n- Report: \n- Rév_2: ok\n'
        self.assertEqual(loop_record.fields(text), {'Report': 'new: path-a', 'Rév_2': 'ok'})
