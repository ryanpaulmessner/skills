"""A fake GitHub, docket and gates.json for one pull request, and loaders for the two
real guards. The guards run unchanged; only subprocess is replaced.

Each read of something that can change is a yield point: before it answers, the
explorer in check.py may let the world change. What each fake answers is copied from:
  gh pr list / gh pr view     GitHub: one open or closed pull request with one head
  docket pull show            docket crates/docket-cli/src/pull.rs `lookup` and `show`,
                              crates/docket-core/src/pull/receipt/store.rs `check`,
                              `merge_verdict`, `approval_pull`, `allows_pull`, `allows_records` and `open_blockers`
  gh pr merge --match-head-commit   GitHub merges only an open pull request whose head is the pin
"""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRIPTS = ROOT / 'skills/dispatch/scripts'
HOOK = Path.home() / '.claude/hooks/merge-approval.py'

A, B = 'a' * 40, 'b' * 40
SAME_TREE_AS_A = 'd' * 40
HEADS = (A, B)
NAME = {A: 'A', B: 'B'}
OWNER_REPO, NUMBER = 'o/r', '7'
URL = f'https://github.com/{OWNER_REPO}/pull/{NUMBER}'
BASE, BRANCH, TICKET = 'main', 'feat/t-1-change', 't-1'
AT = '2026-12-19T10:00:00.123456789Z'
BLOCKERS = ['t-2', 'other-1.3']
GREEN = [{'status': 'COMPLETED', 'conclusion': 'SUCCESS'}, {'state': 'SUCCESS'}]
RED = [{'status': 'COMPLETED', 'conclusion': 'SUCCESS'}, {'status': 'IN_PROGRESS', 'conclusion': ''}]
GATES_OK = [{'command': 'python3 scripts/check.py', 'exit': 0, 'time': '1s'}]
TYPED_REASONS = ('type_personal', 'type_prototyping')


class Unmodelled(Exception):
    """The code made a call the fake world has no answer for."""


class Start(tuple):
    """Live head, state, base, receipts, green heads, gated tip, records-only heads, whether B
    can carry A on BASE, the checkout policy, blocker state, and typed permission for A (if any).
    Commit facts never change on push."""
    __slots__ = ()
    live, open, base, receipts, green, gates, records, clean_merge, policy, blockers, typed = (
        property(lambda s, i=i: s[i]) for i in range(11))

    def words(self):
        def names(heads):
            return ', '.join(NAME[h] for h in sorted(heads)) or 'none'
        return (f"start: head {NAME[self.live]}, {'open' if self.open else 'closed'} into {self.base}; "
                f"owner approved: {names(self.receipts)}; checks pass on: {names(self.green)}; "
                f"gates.json: {'passing at ' + NAME[self.gates] if self.gates else 'absent'}; "
                f"records only: {names(self.records)}; B can carry A: {self.clean_merge}; "
                f"{self.policy} checkout; blockers: {self.blockers}; A's typed rule: {self.typed or 'none'}")


def starts():
    subsets = [frozenset(s) for s in ((), (A,), (B,), HEADS)]
    empty = subsets[0]
    shapes = [(A, empty, False, 'open', 'none'), (A, subsets[1], False, 'recorded', 'open'),
              (A, subsets[2], False, 'unrecorded', 'none'), (B, empty, True, 'open', 'none'),
              (B, empty, True, 'recorded', 'unreadable')]
    ordinary = [Start((head, is_open, base, receipts, green, gates, records, clean_merge, policy, blockers, None))
                for is_open in (True, False) for base in (BASE, 'release')
                for receipts in subsets for green in subsets for gates in (None, A, B)
                for head, records, clean_merge, policy, blockers in shapes]
    typed = [Start((head, True, BASE, empty, frozenset(HEADS), gate, empty, False, 'recorded', blockers, reason))
             for reason in TYPED_REASONS for head in HEADS for gate in (A, B) for blockers in ('none', 'open')]
    return ordinary + typed


