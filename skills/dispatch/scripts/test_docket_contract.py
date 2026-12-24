"""Exercise the declaration CLI with Docket's v1 contract on PATH."""
import ast
from collections import defaultdict
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('docket_contract.py')
# Docket b590a073 plus the row identities required by ranked slot redemption.
V1 = '''{
  "version": 1,
  "pickup_values": [
    "build_blocked", "build_error", "building", "granted", "held", "in_review", "map",
    "needs_design", "turn_ended", "unclaimed", "waiting_for_slot", "waiting_for_undo", "waiting_on_you"
  ],
  "launcher_fields": {
    "ready --go": ["hold", "id", "labels", "pickup", "stale_claim", "status", "title", "why"],
    "capacity": ["granted", "ids", "launching", "next", "remaining", "running", "status", "waiting"],
    "capacity.granted[]": ["admission", "expires", "id", "job", "ticket"],
    "capacity.granted[].admission": ["id", "target", "tip"],
    "capacity.launching[]": ["admission", "id", "ticket"],
    "capacity.launching[].admission": ["id"],
    "capacity.waiting[]": ["job", "ticket"],
    "slot ask": ["state"],
    "slot redeem": ["launch", "state", "ticket"],
    "slot redeem.launch": ["admission", "id", "job", "ticket"],
    "slot redeem.launch.admission": ["id", "target", "tip"],
    "slot redeem --self": ["admission", "id", "job", "state", "ticket"],
    "slot redeem --self.admission": ["id", "target", "tip"],
    "stalled": ["board", "finished_epics", "go_outside_queue", "needs_attention", "needs_design",
                "parked_holds", "skipped", "skipped_builds", "stale_holds", "tickets", "unreported",
                "unreported_reason"],
    "stalled.finished_epics[]": ["children", "id"],
    "stalled.go_outside_queue[]": ["id"],
    "stalled.needs_attention[]": ["id"],
    "stalled.needs_design[]": ["id"],
    "stalled.parked_holds.*": ["parked_repo", "ready_to_resume"],
    "stalled.skipped_builds[]": ["id"],
    "stalled.stale_holds[]": ["id", "other_open_ask", "pull_request_is_the_ask", "reason"],
    "stalled.tickets[]": ["accounted", "id"],
    "stalled.tickets[].accounted": ["kind", "reason", "root", "terminal", "why"],
    "stalled.unreported[]": ["id", "report"]
  }
}'''


def fake_docket(root):
    docket = root / 'docket'
    docket.write_text(f'#!{sys.executable}\nimport os, sys\n'
                      'assert sys.argv[1:] == ["contract", "--json"], sys.argv\n'
                      'print(os.environ["TEST_DOCKET_CONTRACT"])\n')
    docket.chmod(0o755)
    return dict(os.environ, HOME=str(root / 'home'), XDG_CONFIG_HOME=str(root / 'xdg'),
                PATH=f'{root}{os.pathsep}{os.environ["PATH"]}', TEST_DOCKET_CONTRACT=V1)


