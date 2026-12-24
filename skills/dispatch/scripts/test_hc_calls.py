"""Inventory literal executable argv in Dispatch and house-guard (not mocks or prose)."""

import ast
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
import shlex
import unittest


ROOT = Path(__file__).resolve().parents[3]
SPEC = spec_from_file_location('hc_contract', Path(__file__).with_name('hc-contract.py'))
CONTRACT = module_from_spec(SPEC)
SPEC.loader.exec_module(CONTRACT)


def literal(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr) and node.values and isinstance(node.values[0], ast.Constant):
        return node.values[0].value
    return ''  # dynamic positional value


def argv_variants(args, scope):
    """Expand local list spreads/conditionals only up to hc's option terminator."""
    if not args:
        yield []
        return
    head, *tail = args
    if isinstance(head, ast.Starred):
        for nodes in spread(head.value, scope):
            yield from argv_variants([*nodes, *tail], scope)
    else:
        for value in ([literal(head.body), literal(head.orelse)] if isinstance(head, ast.IfExp)
                      else [literal(head)]):
            if value == '--':
                yield [value]
            else:
                for suffix in argv_variants(tail, scope):
                    yield [value, *suffix]


def spread(node, scope):
    if isinstance(node, (ast.List, ast.Tuple)):
        yield node.elts
    elif isinstance(node, ast.IfExp):
        yield from spread(node.body, scope)
        yield from spread(node.orelse, scope)
    elif isinstance(node, ast.Name):
        # E.g. coordinator-start's history selection and locally assembled labels.
        bindings = [item.value for item in scope if isinstance(item, ast.Assign)
                    and any(isinstance(target, ast.Name) and target.id == node.id
                            for target in item.targets)]
        if len(bindings) != 1:
            raise ValueError(f'cannot resolve hc argv spread *{node.id}')
        additions = [item for item in scope if isinstance(item, ast.Call)
                     and isinstance(item.func, ast.Attribute) and isinstance(item.func.value, ast.Name)
                     and item.func.value.id == node.id and item.func.attr in ('append', 'extend')]
        variants = list(spread(bindings[0], ()))
        for item in additions:
            extra = [item.args[0]] if item.func.attr == 'append' else [ast.Starred(value=item.args[0])]
            variants += [nodes + extra for nodes in variants]
        yield from variants
    else:
        raise ValueError('cannot resolve hc argv spread; use literal options')


def shell_argv(command):
    if command == 'hc' or command.startswith(('hc ', 'hc\t')):
        return shlex.split(command)[1:]
    return None


def python_calls(source):
    def scope_calls(root):
        def local_nodes(node):
            yield node
            for child in ast.iter_child_nodes(node):
                if not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    yield from local_nodes(child)
                else:
                    yield child

        scope = list(local_nodes(root))
        for node in scope:
            if node is not root and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                yield from scope_calls(node)
                continue
            if isinstance(node, (ast.List, ast.Tuple)):
                args = node.elts
            elif isinstance(node, ast.Call):
                args = node.args
                if (args and isinstance(node.func, ast.Attribute)
                        and isinstance(node.func.value, ast.Name)
                        and node.func.value.id in ('os', 'subprocess')):
                    try:
                        shell = shell_argv(literal(args[0]))
                    except ValueError:
                        yield node.lineno, 'cannot resolve hc shell command; use a literal argv'
                    else:
                        if shell is not None:
                            yield node.lineno, shell
            else:
                continue
            if len(args) < 2 or literal(args[0]) != 'hc':
                continue
            try:
                for argv in argv_variants(args[1:], scope):
                    yield node.lineno, argv
            except ValueError as exc:
                yield node.lineno, str(exc)

    yield from scope_calls(ast.parse(source))


# A small token scan for TS argv literals; comments and strings (including
# command examples embedded in templates) are tokens, never parsed as code.
TS_TOKEN = re.compile(r'''//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`|\.\.\.|[\w$]+|[^\s]''')


def ts_string(token):
    return token[1:-1] if token.startswith(('"', "'", '`')) else ''


def ts_arguments(tokens, start):
    """Collect top-level arguments until the containing call/array closes."""
    arg, depth = [], 0
    for token in tokens[start:]:
        if depth == 0:
            if token in (']', ')', '}'):
                if arg:
                    yield arg
                return
            if token == ',':
                yield arg
                arg = []
                continue
        if token in ('[', '(', '{'):
            depth += 1
        elif token in (']', ')', '}'):
            depth -= 1
        arg.append(token)


