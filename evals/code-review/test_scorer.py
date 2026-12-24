"""Scorer behaviour at its public seam: score(review_text, labels) and split_mean. No model involved."""
import unittest

import scorer

GOLD_A = {"axis": "standards", "rule": "STD-02", "file": "src/a.py", "lines": "10-12"}
GOLD_B = {"axis": "spec", "rule": "REQ-2", "file": "src/b.py", "lines": "40"}


def block(*findings):
    import json

    return "Review text.\n\n```findings\n" + json.dumps(list(findings)) + "\n```\n"


def finding(gold):
    return {k: gold[k] for k in ("axis", "rule", "file", "lines")}


class GoldAnswerTest(unittest.TestCase):
    def test_each_gold_answer_scores_soft_one(self):
        labels = [GOLD_A, GOLD_B]
        result = scorer.score(block(*labels), labels)
        self.assertEqual(result["soft"], 1)
        self.assertEqual(result["hard"], 1)

    def test_empty_answer_scores_zero(self):
        self.assertEqual(scorer.score("", [GOLD_A])["soft"], 0)

    def test_missing_findings_block_is_a_format_failure_scoring_zero(self):
        result = scorer.score("No block here, just prose.", [GOLD_A])
        self.assertEqual(result["soft"], 0)
        self.assertTrue(result["format_failure"])

    def test_unparsable_findings_block_is_a_format_failure_scoring_zero(self):
        text = "```findings\n[{\"axis\": \"standards\", \"rule\": \n```"
        result = scorer.score(text, [GOLD_A])
        self.assertEqual(result["soft"], 0)
        self.assertTrue(result["format_failure"])

    def test_wrong_shape_in_findings_block_is_a_format_failure(self):
        text = "```findings\n{\"axis\": \"standards\"}\n```"
        self.assertTrue(scorer.score(text, [GOLD_A])["format_failure"])

    def test_unknown_axis_is_a_format_failure(self):
        bad = dict(GOLD_A, axis="style")
        self.assertTrue(scorer.score(block(bad), [GOLD_A])["format_failure"])

    def test_last_findings_block_wins(self):
        text = "```findings\n[]\n```\nRevised:\n" + block(finding(GOLD_A))
        self.assertEqual(scorer.score(text, [GOLD_A])["soft"], 1)


class CleanControlTest(unittest.TestCase):
    def test_clean_control_with_no_findings_scores_one(self):
        result = scorer.score(block(), [])
        self.assertEqual(result["soft"], 1)
        self.assertEqual(result["hard"], 1)

    def test_clean_control_with_any_finding_scores_zero(self):
        self.assertEqual(scorer.score(block(GOLD_A), [])["soft"], 0)

    def test_clean_control_with_missing_block_is_a_format_failure(self):
        result = scorer.score("Looks fine to me.", [])
        self.assertEqual(result["soft"], 0)
        self.assertTrue(result["format_failure"])


class LineMatchingTest(unittest.TestCase):
    def test_five_lines_away_matches(self):
        # gold 10-12; target 17 starts 5 lines after the gold end
        target = dict(finding(GOLD_A), lines="17-20")
        self.assertEqual(scorer.score(block(target), [GOLD_A])["tp"], 1)

    def test_six_lines_away_does_not_match(self):
        # gold 10-12; target 18 starts 6 lines after the gold end
        target = dict(finding(GOLD_A), lines="18-20")
        result = scorer.score(block(target), [GOLD_A])
        self.assertEqual(result["tp"], 0)
        self.assertEqual(result["fp"], 1)

    def test_six_lines_before_does_not_match(self):
        # gold 10-12; target ends at 4, six lines before the gold start
        target = dict(finding(GOLD_A), lines="1-4")
        self.assertEqual(scorer.score(block(target), [GOLD_A])["tp"], 0)

    def test_overlap_inside_the_gold_range_matches(self):
        target = dict(finding(GOLD_A), lines="11")
        self.assertEqual(scorer.score(block(target), [GOLD_A])["tp"], 1)

    def test_file_must_be_equal(self):
        target = dict(finding(GOLD_A), file="src/other.py")
        self.assertEqual(scorer.score(block(target), [GOLD_A])["tp"], 0)

    def test_rule_must_be_equal_and_is_reported_as_near_miss(self):
        target = dict(finding(GOLD_A), rule="STD-01")
        result = scorer.score(block(target), [GOLD_A])
        self.assertEqual(result["tp"], 0)
        self.assertEqual(len(result["near_misses"]), 1)

    def test_axis_must_be_equal(self):
        target = dict(finding(GOLD_A), axis="spec")
        result = scorer.score(block(target), [GOLD_A])
        self.assertEqual(result["tp"], 0)
        self.assertEqual(len(result["near_misses"]), 1)


