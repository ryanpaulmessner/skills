from collections import deque
import unittest

from handoff_model import State, TABLE, step


# All event strings through 10 inputs, including disabled inputs. Enough for
# save, loss, reconcile, crash, lookup, wake, submit, verify and two races.
BOUND = 10
OPERATIONS = ('start', 'send', 'push', 'merge', 'install')
EVENTS = ('save', 'wake', 'lost', 'reconcile', 'submit', 'verify', 'crash',
          'stop', 'approve', 'new_head', 'chat', 'coordinator')


def explore(table):
    # Breadth first: retain the shortest witness. Equal states with equal
    # outstanding history obligations have identical suffixes. Check every
    # edge BEFORE pruning, including duplicate wakes that change no state.
    queue = deque((State(action), False, False, ()) for action in OPERATIONS + ('ask',))
    seen = set()
    failures = {}
    while queue:
        s, interrupted, lost, trace = queue.popleft()
        key = s, interrupted, lost
        if key in seen:
            continue
        seen.add(key)
        if len(trace) == BOUND:
            continue
        for event in EVENTS:
            after, effects = step(s, event, table)
            path = trace + (event,)
            operation = any(op in effects for op in OPERATIONS)
            if (s.submitted and operation) or (event == 'wake' and effects and s.phase != 'Pending'):
                failures.setdefault('repeat', (s.action, path))
            if (s.stopped and (operation or not after.stopped)) or (event == 'stop' and not after.stopped):
                failures.setdefault('stop', (s.action, path))
            if (('merge' in effects and s.approval != s.head)
                    or (event == 'new_head' and after.head != 'B')
                    or (event != 'approve' and after.approval != s.approval)):
                failures.setdefault('approval', (s.action, path))
            retry = 'attempt' in effects or operation or (event == 'submit' and 'file' in effects)
            if interrupted and retry:
                failures.setdefault('lookup', (s.action, path))
            if event in ('chat', 'coordinator') and effects != (('reuse',) if s.ask else ('file',)):
                failures.setdefault('ask', (s.action, path))
            if s.ask and 'file' in effects:
                failures.setdefault('ask', (s.action, path))
            if lost and event == 'reconcile' and after.phase != (
                    'Paused' if s.stopped or (s.action == 'merge' and s.approval != s.head) else 'Acting'):
                failures.setdefault('loss', (s.action, path))

            uncertain = interrupted or (event == 'crash' and s.phase == 'Acting')
            missing = lost or (event == 'lost' and s.phase == 'Pending')
            queue.append((after, uncertain and 'lookup' not in effects,
                          missing and event not in ('wake', 'reconcile'), path))
    return len(seen), failures


class HandoffTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.count, cls.failures = explore(TABLE)

    def test_lost_wake_reached_by_reconciliation(self):
        self.assertNotIn('loss', self.failures)

    def test_mutant_skips_safety_scan(self):
        broken = dict(TABLE)
        broken['Pending', 'reconcile'] = ()
        self.assertEqual(explore(broken)[1]['loss'], ('start', ('save', 'lost', 'reconcile')))

    def mutant(self, key, row, invariant):
        broken = dict(TABLE)
        broken[key] = (row,) + TABLE.get(key, ())
        return explore(broken)[1][invariant]

    def test_duplicate_wake_never_repeats_an_effect(self):
        self.assertNotIn('repeat', self.failures)

    def test_mutant_replays_on_wake(self):
        row = (lambda s: s.submitted, 'Acting', ('action',))
        self.assertEqual(self.mutant(('Acting', 'wake'), row, 'repeat'),
                         ('start', ('save', 'wake', 'submit', 'wake')))

    def test_pending_stop_precedes_every_operation(self):
        self.assertNotIn('stop', self.failures)

    def test_mutant_checks_stop_only_at_attempt(self):
        row = (lambda s: not s.submitted, 'Acting', ('action',))
        self.assertEqual(self.mutant(('Acting', 'submit'), row, 'stop'),
                         ('start', ('save', 'wake', 'stop', 'submit')))

    def test_merge_requires_current_head_approval(self):
        self.assertNotIn('approval', self.failures)

    def test_mutant_trusts_stale_approval(self):
        row = (lambda s: s.action == 'merge' and s.approval, 'Acting', ('action',))
        self.assertEqual(self.mutant(('Acting', 'submit'), row, 'approval'),
                         ('merge', ('save', 'approve', 'wake', 'new_head', 'submit')))

    def test_interrupted_write_requires_lookup_before_retry(self):
        self.assertNotIn('lookup', self.failures)

    def test_mutant_requeues_interrupted_ask_without_lookup(self):
        row = (lambda s: s.action == 'ask', 'Pending', ())
        self.assertEqual(self.mutant(('Acting', 'crash'), row, 'lookup'),
                         ('ask', ('save', 'wake', 'crash', 'wake')))

    def test_both_roles_share_one_ask(self):
        self.assertNotIn('ask', self.failures)

    def test_mutant_coordinator_files_without_checking_chat(self):
        row = (lambda s: True, None, ('file',))
        self.assertEqual(self.mutant(('*', 'coordinator'), row, 'ask'),
                         ('start', ('chat', 'coordinator')))

    def test_stop_handler_pauses_an_attempt_before_submission(self):
        state = State('push')
        for event in ('save', 'wake', 'stop', 'wake'):
            state, _ = step(state, event)
        self.assertEqual(state.phase, 'Paused')
        self.assertEqual(step(state, 'submit'), (state, ()))

    def test_changed_head_needs_fresh_approval_and_checks(self):
        state = State('merge')
        effects = []
        for event in ('approve', 'save', 'wake', 'new_head', 'submit', 'approve',
                      'reconcile', 'wake', 'submit', 'verify'):
            state, emitted = step(state, event)
            effects.extend(emitted)
        self.assertEqual(state.phase, 'Done')
        self.assertEqual(effects.count('merge'), 1)
        self.assertEqual(effects.count('attempt'), 2)

    def test_all_operations_can_finish_after_a_lost_wake(self):
        for action in OPERATIONS:
            state = State(action)
            effects = []
            for event in ('save', 'lost', 'approve', 'reconcile', 'submit', 'verify'):
                state, emitted = step(state, event)
                effects.extend(emitted)
            self.assertEqual(state.phase, 'Done')
            self.assertEqual(effects.count(action), 1)

    def test_crash_on_either_side_of_ask_submission(self):
        for before in (True, False):
            state = State('ask')
            effects = []
            events = ['save', 'wake'] + ([] if before else ['submit'])
            for event in events + ['crash', 'reconcile', 'wake', 'submit', 'verify']:
                state, emitted = step(state, event)
                effects.extend(emitted)
            self.assertEqual(state.phase, 'Done')
            self.assertEqual(effects.count('file'), 1)
            self.assertEqual(effects.count('lookup'), 1)
            self.assertEqual(effects.count('attempt'), 2 if before else 1)

    def test_attempt_submission_and_verification_are_separate(self):
        state = State('start')
        for event, phase, effects in [
            ('save', 'Pending', ('notify',)),
            ('wake', 'Acting', ('attempt',)),
            ('wake', 'Acting', ()),
            ('submit', 'Acting', ('start',)),
            ('verify', 'Done', ('evidence',)),
            ('wake', 'Done', ()),
        ]:
            state, actual = step(state, event)
            self.assertEqual((state.phase, actual), (phase, effects))
