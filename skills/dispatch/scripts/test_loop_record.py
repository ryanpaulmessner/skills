import unittest
from unittest.mock import patch

import loop_record


class LoopRecordTest(unittest.TestCase):
    def test_only_word_characters_and_spaces_in_field_names(self):
        for separator in ('-', '.', '/', '\t', '\u00a0', '🚀'):
            with self.subTest(separator=separator):
                text = f'- Base SHA: abc\n- Base{separator}SHA: ignored\n'
                self.assertEqual(loop_record.fields(text), {'Base SHA': 'abc'})

    def test_restart_overlays_docket_and_legacy_fields_until_next_round(self):
        text = ('- Model: first/model\n- Launch: attempted\n- Terminal: t9\n'
                '- Restart: first retry\n- Restart model: second/model\n- Restart terminal: t10\n'
                '- Restart: second retry\n')
        data = dict(ticket='demo-1', tickets=['demo-1'], design=[], state='launched',
                    terminal='t9', model='first/model')
        with patch.object(loop_record, 'query', return_value=data):
            for read in (loop_record.fields, lambda text: loop_record.read('demo-1', text)):
                self.assertNotIn('Terminal', read(text))
                retry = text + '- Restart terminal: t11\n'
                self.assertEqual(read(retry)['Terminal'], 't11')
                self.assertEqual(read(retry)['Model'], 'second/model')
            data.update(terminal='t12', state='round launched')
            later = '- Model: first/model\n' + retry[retry.index('- Restart:'):] + '- Round HEAD: abc\n- Terminal: t12\n'
            for fields in (loop_record.fields(later), loop_record.read('demo-1', later)):
                self.assertEqual(fields['Terminal'], 't12')
                self.assertEqual(fields['Model'], 'second/model')

    def test_last_nonempty_value_wins(self):
        text = '- Report: old\n- Report: new: path-a\n- Report: \n- Rév_2: ok\n'
        self.assertEqual(loop_record.fields(text), {'Report': 'new: path-a', 'Rév_2': 'ok'})

    def test_round_model_supersedes_earlier_restart_model(self):
        text = ('- Model: third/model\n- Restart: first retry\n- Restart model: second/model\n'
                '- Restart terminal: t10\n- Round HEAD: abc\n- Round model: third/model\n- Terminal: t11\n')
        data = dict(ticket='demo-1', tickets=['demo-1'], design=[], state='round launched',
                    terminal='t11', model='third/model')
        with patch.object(loop_record, 'query', return_value=data):
            self.assertEqual(loop_record.fields(text)['Model'], 'third/model')
            self.assertEqual(loop_record.read('demo-1', text)['Model'], 'third/model')