class OneToOneMatchingTest(unittest.TestCase):
    def test_a_gold_label_matches_at_most_once(self):
        twice = [finding(GOLD_A), dict(finding(GOLD_A), lines="11")]
        result = scorer.score(block(*twice), [GOLD_A])
        self.assertEqual(result["tp"], 1)
        self.assertEqual(result["fp"], 1)
        self.assertEqual(result["fn"], 0)

    def test_duplicate_gold_labels_need_two_findings(self):
        dup = [GOLD_A, dict(GOLD_A, lines="11-11")]
        self.assertAlmostEqual(scorer.score(block(finding(GOLD_A)), dup)["soft"], 2 / 3)
        result = scorer.score(block(finding(GOLD_A), dict(finding(GOLD_A), lines="11")), dup)
        self.assertEqual(result["tp"], 2)
        self.assertEqual(result["soft"], 1)

    def test_matching_prefers_a_full_assignment(self):
        # The first finding could take either gold; a greedy pass would strand the second.
        gold = [
            {"axis": "risk", "rule": "RISK-API", "file": "f.py", "lines": "10-20"},
            {"axis": "risk", "rule": "RISK-API", "file": "f.py", "lines": "30-40"},
        ]
        findings = [
            {"axis": "risk", "rule": "RISK-API", "file": "f.py", "lines": "22-25"},
            {"axis": "risk", "rule": "RISK-API", "file": "f.py", "lines": "33-35"},
        ]
        self.assertEqual(scorer.score(block(*findings), gold)["tp"], 2)


class F1AndHardTest(unittest.TestCase):
    def test_one_of_two_gold_matched_no_false_positive(self):
        result = scorer.score(block(GOLD_A), [GOLD_A, GOLD_B])
        self.assertAlmostEqual(result["precision"], 1.0)
        self.assertAlmostEqual(result["recall"], 0.5)
        self.assertAlmostEqual(result["soft"], 2 / 3)
        self.assertEqual(result["hard"], 0)

    def test_false_positive_lowers_precision_and_blocks_hard(self):
        extra = {"axis": "risk", "rule": "RISK-API", "file": "x.py", "lines": "1"}
        result = scorer.score(block(GOLD_A, GOLD_B, extra), [GOLD_A, GOLD_B])
        self.assertAlmostEqual(result["precision"], 2 / 3)
        self.assertAlmostEqual(result["recall"], 1.0)
        self.assertEqual(result["hard"], 0)

    def test_no_findings_on_a_seeded_fixture_scores_zero(self):
        result = scorer.score(block(), [GOLD_A])
        self.assertEqual(result["soft"], 0)
        self.assertEqual(result["hard"], 0)


class SplitMeanTest(unittest.TestCase):
    def test_split_mean_is_the_mean_of_soft(self):
        scores = [{"soft": 1.0}, {"soft": 0.0}, {"soft": 0.5}, {"soft": 1.0}]
        self.assertAlmostEqual(scorer.split_mean(scores), 0.625)

    def test_empty_split_is_an_error(self):
        with self.assertRaises(ValueError):
            scorer.split_mean([])


if __name__ == "__main__":
    unittest.main()