class ContractCLI(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.env = fake_docket(root)
        self.home = root / 'home'
        self.home.mkdir()
        self.folder = self.home / '.config/docket/consumer-contract'
        self.declaration = self.folder / 'launcher.json'
        self.xdg = root / 'xdg'
        self.contract = json.loads(V1)

    def run_cli(self, mode, script=SCRIPT):
        return subprocess.run([sys.executable, script, mode], text=True, capture_output=True,
                              env=dict(self.env, TEST_DOCKET_CONTRACT=json.dumps(self.contract)))

    def test_declare_writes_v1_to_dockets_home_relative_path(self):
        result = self.run_cli('declare')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.declaration.is_file(), f'missing {self.declaration}')
        declaration = json.loads(self.declaration.read_text())
        executable = SCRIPT.with_name('coordinator-start').resolve(strict=True)
        # Docket's LauncherDeclaration: positive integer version, explicit true,
        # absolute existing file which can be canonicalized, no unknown fields.
        self.assertEqual(declaration, {'version': 1, 'issue_chat': True, 'executable': str(executable)})
        self.assertIs(type(declaration['version']), int)
        self.assertIs(declaration['issue_chat'], True)
        path = Path(declaration['executable'])
        self.assertTrue(path.is_absolute() and path.is_file())
        self.assertEqual(path.resolve(strict=True), path)
        self.assertFalse(self.xdg.exists())

    def test_missing_or_unsupported_launcher_disables_issue_chat(self):
        script = self.home.parent / SCRIPT.name
        shutil.copyfile(SCRIPT, script)
        launcher = script.with_name('coordinator-start')
        for help_text in (None, '  --issue-other TICKET\n'):
            with self.subTest(help_text=help_text):
                if help_text is not None:
                    launcher.write_text(f'#!{sys.executable}\nprint({help_text!r})\n')
                    launcher.chmod(0o755)
                result = self.run_cli('declare', script)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('issue chat not declared', result.stderr)
                self.assertEqual(self.declaration.read_text().strip(), '{"version":1,"issue_chat":false}')

    def test_check_is_read_only(self):
        result = self.run_cli('check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.folder.exists())
        self.assertFalse(self.xdg.exists())

    def test_unknown_pickup_refuses_declaration(self):
        self.contract['pickup_values'].append('not_a_pickup')
        self.assert_refused('unknown pickup value(s): not_a_pickup')

    def test_unlisted_field_refuses_declaration(self):
        self.contract['launcher_fields']['capacity.waiting[]'].remove('job')
        self.assert_refused('capacity.waiting[]: missing field(s): job')

    def test_admission_identity_does_not_cover_grant_or_redemption_identity(self):
        for path in ('capacity.granted[]', 'capacity.launching[]', 'slot redeem.launch', 'slot redeem --self'):
            with self.subTest(path=path):
                self.contract = json.loads(V1)
                self.contract['launcher_fields'][path].remove('id')
                self.assert_refused(f'{path}: missing field(s): id')

    def test_missing_stalled_build_fields_refuse_declaration(self):
        del self.contract['launcher_fields']['stalled.skipped_builds[]']
        self.assert_refused('stalled.skipped_builds[]: missing field(s): id')

    def test_unknown_version_refuses_declaration(self):
        self.contract['version'] = 2
        self.assert_refused('unsupported contract version 2')

    def assert_refused(self, diagnosis):
        result = self.run_cli('declare')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(diagnosis, result.stderr)
        self.assertFalse(self.folder.exists())


def strings(node):
    return {child.value for child in ast.walk(node)
            if isinstance(child, ast.Constant) and isinstance(child.value, str)}


def wire_reads(tree, **roots):
    """Scan literal subscripts, get() and membership on known Docket response variables."""
    def read(node):
        if isinstance(node, ast.Subscript):
            return node.value, node.slice
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == 'get' and node.args):
            return node.func.value, node.args[0]
        if (isinstance(node, ast.Compare) and len(node.ops) == 1
                and isinstance(node.ops[0], (ast.In, ast.NotIn))):
            return node.comparators[0], node.left
        return None, None

    def path(node):
        if isinstance(node, ast.Name):
            return roots.get(node.id)
        if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
            return path(node.values[0])  # e.g. (capacity or {}).get(...)
        base, key = read(node)
        parent = path(base) if base is not None else None
        if parent and isinstance(key, ast.Constant):
            if type(key.value) is int:
                return parent + '[]'
            if isinstance(key.value, str):
                return f'{parent}.{key.value}'
        return None

    for node in ast.walk(tree):
        base, key = read(node)
        if isinstance(key, ast.Constant) and isinstance(key.value, str):
            parent = path(base)
            if parent:
                yield parent, key.value


def named_function(tree, name):
    return next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name)


def comprehensions_over(tree, *names):
    return (node for node in ast.walk(tree)
            if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp))
            and any(ast.unparse(gen.iter) in names for gen in node.generators))


def redemption_reads(launch):
    redeem = named_function(launch, 'redeem_slot')
    identity = named_function(launch, 'grant_identity')
    for root in ('capacity.granted[]', 'capacity.launching[]'):
        yield from wire_reads(identity, row=root)
    # `context` is reply.launch for a terminal, but the reply itself for --self.
    for context in ('slot redeem.launch', 'slot redeem --self'):
        yield from wire_reads(redeem, context=context, checked=context + '.admission')
        yield from wire_reads(identity, row=context)
        yield from wire_reads(identity, row=context + '.admission')
    for node in redeem.body:
        if isinstance(node, ast.If) and ast.unparse(node.test) == 'as_self':
            for statement in node.body:
                yield from wire_reads(statement, reply='slot redeem --self')
            for statement in node.orelse:
                yield from wire_reads(statement, reply='slot redeem')
        else:
            for command in ('slot redeem', 'slot redeem --self'):
                yield from wire_reads(node, reply=command)


