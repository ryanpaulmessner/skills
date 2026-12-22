"""Tests for shared Docket branch-name recognition rules."""

import unittest

import branch_name


class BranchNameTest(unittest.TestCase):
    def test_accepted_examples(self):
        cases = [
            ('feat/photo-3-album', ['photo-3']),
            ('fix/photo-kit.37.2-scroll-padding', ['photo-kit.37.2']),
            ('chore/photo-3-cleanup_v2.1', ['photo-3']),
            ('fix/photo-9-other-ticket', ['photo-3', 'photo-9']),
            ('fix/photo-kit.37.2-scroll-padding', ['photo-3', 'photo-kit.37.2']),
        ]
        for branch, tickets in cases:
            with self.subTest(branch=branch, tickets=tickets):
                self.assertTrue(branch_name.matches_branch_name(branch, tickets))
                branch_name.check_branch_name(branch, tickets)

    def test_refused_examples(self):
        cases = [
            ('feat/photo-3', ['photo-3']),
            ('photo-3-album', ['photo-3']),
            ('Feat/photo-3-album', ['photo-3']),
            ('feat/photo-3-a/b', ['photo-3']),
            ('feat/photo-3--double', ['photo-3']),
            ('feat/photo-3-', ['photo-3']),
            ('feat/photo-3-trailing-', ['photo-3']),
            ('feat/photo-3-a..b', ['photo-3']),
            ('feat/photo-3-Upper', ['photo-3']),
            ('feat/photo-3-bad space', ['photo-3']),
            ('deps/image-decoder-3.2', ['photo-3']),
            ('release/2.4-presets', ['photo-3']),
            ('develop', ['photo-3']),
            ('', ['photo-3']),
            ('/photo-3-album', ['photo-3']),
        ]
        for branch, tickets in cases:
            with self.subTest(branch=branch, tickets=tickets):
                self.assertFalse(branch_name.matches_branch_name(branch, tickets))
                with self.assertRaises(ValueError) as ctx:
                    branch_name.check_branch_name(branch, tickets)
                msg = str(ctx.exception)
                self.assertIn(branch_name.PATTERN, msg)
                self.assertIn(f'fix/{tickets[0]}-my-change', msg)

    def test_other_ticket_id_refused(self):
        self.assertFalse(branch_name.matches_branch_name('feat/photo-999-album', ['photo-3']))
        self.assertFalse(branch_name.matches_branch_name('feat/other-3-album', ['photo-3']))
        self.assertFalse(branch_name.matches_branch_name('feat/photo-3-album', ['photo-30']))
        self.assertFalse(branch_name.matches_branch_name('feat/photo-3.1-album', ['photo-3']))
        with self.assertRaises(ValueError) as ctx:
            branch_name.check_branch_name('feat/other-3-album', ['photo-3'])
        self.assertIn('photo-3', str(ctx.exception))
        self.assertIn(branch_name.PATTERN, str(ctx.exception))

    def test_invalid_ticket_id_syntax_refused(self):
        # Uppercase prefix, leading-zero child part, or hyphen in code fail Docket's valid_id.
        for branch, tickets in [
            ('feat/Photo-3-album', ['Photo-3']),
            ('feat/photo-3.01-album', ['photo-3.01']),
            ('feat/photo-3-a-album', ['photo-3-a']),
            ('feat/3-album', ['3']),
        ]:
            with self.subTest(branch=branch, tickets=tickets):
                self.assertFalse(branch_name.matches_branch_name(branch, tickets))


if __name__ == '__main__':
    unittest.main()
