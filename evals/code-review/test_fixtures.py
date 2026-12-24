"""Fixture checks (spec acceptance 1, 3, 4) plus the frozen manifest. No model involved."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

import build_fixtures as bf
import scorer

SKIP_DIRS = {".git"}


class FixtureSet(unittest.TestCase):
    """Builds every fixture once into a temp dir and shares the repos across tests."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="code-review-test-")
        cls.built = bf.build_all(cls.tmp)
        cls.manifest = bf.load_manifest()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def git(self, repo, *args):
        return subprocess.run(
            ["git", "-C", repo, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, check=True
        ).stdout

    def visible_files(self, repo):
        """Every file a target can read in the generated repository."""
        out = []
        for rel in bf._files_under(repo):
            if rel.split("/", 1)[0] in SKIP_DIRS:
                continue
            with open(os.path.join(repo, rel), encoding="utf-8") as handle:
                out.append((rel, handle.read()))
        return out


class ManifestTest(FixtureSet):
    def test_manifest_lists_exactly_the_fixture_folders(self):
        self.assertEqual(sorted(self.manifest["fixtures"]), bf.fixture_ids())

    def test_source_and_label_hashes_match_the_frozen_manifest(self):
        for fid in bf.fixture_ids():
            entry = self.manifest["fixtures"][fid]
            self.assertEqual(entry["source_sha256"], bf.source_sha256(fid), fid)
            self.assertEqual(entry["labels_sha256"], bf.labels_sha256(fid), fid)

    def test_frozen_shas_match_a_fresh_build(self):
        for fid, info in self.built.items():
            entry = self.manifest["fixtures"][fid]
            self.assertEqual(entry["base_sha"], info["base_sha"], fid)
            self.assertEqual(entry["head_sha"], info["head_sha"], fid)


class DiffTest(FixtureSet):
    """Acceptance check 3: base and head resolve and base...head is non-empty."""

    def test_base_and_head_resolve_and_diff_is_non_empty(self):
        for fid, info in self.built.items():
            repo = info["repo"]
            self.assertEqual(self.git(repo, "rev-parse", "--verify", info["base_sha"] + "^{commit}").strip(), info["base_sha"], fid)
            self.assertEqual(self.git(repo, "rev-parse", "--verify", info["head_sha"] + "^{commit}").strip(), info["head_sha"], fid)
            changed = self.git(repo, "diff", "--name-only", info["base_sha"] + "..." + info["head_sha"]).split()
            self.assertTrue(changed, "empty diff for " + fid)


class GoldNotVisibleTest(FixtureSet):
    """Acceptance check 3: no gold text appears in any target-visible file."""

    def test_no_gold_note_appears_in_the_target_workspace(self):
        for fid, info in self.built.items():
            notes = [f["note"] for f in bf.load_gold(fid)["findings"]]
            for rel, text in self.visible_files(info["repo"]):
                for note in notes:
                    self.assertNotIn(note, text, "%s leaks gold text into %s" % (fid, rel))

    def test_no_owner_identifiers_in_fixtures(self):
        for fid in bf.fixture_ids():
            for rel in bf._files_under(os.path.join(bf.FIXTURES, fid)):
                with open(os.path.join(bf.FIXTURES, fid, rel), encoding="utf-8") as handle:
                    text = handle.read()
                self.assertNotIn("rpmessner", text, fid + "/" + rel)
                self.assertNotIn("/home/", text, fid + "/" + rel)
        for fid, info in self.built.items():
            for rel, text in self.visible_files(info["repo"]):
                self.assertNotIn("rpmessner", text, fid + "/" + rel)
                self.assertNotIn("/home/", text, fid + "/" + rel)


class ReferencesTest(FixtureSet):
    """Acceptance check 4: every skill reference file is present in the target workspace."""

    def test_every_reference_file_is_in_each_fixture(self):
        refs = [n for n in os.listdir(bf.REFERENCES) if os.path.isfile(os.path.join(bf.REFERENCES, n))]
        self.assertTrue(refs)
        for fid, info in self.built.items():
            for name in refs:
                copy = os.path.join(info["repo"], "references", name)
                self.assertTrue(os.path.isfile(copy), "%s lacks references/%s" % (fid, name))
                with open(copy, "rb") as a, open(os.path.join(bf.REFERENCES, name), "rb") as b:
                    self.assertEqual(a.read(), b.read(), "%s references/%s differs" % (fid, name))


class GoldValidityTest(FixtureSet):
    def test_gold_locations_exist_in_head_and_rules_are_defined_by_the_fixture(self):
        for fid, info in self.built.items():
            head_files = dict(self.visible_files(info["repo"]))
            for finding in bf.load_gold(fid)["findings"]:
                self.assertIn(finding["file"], head_files, fid)
                start, end = scorer._span(finding["lines"])
                line_count = head_files[finding["file"]].count("\n") + 1
                self.assertLessEqual(end, line_count, fid)
                if finding["axis"] == "standards":
                    self.assertTrue(finding["rule"].startswith("STD-"), fid)
                    self.assertIn(finding["rule"] + ":", head_files["AGENTS.md"], fid)
                elif finding["axis"] == "spec":
                    if finding["rule"] != "SCOPE":
                        self.assertIn(finding["rule"] + ":", head_files["spec.txt"], fid)
                else:
                    self.assertTrue(finding["rule"].startswith("RISK-"), fid)

    def test_gold_answers_score_one_and_empty_answers_score_zero(self):
        for fid in bf.fixture_ids():
            findings = bf.load_gold(fid)["findings"]
            answer = "```findings\n" + json.dumps(
                [{k: f[k] for k in ("axis", "rule", "file", "lines")} for f in findings]
            ) + "\n```"
            self.assertEqual(scorer.score(answer, findings)["soft"], 1, fid)
            self.assertEqual(scorer.score("", findings)["soft"], 0, fid)


class SplitShapeTest(FixtureSet):
    def test_three_splits_of_four_with_one_of_each_kind(self):
        by_split = {}
        for fid in bf.fixture_ids():
            spec = bf.load_fixture(fid)
            by_split.setdefault(spec["split"], []).append(spec)
        self.assertEqual(sorted(by_split), ["selection", "test", "train"])
        for split, specs in by_split.items():
            self.assertEqual(len(specs), 4, split)
            clean = [s for s in specs if s["clean_control"]]
            seeded = [s for s in specs if not s["clean_control"]]
            self.assertEqual(len(clean), 1, split)
            self.assertEqual(sorted(bf.load_gold(s["id"])["findings"][0]["axis"] for s in seeded), ["risk", "spec", "standards"], split)

    def test_bug_families_are_disjoint_across_splits(self):
        families = {}
        for fid in bf.fixture_ids():
            spec = bf.load_fixture(fid)
            families.setdefault(spec["bug_family"], set()).add(spec["split"])
        for family, splits in families.items():
            self.assertEqual(len(splits), 1, family)


if __name__ == "__main__":
    unittest.main()