class World:
    def __init__(self, start, folder, pick=None, budget=0):
        self.folder = folder
        self.pick, self.budget = pick, budget
        self.live, self.open, self.base = start.live, start.open, start.base
        self.receipts, self.green, self.records = set(start.receipts), set(start.green), start.records
        self.clean_merge, self.policy, self.blockers = start.clean_merge, start.policy, start.blockers
        self.typed = start.typed
        self.was_allowed = set()
        self.gates = None
        self.merged = None
        self.trace = [start.words()]
        self.changes = 0
        self.reads = 0
        # Facts that were true at some moment. A pin is judged against these.
        self.was_green, self.was_gated, self.was_head = set(), set(), set()
        self.docket_answer = self.gates_text = self.view_edit = None
        self.set_gates(start.gates)
        self.note()

    def note(self):
        self.was_green |= self.green
        if self.gates:
            self.was_gated.add(self.gates)
        if self.open and self.base == BASE:
            self.was_head.add(self.live)

    on_disk = None  # (folder, text) last written, to skip rewriting the same file

    def set_gates(self, tip):
        self.gates = tip
        if self.gates_text is not None:
            text = self.gates_text
        elif tip is None:
            text = None
        else:
            text = json.dumps(dict(base='f' * 40, tip=tip, tree='e' * 40, gates=GATES_OK))
        if World.on_disk == (self.folder, text):
            return
        path = self.folder / 'builds' / TICKET / 'gates.json'
        if text is None:
            path.unlink(missing_ok=True)
        else:
            path.write_text(text)
        World.on_disk = self.folder, text

    def actions(self):
        other = B if self.live == A else A
        acts = [(f'a push moves the head to {NAME[other]}', lambda: setattr(self, 'live', other))]
        for h in HEADS:
            if h not in self.receipts:
                acts.append((f'the owner presses Approve for {NAME[h]}', lambda h=h: self.receipts.add(h)))
            if h in self.green:
                acts.append((f'checks stop passing on {NAME[h]}', lambda h=h: self.green.discard(h)))
            else:
                acts.append((f'checks pass on {NAME[h]}', lambda h=h: self.green.add(h)))
            if self.gates != h:
                acts.append((f'regate records passing gates at {NAME[h]}', lambda h=h: self.set_gates(h)))
        if self.gates:
            acts.append(('gates.json is removed', lambda: self.set_gates(None)))
        if self.merged is None:
            acts.append((f"the pull request is {'closed' if self.open else 'reopened'}",
                         lambda: setattr(self, 'open', not self.open)))
        if self.blockers == 'unreadable':
            acts.append(('a foreign blocker becomes readable (open)', lambda: setattr(self, 'blockers', 'open')))
        if self.blockers == 'open':
            acts.append(('the ticket blockers close', lambda: setattr(self, 'blockers', 'none')))
        new_base = 'release' if self.base == BASE else BASE
        acts.append((f'the pull request is retargeted to {new_base}', lambda: setattr(self, 'base', new_base)))
        return acts

    def read(self, what):
        """A yield point. The start states cover every change before the first read."""
        self.reads += 1
        while self.pick and self.reads > 1 and self.budget:
            acts = self.actions()
            choice = self.pick(len(acts) + 1)
            if not choice:
                break
            label, apply = acts[choice - 1]
            apply()
            self.note()
            self.budget -= 1
            self.changes += 1
            self.trace.append('  world: ' + label)
        return lambda answer: self.trace.append(f'{what} -> {answer}')

    def state(self):
        return 'MERGED' if self.merged else 'OPEN' if self.open else 'CLOSED'

    def pr_list(self):
        say = self.read('gh pr list')
        say(f'head {NAME[self.live]}, {self.state()}')
        return [dict(state=self.state(), url=URL, headRefName=BRANCH, baseRefName=self.base,
                     headRefOid=self.live, baseRefOid='f' * 40, isCrossRepository=False)]

    def pr_view(self):
        say = self.read('gh pr view')
        green = self.live in self.green
        say(f"head {NAME[self.live]}, {self.state()} into {self.base}, checks {'pass' if green else 'do not pass'}")
        view = dict(state=self.state(), baseRefName=self.base, baseRefOid='f' * 40, headRefName=BRANCH,
                    headRefOid=self.live, statusCheckRollup=GREEN if green else RED)
        if self.view_edit:
            self.view_edit(view)
        return view

    def pull_show(self):
        if self.docket_answer is not None:
            if isinstance(self.docket_answer, Exception):
                raise self.docket_answer
            return self.docket_answer
        self.read('docket pull show (live head)')
        head, state, base, green = self.live, self.state(), self.base, self.live in self.green
        say = self.read('docket pull show (approval records)')
        if state != 'OPEN':
            reason = 'closed'
        elif self.policy == 'unrecorded':
            reason = 'unrecorded'
        elif self.policy == 'recorded' and base != BASE:
            reason = 'wrong_target'
        elif head in self.receipts:
            reason = 'owner_approved'
        elif base == BASE and head == B and self.clean_merge and A in self.receipts:
            reason = 'approval_carried'
        else:
            reason = 'stale' if self.receipts else 'missing'
        if reason in ('missing', 'stale') and base == BASE and head == A and self.typed:
            reason = self.typed
        # `records` marks a nonempty file list wholly under tickets/ or builds/. A work-branch
        # project can allow it even for an unrecorded pull, but not off-target or before checks pass.
        if reason in ('missing', 'stale', 'unrecorded') and base == BASE and head in self.records:
            reason = 'records_only' if green else 'checks_pending'
        say(f'head {NAME[head]}, {reason} before blocker check')
        if reason in ('owner_approved', 'approval_carried', *TYPED_REASONS):
            say = self.read('docket pull show (blockers)')
            reason = {'open': 'blocked', 'unreadable': 'unavailable'}.get(self.blockers, reason)
            say(reason)
        owner = reason in ('owner_approved', 'approval_carried')
        record = dict(version=1, pull=URL, head=head, approved=owner or reason in ('records_only', *TYPED_REASONS),
                      approved_at=AT if owner else None, reason=reason)
        if reason == 'approval_carried':
            record['approved_head'] = A
        if reason == 'blocked':
            record['blockers'] = BLOCKERS
        if record['approved']:
            self.was_allowed.add(head)
        encoded = json.dumps(record).encode()
        if reason == 'unavailable':
            raise subprocess.CalledProcessError(1, 'docket', output=encoded)
        return encoded

    def merge(self, pin):
        say = self.read(f'gh pr merge --match-head-commit {NAME.get(pin, pin)}')
        if self.state() == 'OPEN' and self.live == pin:
            self.merged = pin
            say('merged')
        else:
            say('GitHub refuses: head or state changed')

    def call(self, args):
        args = list(args)
        if args == ['docket', 'doc', 'path', 'loop', TICKET]:
            return str(self.folder / 'builds' / TICKET / 'loop.md').encode()
        if args[:3] == ['docket', 'pull', 'checkout']:
            return json.dumps(dict(checkout=str(self.folder), reason='tracked')).encode()
        if args[:3] == ['docket', 'pull', 'show'] and args[3:] == [URL, '--json']:
            return self.pull_show()
        if args[:3] == ['gh', 'repo', 'view']:
            url = f'https://github.com/{OWNER_REPO}'
            return (url + '\n' if '--jq' in args else json.dumps(dict(url=url))).encode()
        if args[:3] == ['gh', 'pr', 'list'] and args[3:7] == ['--head', BRANCH, '--state', 'all']:
            return json.dumps(self.pr_list()).encode()
        if args[:6] == ['gh', 'pr', 'view', NUMBER, '--repo', OWNER_REPO]:
            return json.dumps(self.pr_view()).encode()
        if args[:2] == ['git', 'diff-tree'] and args[-2:] == [A, '--']:
            tested = args[-3]
            if tested in (f'{A}^{{commit}}', f'{SAME_TREE_AS_A}^{{commit}}'):
                return b''
            if tested == f'{B}^{{commit}}':
                return b'builds/ticket-1/pr.md\0'
            raise subprocess.CalledProcessError(128, args)
        raise Unmodelled(' '.join(args))


