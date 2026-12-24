#!/usr/bin/env python3
"""Run the real `closeout.py approved` and the real merge guard against a fake GitHub
and docket, for every order of world changes between their reads, and list every way
a rule breaks. Exit 0: no rule breaks. Exit 1: a rule breaks. Exit 2: the check itself
could not run or checked nothing.

  VerifiedPin    `approved` prints a merge command only for a verified commit
  ApprovedMerge  a merge the guard lets through lands only on a commit docket allowed
  ExactRecord    both guards take only the exact approval record docket documents
  ExactGates     `approved <ticket>` takes only a passing gates.json for that commit
  ChecksPass     `approved` takes only a check list with no failed or unfinished check
"""
import argparse
from contextlib import redirect_stdout
import io
import itertools
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world as w  # noqa: E402
from world import A, B, NAME, URL  # noqa: E402

RULES = ('VerifiedPin', 'ApprovedMerge', 'ExactRecord', 'ExactGates', 'ChecksPass')
ABSENT = object()


def schedules(run):
    """Call run(pick) once for every sequence of answers pick(n) in range(n) can give."""
    path = []
    while True:
        at = [0]

        def pick(n):
            if at[0] == len(path):
                path.append([0, n])
            at[0] += 1
            return path[at[0] - 1][0]
        yield run(pick)
        while path and path[-1][0] + 1 >= path[-1][1]:
            path.pop()
        if not path:
            return
        path[-1][0] += 1


