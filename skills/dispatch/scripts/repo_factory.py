#!/usr/bin/env python3
"""Read a tracked repo's factory file: which repo it is and its local differences from the shared factory.

The file is `.factory/imports/house.yaml` in the repo's main checkout, an OFS 0.2.0 import file
(docs/specs/factory.md, decision 2). A repo without one runs on the shared factory alone.

Usage: repo_factory.py [--require] [CHECKOUT_OR_FILE]   (default: the current directory)
"""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import NamedTuple, Optional, Tuple

REPO = Path(__file__).resolve().parents[3]
FACTORY_DIR = REPO / 'factory'
_CHECKS = str(REPO / 'scripts')
if _CHECKS not in sys.path:
    sys.path.append(_CHECKS)
import check_factory  # noqa: E402

REPO_FILE = Path(check_factory.REPO_FILE)
GITHUB_RE = re.compile(r'^(?:git@github\.com:|ssh://git@github\.com/|https://github\.com/)'
                       r'([^/]+)/([^/]+?)(?:\.git)?/?$')


class RepoFactory(NamedTuple):
    path: Path
    owner: str
    name: str
    differences: Tuple[Tuple[str, str], ...]  # (stage, note), in file order


def factory_dir():
    return Path(os.getenv('DISPATCH_FACTORY_DIR') or FACTORY_DIR)


def remote_names(checkout):
    """Repository names of the checkout's GitHub remotes (origin, upstream, ...); empty when none."""
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    result = subprocess.run(['git', '-C', str(checkout), 'config', '--get-regexp', r'^remote\..*\.url$'],
                            capture_output=True, text=True, env=env)
    names = set()
    for line in result.stdout.splitlines() if result.returncode == 0 else ():
        match = GITHUB_RE.match(line.partition(' ')[2].strip())
        if match:
            names.add(match.group(2))
    return names


def read(path, *, checkout=None):
    """Validate one factory file; with a checkout, it must also name that checkout's origin."""
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'repo factory file {path}: not a regular file')
    data, errors = check_factory.check_repo_file(str(path), str(factory_dir()))
    if errors:
        raise ValueError(f'repo factory file {path} is invalid:\n  ' + '\n  '.join(errors))
    house = data['x-house']
    owner, name = house['repo']['owner'], house['repo']['name']
    # By name, not owner: a fork's origin (another owner, as on work_mac) still names the same repo.
    remotes = remote_names(checkout) if checkout is not None else set()
    if remotes and name not in remotes:
        raise ValueError(f'repo factory file {path} names {owner}/{name}, '
                         f'but this checkout\'s GitHub remotes are {", ".join(sorted(remotes))}')
    differences = tuple((item['stage'], item['note']) for item in house['differences'])
    return RepoFactory(path, owner, name, differences)


def load(checkout) -> Optional[RepoFactory]:
    """The checkout's factory file, or None when it has none (the shared factory alone applies)."""
    path = Path(checkout) / REPO_FILE
    if not os.path.lexists(path):
        return None
    return read(path, checkout=Path(checkout))


def render(found):
    lines = [f'Repo: {found.owner}/{found.name} ({found.path})']
    if not found.differences:
        lines.append('Differences: none; follow the shared factory.')
    for stage, note in found.differences:
        lines.append(f'- {stage}: {note}')
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--require', action='store_true', help='fail when the checkout has no factory file')
    parser.add_argument('target', nargs='?', type=Path, default=Path('.'))
    args = parser.parse_args(argv)
    try:
        if args.target.is_dir():
            found = load(args.target.resolve())
            if found is None:
                where = args.target.resolve() / REPO_FILE
                if args.require:
                    raise ValueError(f'missing repo factory file {where}')
                print(f'No repo factory file at {where}; follow the shared factory alone.')
                return 0
        else:
            found = read(args.target)
    except ValueError as exc:
        print(f'repo_factory: {exc}', file=sys.stderr)
        return 1
    print(render(found))
    return 0


if __name__ == '__main__':
    sys.exit(main())