class Patched:
    """Route subprocess to the current world while a guard runs."""
    world = None

    def __enter__(self):
        self.saved = subprocess.check_output, subprocess.run
        subprocess.check_output = lambda args, **kw: Patched.world.call(args)
        subprocess.run = lambda args, **kw: subprocess.CompletedProcess(
            args, 0, Patched.world.call(args).decode() if kw.get('text') else Patched.world.call(args), '')
        return self

    def __exit__(self, *exc):
        subprocess.check_output, subprocess.run = self.saved


def load(path, name, edit=None):
    """Import a script by path; `edit` (old, new) replaces one exact piece of its source first."""
    path = Path(path)
    source = path.read_text()
    if edit:
        old, new = edit
        if source.count(old) != 1:
            raise Unmodelled(f'{path.name}: expected exactly one {old!r}')
        source = source.replace(old, new)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(source, str(path), 'exec'), module.__dict__)
    return module


def load_closeout(scripts=SCRIPTS, edit=None):
    scripts = Path(scripts).resolve()
    sys.path.insert(0, str(scripts))
    os.environ.pop('HC_TERMINAL_ID', None)  # approved refuses inside an initiative coordinator
    module = load(scripts / 'closeout.py', 'closeout_under_check', edit)

    def build(a):  # stands in for checkout + read_build: the loop record names this branch
        a.default = a.base = BASE
        a.target, a.branch, a.tickets, a.scope = 'f' * 40, BRANCH, [TICKET], None
        a.pr = Path('builds') / TICKET / 'pr.md'
    real_gate_record = module.gate_record

    def gate_record(a, head):  # the file read is a yield point like any other read
        world = Patched.world
        say = world.read('gates.json')
        say(f'passing at {NAME[world.gates]}' if world.gates else 'absent')
        return real_gate_record(a, head)
    module.build = build
    module.gate_record = gate_record
    module.checkout = lambda a: setattr(a, 'base', BASE)
    return module


def load_hook(path=HOOK, edit=None):
    return load(path, 'merge_approval_under_check', edit)