def stalled_reads(board, launch):
    main = named_function(board, 'main')
    tickets = 'stalled.tickets[]'
    accounted = tickets + '.accounted'
    yield from wire_reads(main, report='stalled', state=accounted)
    yield from wire_reads(named_function(board, 'stopped_builds'), report='stalled', row=tickets,
                          state=accounted, note='stalled.skipped[]')
    yield from wire_reads(named_function(launch, 'stopped_advice'), report='stalled', row=tickets)
    yield from wire_reads(named_function(launch, 'check_round_pickup'), stalled=tickets)
    for node in comprehensions_over(named_function(launch, 'start'), 'stalled'):
        yield from wire_reads(node, row=tickets)
    for node in comprehensions_over(main, 'stalled_rows'):
        yield from wire_reads(node, row=tickets)
    for node in comprehensions_over(main, 'parked.items()', 'parked.values()'):
        yield from wire_reads(node, row='stalled.parked_holds.*')
    # go-state validates the same row fields for each entry in `keys`, then
    # copies selected legacy accounted fields with a dynamic subscript.
    for node in ast.walk(main):
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == 'keys':
            for key in ast.literal_eval(node.value):
                yield 'stalled', key
                for check in comprehensions_over(main, 'report[k]'):
                    yield from wire_reads(check, row=f'stalled.{key}[]')
        if isinstance(node, ast.DictComp) and ast.unparse(node.value) == 'state[k]':
            for key in ast.literal_eval(node.generators[0].iter):
                yield accounted, key
    holds = named_function(board, 'board_limit_holds')
    yield from wire_reads(holds, report='stalled', state=accounted)
    for node in ast.walk(holds):
        if isinstance(node, ast.For) and ast.unparse(node.target) == 'row':
            source = 'stalled.stale_holds[]' if isinstance(node.iter, ast.Subscript) else tickets
            yield from wire_reads(node, row=source)
    for node in comprehensions_over(holds, "report['unreported']"):
        yield from wire_reads(node, row='stalled.unreported[]')
    yield from wire_reads(named_function(board, 'has_newer_review_file'), row='stalled.unreported[]')
    for name in ('emit', 'research_send_backs'):
        for node in comprehensions_over(named_function(board, name), 'reports'):
            yield from wire_reads(node, row='stalled.unreported[]')


def launcher_fields(board, launch):
    ready, granted, launching = 'ready --go', 'capacity.granted', 'capacity.launching'
    board_ready = next(node for node in ast.walk(named_function(board, 'main'))
                       if isinstance(node, ast.For)
                       and ast.unparse(node.iter).startswith("ticket_rows('ready', '--go'"))
    # Both functions also read other sources into `row`. Select by the input iterable.
    ready_exprs = comprehensions_over(named_function(launch, 'start'), 'ready', 'rows')
    waiting_exprs = comprehensions_over(named_function(board, 'emit'), 'waiting')
    reads = [wire_reads(board, capacity='capacity'),
             wire_reads(launch, capacity='capacity', grant=granted + '[]', launches=launching),
             wire_reads(board_ready, row=ready),
             wire_reads(named_function(board, 'is_map'), row=ready),
             wire_reads(named_function(launch, 'check_round_pickup'), ready=ready),
             wire_reads(named_function(launch, 'slot_ask'), reply='slot ask'),
             wire_reads(named_function(launch, 'grant_for'), row=granted + '[]',
                        matches=granted, grants=granted),
             wire_reads(named_function(launch, 'prepare_slot'), row=granted + '[]'),
             wire_reads(named_function(launch, 'check_launching'), row=launching + '[]'),
             wire_reads(named_function(launch, 'redeem'), row=launching + '[]'),
             redemption_reads(launch), stalled_reads(board, launch),
             wire_reads(named_function(launch, 'repin'), pin=granted + '[].admission'),
             wire_reads(named_function(launch, 'redeem_slot'), pin=granted + '[].admission'),
             *(wire_reads(node, row=ready) for node in ready_exprs),
             *(wire_reads(node, row='capacity.waiting[]') for node in waiting_exprs)]
    fields = defaultdict(set)
    for stream in reads:
        for command, key in stream:
            fields[command].add(key)
    return fields


def launcher_pickups(board, launch):
    values = set()
    for node in ast.walk(board):
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == 'PICKUPS'
                                                for target in node.targets):
            values.update(strings(node.value))
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == 'NATIVE_STOP'
                                                for target in node.targets):
            for value in node.value.values:
                values.update(strings(value))
    allowed = next(node.value for node in ast.walk(named_function(launch, 'check_round_pickup'))
                   if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == 'allowed')
    values.update(key.value for key in allowed.keys)
    for tree in (board, launch):
        for node in ast.walk(tree):
            if isinstance(node, ast.Compare):
                operands = [node.left, *node.comparators]
                if any(ast.unparse(value) in ('pickup', 'pickups', "row.get('pickup')", 'queued.values()')
                       for value in operands):
                    for operand in operands:
                        if not isinstance(operand, ast.Call):
                            values.update(strings(operand))
            if (isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
                    and any(ast.unparse(target) == 'pickup' for target in node.targets)):
                values.update(strings(node.value))
    return values


class ContractSource(unittest.TestCase):
    def setUp(self):
        self.board = ast.parse(SCRIPT.with_name('go-state.py').read_text())
        self.launch = ast.parse(SCRIPT.with_name('launch.py').read_text())

    def test_declares_fields_read_by_board_and_launcher(self):
        from docket_contract import LAUNCHER_FIELDS

        self.maxDiff = None
        self.assertEqual(dict(launcher_fields(self.board, self.launch)), LAUNCHER_FIELDS)

    def test_declares_pickups_handled_by_board_and_launcher(self):
        from docket_contract import PICKUP_VALUES

        self.assertEqual(launcher_pickups(self.board, self.launch), PICKUP_VALUES)


if __name__ == '__main__':
    unittest.main()
