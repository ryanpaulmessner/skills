#!/usr/bin/env python3
"""Estimate the extra always-on cost of linked skills without listing them."""
import argparse
import os
from pathlib import Path
import subprocess

import check
import link


def house_roots():
    roots = {Path(link.SKILLS).resolve()}
    try:
        listing = subprocess.check_output(
            ["git", "-C", link.ROOT, "worktree", "list", "--porcelain", "-z"],
            stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        return roots
    for field in listing.split(b"\0"):
        if field.startswith(b"worktree "):
            roots.add(Path(os.fsdecode(field.removeprefix(b"worktree "))) / "skills")
    return roots


def checkout_skills(checkout):
    try:
        skills = (Path(checkout) / "skills").resolve(strict=True)
        if skills.is_dir():
            return skills
    except (OSError, RuntimeError):
        pass
    raise argparse.ArgumentTypeError("expected a checkout with a skills directory")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--house-checkout", type=checkout_skills, metavar="DIR", action="append", default=[],
                        help="also exclude the skills directory of this house clone")
    args = parser.parse_args()
    count = tokens = skipped = 0
    house = house_roots()
    house.update(args.house_checkout)
    seen = set()
    codex_home = Path(os.environ.get("CODEX_DOCKET_HOME") or Path.home() / ".codex-docket")
    for target in [*link.TARGETS, codex_home / "skills"]:
        try:
            entries = list(Path(target).iterdir())
        except FileNotFoundError:
            continue
        except OSError:
            skipped += 1
            continue
        for entry in entries:
            try:
                if not entry.is_symlink():
                    continue
                path = Path(os.path.realpath(entry / "SKILL.md"))
                if house.intersection(path.parents) or path in seen:
                    continue
                seen.add(path)
                fm = check.front_matter(path) if path.is_file() else None
            except (OSError, UnicodeError):
                fm = None
            if not fm or not fm.get("name") or not fm.get("description"):
                skipped += 1
                continue
            count += 1
            tokens += check.always_on_tokens(fm["name"], fm)
    print(f"Extra linked skills: {count}, always-on ~{tokens} tokens, skipped {skipped}")


if __name__ == "__main__":
    main()
