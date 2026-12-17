"""Resolve the GitHub repository from Git's effective origin URLs."""
import os
import re
import subprocess


def origin_repo(cwd='.', *, push=False):
    if os.environ.get('GH_HOST', 'github.com').lower() != 'github.com':
        raise ValueError('expected GitHub.com for origin')
    args = ['git', 'remote', 'get-url']
    if push:
        args.append('--push')
    raw = subprocess.check_output([*args, '--all', 'origin'], cwd=cwd, stderr=subprocess.PIPE)
    url = os.fsdecode(raw).removesuffix('\n').removesuffix('/').removesuffix('.git')
    match = re.fullmatch(r'(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)'
                         r'([A-Za-z0-9][A-Za-z0-9_-]*)/([A-Za-z0-9_.-]+)', url)
    if not match or match[2] in ('.', '..'):
        raise ValueError('expected a single supported GitHub origin URL')
    return f'{match[1]}/{match[2]}'