class Checker:
    def __init__(self, closeout, hook, folder, changes):
        self.closeout, self.hook, self.folder, self.changes = closeout, hook, folder, changes
        self.refusals = (ValueError, KeyError, TypeError, IndexError, OSError, subprocess.SubprocessError,
                         closeout.SYNC['Refused'])  # what closeout.execute reports as refused
        self.found = {}   # (rule, problem) -> world with the fewest changes
        self.counts = {}
        self.parsed = {}

    def report(self, rule, problem, world):
        best = self.found.get((rule, problem))
        if best is None or world.changes < best.changes:
            self.found[rule, problem] = world

    def count(self, row, accepted):
        runs, yes = self.counts.get(row, (0, 0))
        self.counts[row] = runs + 1, yes + bool(accepted)

    # The two real guards, each run once in one world.

    def approved(self, world, ticket):
        """Run closeout.approved. Return the printed merge command, or None when it refuses."""
        w.Patched.world = world
        a = argparse.Namespace(command='approved', ticket=w.TICKET if ticket else None,
                               pull=None if ticket else URL)
        logged = []
        if ticket:
            (self.folder / 'builds' / w.TICKET / 'loop.md').write_text(f'- Tickets: {w.TICKET}\n')
        self.closeout.LAUNCH['factory_step'] = lambda *args, **kw: logged.append((args, kw))
        out = io.StringIO()
        try:
            with redirect_stdout(out):
                self.closeout.approved(a)
        except self.refusals as exc:
            world.trace.append(f'closeout.py approved refuses: {exc}')
            return None, logged
        lines = out.getvalue().splitlines()
        if lines[:1] != [f'approved {URL}'] or len(lines) != 2:
            raise w.Unmodelled(f'approved printed {lines!r}')
        world.trace.append(f'closeout.py approved prints: {lines[1]}')
        return lines[1], logged

    def guard(self, world, command):
        """Run the merge guard on one command. True when it lets the command through."""
        w.Patched.world = world
        world.trace.append(f'an agent runs: {command}')
        try:
            self.hook.checker(command, str(self.folder))(shlex.split(command), False)
        except SystemExit as exc:
            world.trace.append(f'the merge guard refuses: {str(exc.code).splitlines()[0]}')
            return False
        world.trace.append('the merge guard lets it through')
        return True

    # Rules checked for every order of changes.

    def verified_pin(self, ticket):
        mode = 'approved <ticket>' if ticket else 'approved --pull'

        def run(start, pick):
            world = w.World(start, self.folder, pick, self.changes)
            command, logged = self.approved(world, ticket)
            self.count(f'VerifiedPin    {mode}', command)
            if command is None:
                if logged:
                    self.report('VerifiedPin', 'logs the approved stage without printing a command', world)
                return
            for problem in self.pin_problems(world, command, ticket, logged):
                self.report('VerifiedPin', problem, world)
        for start in w.starts():
            for _ in schedules(lambda pick: run(start, pick)):
                pass

    def pin_problems(self, world, command, ticket, logged):
        pin = re.search(r' --match-head-commit ([0-9a-f]{40})(?: |$)', command)
        if not pin:
            yield 'prints a merge command with no full head pin'
            return
        pin = pin[1]
        if pin not in world.was_allowed:
            yield 'pins a commit without an allowing verdict from docket'
        if pin not in world.was_head:
            yield f'pins a commit that was never the head of the open pull request into {w.BASE}'
        if pin not in world.was_green:
            yield 'pins a commit whose checks never passed'
        if ticket and pin not in world.was_gated:
            yield 'pins a commit that gates.json never recorded as passing'
        if ticket and [(args, kw.get('evidence')) for args, kw in logged] != [
                ((w.TICKET, 'approved'), f'{URL} at {pin}')]:
            yield 'logs the approved stage for another commit, or not once'
        if command not in self.parsed:
            try:
                self.parsed[command] = self.hook.target(shlex.split(command)[3:], str(self.folder))
            except ValueError as exc:
                self.parsed[command] = str(exc)
        if self.parsed[command] != (URL, self.folder, pin):
            yield 'prints a command the merge guard reads as another pull request or pin'

    def approved_merge(self):
        forms = (f'gh pr merge {w.NUMBER} --merge --repo {w.OWNER_REPO} --match-head-commit {{}}',
                 f'gh pr merge {URL} --merge --match-head-commit {{}}')

        def run(start, command, pin, pick):
            world = w.World(start, self.folder, pick, self.changes)
            if self.guard(world, command):
                world.merge(pin)
            self.count('ApprovedMerge  gh pr merge, any pin', world.merged)
            if world.merged and world.merged not in world.was_allowed:
                self.report('ApprovedMerge', 'a merge lands without an allowing verdict from docket', world)
        for start, form, pin in itertools.product(w.starts(), forms, w.HEADS):
            for _ in schedules(lambda pick: run(start, form.format(pin), pin, pick)):
                pass

    # Rules checked for every answer in a list, in a world where everything else is in order.

    def one(self, rule, label, exact, setup, *, ticket, guard=False, guard_may_refuse=False):
        good = w.Start((A, True, w.BASE, frozenset({A}), frozenset({A}), A, frozenset(), False, 'open', 'none', None))
        world = w.World(good, self.folder)
        setup(world)
        self.answer_result(rule, label, 'closeout.py approved', self.approved(world, ticket)[0], exact, world)
        if guard:
            world = w.World(good, self.folder)
            setup(world)
            command = f'gh pr merge {w.NUMBER} --merge --repo {w.OWNER_REPO} --match-head-commit {A}'
            self.answer_result(rule, label, 'the merge guard', self.guard(world, command), exact, world,
                               may_refuse=guard_may_refuse)

    def answer_result(self, rule, label, who, accepted, exact, world, *, may_refuse=False):
        self.count(f'{rule:<14} {who}', accepted)
        if accepted and not exact:
            world.trace.insert(1, f'the answer is {label}')
            self.report(rule, f'{who} takes {label}', world)
        if exact and not accepted and not may_refuse:
            raise w.Unmodelled(f'{who} refuses {label}, which {rule} says it should take')

    def exact_record(self):
        fields = dict(
            version=[1, 2, '1', True, 1.0, ABSENT],
            pull=[URL, URL + '0', ABSENT],
            head=[A, B, A[:39], A.upper(), None, ABSENT],
            approved=[True, False, 'true', 1, ABSENT],
            reason=['owner_approved', 'records_only', 'stale', None, ABSENT],
            approved_at=[ABSENT, None, w.AT, 'yesterday', 5],
            note=[ABSENT, 'extra'])
        ok = dict(version=1, pull=URL, head=A, approved=True, reason='owner_approved')
        records = dict(ok, reason='records_only')
        for values in itertools.product(*fields.values()):
            record = {k: v for k, v in zip(fields, values) if v is not ABSENT}
            # 1.0 == 1 and 1 == True in Python: compare the JSON text, not the values.
            core = json.dumps({k: v for k, v in record.items() if k != 'approved_at'}, sort_keys=True)
            # records_only carries no owner time: approved_at is null or absent.
            exact = (core == json.dumps(ok, sort_keys=True) and record.get('approved_at') in (None, w.AT)) \
                or (core == json.dumps(records, sort_keys=True) and record.get('approved_at') is None)
            text = json.dumps(record)
            self.one('ExactRecord', text, exact, lambda world: setattr(world, 'docket_answer', text.encode()),
                     ticket=False, guard=True)
        for reason in w.TYPED_REASONS:
            verdict = dict(ok, reason=reason)
            for change, exact in (({}, True), (dict(approved_at=None), True), (dict(approved_at=w.AT), False),
                                  (dict(head=B), False), (dict(pull=URL + '0'), False),
                                  (dict(approved=False), False), (dict(reason='type_unknown'), False),
                                  (dict(approved_head=B), False)):
                text = json.dumps(dict(verdict, **change))
                for ticket in (False, True):
                    self.one('ExactRecord', text, exact, lambda world: setattr(world, 'docket_answer', text.encode()),
                             ticket=ticket, guard=not ticket)
        carried = dict(ok, reason='approval_carried', approved_head=B, approved_at=w.AT)
        variants = [carried, dict(carried, approved_at=None), {k: v for k, v in carried.items() if k != 'approved_at'}]
        invalid = [dict(carried, approved_head=s) for s in (None, '', B[:39], B.upper(), 'g' * 40, True)]
        invalid += [{k: v for k, v in carried.items() if k != key}
                    for key in ('version', 'pull', 'head', 'approved', 'reason', 'approved_head')]
        invalid += [dict(carried, **change) for change in (
            dict(version=True), dict(pull=URL + '0'), dict(head=B, approved_head=A), dict(head=A.upper()),
            dict(approved=False), dict(approved='true'), dict(approved_at='yesterday'), dict(extra=True))]
        invalid += [dict(record, approved_head=B) for record in (ok, records)]
        invalid += [dict(ok, approved=False, reason=reason, approved_at=None)
                    for reason in ('unrecorded', 'wrong_target', 'work_branch_unresolved')]
        blocked = dict(ok, approved=False, reason='blocked', approved_at=None, blockers=w.BLOCKERS)
        unavailable = dict(ok, approved=False, reason='unavailable', approved_at=None)
        invalid += [blocked, dict(blocked, approved=True), dict(ok, blockers=blocked['blockers'])]
        for record, exact in [(r, True) for r in variants] + [(r, False) for r in invalid]:
            text = json.dumps(record)
            self.one('ExactRecord', text, exact, lambda world: setattr(world, 'docket_answer', text.encode()),
                     ticket=False, guard=True, guard_may_refuse=True)
        twice = json.dumps(dict(ok, approved=False))[:-1] + ', "approved": true}'
        failures = [b'', b'not json', b'[]', b'null', b'\xff', twice.encode(),
                    subprocess.CalledProcessError(1, 'docket'), subprocess.TimeoutExpired('docket', 10),
                    FileNotFoundError('docket'),
                    subprocess.CalledProcessError(1, 'docket', output=json.dumps(blocked).encode()),
                    subprocess.CalledProcessError(1, 'docket', output=json.dumps(unavailable).encode()),
                    subprocess.CalledProcessError(1, 'docket', output=json.dumps(carried).encode())]
        for answer in failures:
            self.one('ExactRecord', repr(answer), False, lambda world: setattr(world, 'docket_answer', answer),
                     ticket=False, guard=True)

    def exact_gates(self):
        good = w.GATES_OK[0]
        tips = [A, B, None, ABSENT]
        gates = [w.GATES_OK, [], [good, dict(good, exit=1)], [dict(good, exit='0')], [dict(good, exit=True)],
                 [dict(good, exit=0.0)], [{k: v for k, v in good.items() if k != 'time'}],
                 [dict(good, command='  ')], [dict(good, exit=None)], ['gate'], 'gates', None, ABSENT]
        texts = []
        for tip, gate in itertools.product(tips, gates):
            record = {k: v for k, v in (('base', 'f' * 40), ('tip', tip), ('gates', gate)) if v is not ABSENT}
            texts.append((json.dumps(record), tip == A and gate is w.GATES_OK))
        timing = ['gate: build 12s', 'gate: total 30s (including slot wait)']
        texts.extend((json.dumps(dict(tip=A, gates=[dict(good, exit=status, timing=timing)])), status == 0)
                     for status in (0, 1))
        texts += [('[]', False), ('not json', False), ('null', False),
                  (json.dumps(dict(tip=B, gates=w.GATES_OK))[:-1] + f', "tip": "{A}"}}', False)]

        carried = dict(tip=A, gates=w.GATES_OK)
        for tested, documents, exact in (
            (A, ABSENT, True), (w.SAME_TREE_AS_A, ABSENT, False), (w.SAME_TREE_AS_A, [], True),
            (B, ABSENT, False), (B, [], False),
            (B, ['builds/ticket-1/pr.md'], True), (B, ['builds/ticket-1/'], False),
            (B, 'builds/ticket-1/pr.md', False), ('c' * 40, [], False), (None, [], False),
        ):
            record = dict(carried, tested=tested)
            if documents is not ABSENT:
                record['documents'] = documents
            texts.append((json.dumps(record), exact))

        def setup(text):
            def apply(world):
                world.gates_text = text
                world.set_gates(A)
            return apply
        for text, exact in texts:
            self.one('ExactGates', f'gates.json {text}', exact, setup(text), ticket=True)

    def checks_pass(self):
        fine = ('SUCCESS', 'NEUTRAL', 'SKIPPED')
        runs = [(dict(status=s, conclusion=c), s == 'COMPLETED' and c in fine)
                for s in ('COMPLETED', 'IN_PROGRESS', 'QUEUED', 'PENDING', 'WAITING', 'REQUESTED')
                for c in fine + ('FAILURE', 'CANCELLED', 'TIMED_OUT', 'ACTION_REQUIRED', 'STALE',
                                 'STARTUP_FAILURE', '', None)]
        contexts = [(dict(state=s), s == 'SUCCESS') for s in ('SUCCESS', 'FAILURE', 'PENDING', 'ERROR', 'EXPECTED')]
        ok = dict(status='COMPLETED', conclusion='SUCCESS')
        lists = [([], True)]
        for check, good in runs + contexts:
            lists += [([check], good), ([ok, check], good), ([check, ok], good)]
        lists += [(None, False), ('SUCCESS', False), ({}, False), ([['SUCCESS']], False), (ABSENT, False)]

        def setup(rollup):
            def edit(view):
                if rollup is ABSENT:
                    del view['statusCheckRollup']
                else:
                    view['statusCheckRollup'] = rollup
            return lambda world: setattr(world, 'view_edit', edit)
        for rollup, good in lists:
            label = 'no statusCheckRollup' if rollup is ABSENT else f'statusCheckRollup {json.dumps(rollup)}'
            self.one('ChecksPass', label, good, setup(rollup), ticket=False)

    def run(self, rules):
        if 'VerifiedPin' in rules:
            self.verified_pin(ticket=True)
            self.verified_pin(ticket=False)
        for rule, part in (('ApprovedMerge', self.approved_merge), ('ExactRecord', self.exact_record),
                           ('ExactGates', self.exact_gates), ('ChecksPass', self.checks_pass)):
            if rule in rules:
                part()
        return self


