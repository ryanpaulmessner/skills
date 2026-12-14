"""Exercise the integration fixtures without running their service setup."""
import json
import unittest

import test_integration
import test_tmux_integration


class PreviewRowsTest(unittest.TestCase):
    def test_only_scratch_app_previews_across_backends(self):
        foreign = dict(app='scratch12', unit='foreign', port=4000)
        systemd = dict(app='scratch1', unit='one', port=4100)
        tmux = dict(app='scratch1', unit='two', port=4101, backend='tmux')
        for fixture in (test_integration.IntegrationTest, test_tmux_integration.TmuxIntegrationTest):
            with self.subTest(fixture=fixture.__name__):
                case = fixture()
                case.app = 'scratch1'
                previews = [foreign, tmux, systemd]

                def cli(*args):
                    self.assertEqual(args, ('ls', '--json'))
                    return json.dumps({'previews': previews})

                case.cli = cli
                rows = case.rows()
                self.assertEqual(len(rows), 2)
                self.assertEqual(rows, [tmux, systemd])
                self.assertEqual([row['port'] for row in rows], [4101, 4100])
                self.assertEqual([row['unit'] for row in rows], ['two', 'one'])
                previews[:] = [foreign]
                self.assertEqual(case.rows(), [])
                previews.clear()
                self.assertEqual(case.rows(), [])
