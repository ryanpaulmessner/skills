#!/usr/bin/env python3
"""Build the code-review fixtures as tiny git repositories (spec decision 3). Python 3.9+.

Each fixtures/<id>/ holds fixture.json, base/ and head/. The builder writes common/ (standards and request),
the skill's references/ copy, and base/ into a fresh repository and commits it; then it lays head/ over that
(and removes the paths listed in "delete") and commits again. Commit metadata is fixed, so the SHAs are stable.

Gold labels live in gold/ and are never copied into a repository. manifest.json freezes the SHA-256 of each
fixture's source and gold file, and the base and head SHAs. `--freeze` rewrites it; do that only before a seed run.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FIXTURES = os.path.join(HERE, "fixtures")
GOLD = os.path.join(HERE, "gold")
COMMON = os.path.join(HERE, "common")
REFERENCES = os.path.join(ROOT, "skills", "code-review", "references")
MANIFEST = os.path.join(HERE, "manifest.json")

GIT_ENV = dict(
    os.environ,
    GIT_AUTHOR_NAME="fixture-builder",
    GIT_AUTHOR_EMAIL="fixture@example.invalid",
    GIT_COMMITTER_NAME="fixture-builder",
    GIT_COMMITTER_EMAIL="fixture@example.invalid",
    GIT_AUTHOR_DATE="2026-12-19T00:00:00+0000",
    GIT_COMMITTER_DATE="2026-12-19T00:00:00+0000",
)


def fixture_ids():
    return sorted(d for d in os.listdir(FIXTURES) if os.path.isdir(os.path.join(FIXTURES, d)))


def load_fixture(fixture_id):
    with open(os.path.join(FIXTURES, fixture_id, "fixture.json"), encoding="utf-8") as handle:
        return json.load(handle)


def load_gold(fixture_id):
    with open(os.path.join(GOLD, fixture_id + ".json"), encoding="utf-8") as handle:
        return json.load(handle)


def _files_under(root):
    found = []
    for dirpath, _, names in os.walk(root):
        for name in names:
            full = os.path.join(dirpath, name)
            found.append(os.path.relpath(full, root).replace(os.sep, "/"))
    return sorted(found)


def _sha256_bytes(chunks):
    digest = hashlib.sha256()
    for chunk in chunks:
        digest.update(chunk)
    return digest.hexdigest()


def sha256_file(path):
    with open(path, "rb") as handle:
        return _sha256_bytes([handle.read()])


def source_sha256(fixture_id):
    """Hash of every byte the builder reads for this fixture: its folder, plus the shared common/ files."""
    root = os.path.join(FIXTURES, fixture_id)
    chunks = []
    for rel in _files_under(root):
        chunks.append(rel.encode("utf-8") + b"\0")
        with open(os.path.join(root, rel), "rb") as handle:
            chunks.append(handle.read())
    for rel in _files_under(COMMON):
        chunks.append(("common/" + rel).encode("utf-8") + b"\0")
        with open(os.path.join(COMMON, rel), "rb") as handle:
            chunks.append(handle.read())
    return _sha256_bytes(chunks)


def labels_sha256(fixture_id):
    return sha256_file(os.path.join(GOLD, fixture_id + ".json"))


def _git(repo, *args):
    result = subprocess.run(
        ["git", "-C", repo, "-c", "commit.gpgsign=false", *args],
        env=GIT_ENV,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
    )
    return result.stdout.strip()


def _copy_files(src_root, dst_root, prefix=""):
    for rel in _files_under(src_root):
        target = os.path.join(dst_root, prefix, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(os.path.join(src_root, rel), target)


def build(fixture_id, out_dir):
    """Build one fixture into out_dir/<id>. Returns its repo path and base/head SHAs."""
    spec = load_fixture(fixture_id)
    repo = os.path.join(out_dir, fixture_id)
    os.makedirs(repo)
    _git(repo, "init", "-q")

    _copy_files(COMMON, repo)
    _copy_files(REFERENCES, repo, prefix="references")
    _copy_files(os.path.join(FIXTURES, fixture_id, "base"), repo)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base: " + spec["id"])
    base_sha = _git(repo, "rev-parse", "HEAD")

    for rel in spec.get("delete", []):
        os.remove(os.path.join(repo, rel))
    _copy_files(os.path.join(FIXTURES, fixture_id, "head"), repo)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "head: " + spec["title"])
    head_sha = _git(repo, "rev-parse", "HEAD")
    return {"repo": repo, "base_sha": base_sha, "head_sha": head_sha}


def build_all(out_root):
    return {fid: build(fid, out_root) for fid in fixture_ids()}


def _entry(fixture_id, built):
    spec = load_fixture(fixture_id)
    return {
        "split": spec["split"],
        "bug_family": spec["bug_family"],
        "clean_control": spec["clean_control"],
        "base_sha": built["base_sha"],
        "head_sha": built["head_sha"],
        "source_sha256": source_sha256(fixture_id),
        "labels_sha256": labels_sha256(fixture_id),
    }


def freeze():
    """Build every fixture into a temp dir and write manifest.json. Run only before a seed run."""
    tmp = tempfile.mkdtemp(prefix="code-review-freeze-")
    try:
        built = build_all(tmp)
        manifest = {"version": 1, "fixtures": {fid: _entry(fid, built[fid]) for fid in fixture_ids()}}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    with open(MANIFEST, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return manifest


def load_manifest():
    with open(MANIFEST, encoding="utf-8") as handle:
        return json.load(handle)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", help="build every fixture into this directory and print the SHAs")
    parser.add_argument("--freeze", action="store_true", help="rewrite manifest.json from the current fixtures")
    args = parser.parse_args(argv)
    if args.freeze:
        manifest = freeze()
        print("wrote %s (%d fixtures)" % (MANIFEST, len(manifest["fixtures"])))
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        for fid, info in sorted(build_all(args.out).items()):
            print("%s %s %s" % (fid, info["base_sha"], info["head_sha"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