def collect(closeout=None, hook=None, changes=2, rules=RULES):
    """Check the rules against the given (or the repo's) code. Return the Checker."""
    closeout = closeout or w.load_closeout()
    hook = hook or w.load_hook()
    here, env = os.getcwd(), dict(os.environ)
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder).resolve()
        (folder / 'builds' / w.TICKET).mkdir(parents=True)
        (folder / '.git').mkdir()  # approved <ticket> stores its local typed observation here.
        os.chdir(folder)
        os.environ.clear()  # the guard copies the environment on every read; nothing here runs a program
        try:
            with w.Patched():
                return Checker(closeout, hook, folder, changes).run(rules)
        finally:
            os.environ.update(env)
            os.chdir(here)


def plain(text):
    return text.replace(A, 'A').replace(B, 'B').replace(A[:39], 'A-cut-short').replace(A.upper(), 'A-IN-CAPITALS')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--changes', type=int, default=2, help='world changes allowed in one run (default 2)')
    parser.add_argument('--scripts', default=w.SCRIPTS, help='folder holding the closeout.py to check')
    parser.add_argument('--hook', default=w.HOOK, help='the merge-approval.py to check')
    args = parser.parse_args()
    try:
        done = collect(w.load_closeout(args.scripts), w.load_hook(args.hook), args.changes)
    except w.Unmodelled as exc:
        print(f'check: could not run: {exc}\nThis is the check or the fake world out of step with the code, '
              'not a finding. See "When the change is intended" in SKILL.md.')
        return 2
    for row, (runs, yes) in done.counts.items():
        print(f'{row}: {runs:,} runs, {yes:,} accepted')
    empty = [row for row, (runs, yes) in done.counts.items() if not yes]
    if empty:
        print(f'check: nothing was ever accepted in: {"; ".join(empty)}. The check proves nothing this way.')
        return 2
    for (rule, problem), world in sorted(done.found.items(), key=lambda item: item[0]):
        print(f'\nBREAKS {rule}: {problem}')
        for line in world.trace:
            print('    ' + plain(line))
    broken = sorted({rule for rule, _ in done.found})
    print(f"\ncheck: {'breaks ' + ', '.join(broken) if broken else 'no rule breaks'} "
          f'(up to {args.changes} world changes per run)')
    return 1 if broken else 0


if __name__ == '__main__':
    sys.exit(main())