def ts_calls(source):
    matches = [m for m in TS_TOKEN.finditer(source) if not m[0].startswith(('//', '/*'))]
    tokens = [m[0] for m in matches]
    for i in range(1, len(tokens) - 1):
        value = ts_string(tokens[i])
        if not value or tokens[i - 1] not in ('[', '('):
            continue
        line = source.count('\n', 0, matches[i].start()) + 1
        if i >= 2 and tokens[i - 2:i] in (['exec', '('], ['execSync', '(']) and value != 'hc':
            try:
                shell = shell_argv(value)
            except ValueError:
                yield line, 'cannot resolve hc shell command; use a literal argv'
            else:
                if shell is not None:
                    yield line, shell
        if value != 'hc' or tokens[i + 1] != ',' or i + 2 == len(tokens):
            continue
        # Node/Bun process APIs can take executable and args separately.
        start = i + (3 if tokens[i - 1] == '(' and tokens[i + 2] == '[' else 2)
        argv = []
        for arg in ts_arguments(tokens, start):
            if arg and arg[0] == '...':
                yield line, 'cannot resolve hc argv spread; use literal options'
                break
            value = ts_string(arg[0]) if len(arg) == 1 else ''
            argv.append(value)
            if value == '--':
                break
        yield line, argv


def uncovered_calls(path, source):
    scan = ts_calls if str(path).endswith(('.ts', '.js', '.mts', '.mjs', '.cts', '.cjs')) else python_calls
    problems = set()
    for line, argv in scan(source):
        if isinstance(argv, str):
            problem = argv
        elif not argv or not argv[0]:
            problem = 'cannot resolve hc subcommand; use a literal argv'
        else:
            shape = CONTRACT.call_shape(argv)
            if shape in CONTRACT.COVERED_SHAPES:
                continue
            problem = f'uncovered hc {CONTRACT.describe(shape)}'
        problems.add(f'{path}:{line}: {problem}')
    return sorted(problems)


class HcCallsTest(unittest.TestCase):
    def test_all_house_calls_are_covered(self):
        scripts = ROOT / 'skills/dispatch/scripts'
        guard = ROOT / 'pi/house-guard'
        paths = [*scripts.glob('*.py'), scripts / 'coordinator-start',
                 *(p for p in guard.rglob('*') if p.suffix in ('.py', '.ts', '.js', '.mts', '.mjs', '.cts', '.cjs'))]
        problems = []
        for path in sorted(paths):
            if path.name in ('hc-contract.py', 'test.ts') or path.name.startswith('test_'):
                continue  # contract execution is checked live; the remainder are fixtures
            problems.extend(uncovered_calls(path.relative_to(ROOT), path.read_text()))
        self.assertFalse(problems, '\n' + '\n'.join(problems)
                         + '\nAdd a live probe for each uncovered hc call shape.')

    def test_new_command_is_rejected(self):
        self.assertEqual(uncovered_calls('new.py', 'subprocess.run(["hc", "attach", addr])'),
                         ['new.py:1: uncovered hc attach'])

    def test_new_option_combination_in_a_local_spread_is_rejected(self):
        source = '''def probe():
            options = ['--all'] if history else []
            return output('hc', 'ls', *options, '--json', '--table')
'''
        self.assertEqual(uncovered_calls('new.py', source), [
            'new.py:3: uncovered hc ls --all --json --table',
            'new.py:3: uncovered hc ls --json --table',
        ])

    def test_unprobed_label_count_on_worker_launch_is_rejected(self):
        source = '''def probe():
            return output('hc', 'run', '--bg', '--json', '--parent', parent, '--cwd', cwd,
                          '--label', 'ticket=x', '--label', 'runner.worker=x', '--label', 'runner.round=1',
                          *(['--label', 'scratch=1'] if scratch else []),
                          *(['--label', 'extra=1'] if extra else []), '--', 'env', *run)
'''
        self.assertEqual(uncovered_calls('new.py', source), [
            'new.py:2: uncovered hc run --bg --cwd --json --label --label --label --label --label --parent --',
        ])

    def test_literal_shell_commands_are_also_checked(self):
        self.assertEqual(uncovered_calls('new.py', 'os.system("hc ls --table")'),
                         ['new.py:1: uncovered hc ls --table'])
        self.assertEqual(uncovered_calls('new.ts', 'execSync("hc ls --table");'),
                         ['new.ts:1: uncovered hc ls --table'])

    def test_typescript_process_calls_ignore_comments_and_child_options(self):
        source = '''// spawnSync('hc', ['attach', 'target']);
const sample = `spawnSync('hc', ['attach', 'target']);`;
spawnSync('hc', ['exec', '--', 'child', '--table']);
spawnSync(['hc', 'ls', '--table']);
'''
        self.assertEqual(uncovered_calls('new.ts', source), ['new.ts:4: uncovered hc ls --table'])
