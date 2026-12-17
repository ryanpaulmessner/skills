"""Pi destination checks (Python 3.9+). Never evaluate shell input or interpret file contents."""
import errno
from functools import cache
import json
import os
from pathlib import Path
import re
import runpy
import stat
import subprocess
import sys


REFUSAL = "Only the docket window writes approvals. The owner approves on docket's Pull requests tab."
STORE = Path('docket/approvals')


@cache
def common(directory):
    # A calling commit hook may have exported its own Git checkout.
    result = subprocess.run(['git', '-C', directory, 'rev-parse', '--path-format=absolute', '--git-common-dir'],
                            env={**{k: v for k, v in os.environ.items() if not k.startswith('GIT_')}, 'LC_ALL': 'C'},
                            stdin=subprocess.DEVNULL, capture_output=True, timeout=3, text=True)
    if result.returncode == 128 and result.stderr.startswith('fatal: not a git repository'):
        return None
    result.check_returncode()
    if not Path(result.stdout.rstrip('\n')).is_absolute():
        raise ValueError
    return Path(result.stdout.rstrip('\n')).resolve(strict=True)


@cache
def resolve(path):
    # Resolve the nearest existing ancestor strictly. A dangling link is not a
    # missing name: follow its destination before reattaching the rest of the tail.
    try:
        return path.resolve(strict=True)
    except FileNotFoundError:
        if path == path.parent:
            raise
    parent = resolve(path.parent)
    if path.name == '..':
        return parent.parent
    entry = parent / path.name
    try:
        mode = entry.lstat().st_mode
    except FileNotFoundError:
        return entry
    if stat.S_ISLNK(mode):
        return resolve(parent / os.readlink(entry))
    return entry


def targets(path):
    yield Path(os.path.normpath(path))
    yield resolve(path)
    # mv/rm can replace the last link rather than follow it.
    yield resolve(path.parent) / path.name


def protect(path):
    for target in targets(path):
        if target.is_relative_to(data / STORE) or target.is_relative_to(resolve(data / STORE)):
            sys.exit(REFUSAL)
        for folder in (target, *target.parents):
            if folder.name != 'approvals' or folder.parent.name != 'docket':
                continue
            base = folder.parent.parent
            parent = target.parent
            while not parent.is_dir() and parent != parent.parent:
                parent = parent.parent
            if common(parent) == base or base.name == '.git':
                sys.exit(REFUSAL)


def word(parts):
    text = ''
    for part in parts:
        kind = part['Type']
        if kind == 'DblQuoted':
            text += word(part.get('Parts', []))
        elif kind == 'SglQuoted':
            text += part.get('Value', '')
        elif kind == 'Lit':
            text += re.sub(r'\\(.)', r'\1', part['Value'].replace('\\\n', ''))
        elif kind == 'ParamExp':
            name = part['Param']['Value']
            text += os.getenv(name, '$' + name)
        else:
            text += '$?'  # unknown substitution, never execute it
    return text


def shell(command, cwd):
    # As in block-dangerous-shell.sh, visit every simple command, including nested
    # substitutions and pipelines. Redirects belong to statements, not CallExpr.
    for dialect in ('bash', 'zsh'):
        try:
            tree = subprocess.check_output(['shfmt', '-ln', dialect, '--to-json'], input=command,
                                           text=True, cwd=HOOK.parent, timeout=3, stderr=subprocess.DEVNULL)
            break
        except subprocess.CalledProcessError:
            if dialect == 'zsh':
                raise

    directories = {cwd}

    def operand(value):
        if not value:
            return
        if '$' in value and 'docket/approvals' in value:
            sys.exit(REFUSAL)
        if value.startswith('~/'):
            value = str(Path.home() / value[2:])
        for directory in directories:
            try:
                protect(directory / value)
            except OSError as error:
                # Arguments include prose and programs which cannot be pathnames.
                if error.errno not in (errno.ENAMETOOLONG, errno.ENOTDIR) or 'docket/approvals' in value:
                    raise

    def program(source):
        for match in re.finditer(r'''(['"`])([^'"`]+)\1''', source):
            operand(match[2])
        if 'docket/approvals' in source:
            sys.exit(REFUSAL)

    def visit(node):
        for redirect in node.get('Redirs', []):
            if 'Hdoc' in redirect:
                program(word(redirect['Hdoc'].get('Parts', [])))
            # Some shfmt releases emit numeric tokens whose values vary by version.
            # Check every possible destination in that format, never guess token IDs.
            op = redirect['Op']
            if type(op) is int or '>' in op:
                operand(word(redirect['Word']['Parts']))
        if node.get('Type') != 'CallExpr':
            return node
        args = [word(arg['Parts']) for arg in node.get('Args', [])]
        for assignment in node.get('Assigns', []):
            operand(word(assignment.get('Value', {}).get('Parts', [])))
        if not args or os.path.basename(args[0]) in ('cat', 'ls', 'jq'):
            return node
        if args[0] in ('cd', 'pushd'):
            dest = args[-1] if len(args) > 1 else '~'
            # Keep the prior cwd too: cd may be conditional or in a subshell.
            directories.update({d / Path(dest).expanduser() for d in directories})
            if len(directories) > 64:
                raise ValueError
            return node
        shells = {'sh', 'bash', 'zsh', 'dash', 'ksh'}
        for index, arg in enumerate(args[1:], 1):
            if (re.fullmatch('-[a-zA-Z]*c', args[index - 1])
                    and any(os.path.basename(a) in shells for a in args[:index - 1])):
                for directory in directories:
                    shell(arg, directory)
                continue
            if any(quote in arg for quote in "'\"`"):
                program(arg)
            if arg.startswith('-t'):
                operand(arg[2:])
            if '=' in arg:
                operand(arg.split('=', 1)[1])
            operand(arg)
        return node

    if json.loads(tree, object_hook=visit).get('Type') != 'File':
        raise ValueError


try:
    HOOK = Path(sys.argv[1]).resolve()
    data = Path(os.getenv('XDG_DATA_HOME', ''))
    if not data.is_absolute():
        data = Path.home() / '.local/share'
    request = json.load(sys.stdin)
    cwd = Path(request['cwd'])
    if 'command' in request:
        shell(request['command'], cwd)
    else:
        raw = cwd / request['path']
        path = Path(os.path.normpath(raw))
        protect(path)
        if raw != path:
            protect(raw)
        try:
            runpy.run_path(str(HOOK))['file_write'](path, cwd)
        except ValueError:
            sys.exit('Docket: ask the owner through a docket question.')
except Exception as error:
    # The tool displays stderr verbatim. Block on checker failures without a traceback.
    sys.exit(f'Could not verify shell destinations or file path: {type(error).__name__}: {error}')
print('allow')
