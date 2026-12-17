#!/usr/bin/env python3
"""Estimate the extra always-on cost of linked skills without listing them."""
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


def main():
    count = tokens = skipped = 0
    house = house_roots()
    seen = set()
    for target in link.TARGETS:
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
