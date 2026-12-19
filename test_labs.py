import json
import unittest
from datetime import date
from pathlib import Path
import access
import sessions
import storage
import evidence

DAY = date(2026, 12, 19)


def load(name):
    return json.loads(Path(name + '.json').read_text(encoding='utf8'))


class Access(unittest.TestCase):
    def test_full_matrix(self):
        rows = list(access.matrix())
        self.assertEqual(len(rows), 192)
        expected = {('author','Jo','read'), ('reviewer','Jo','read'),
                    ('reviewer','Lee','read')}
        for r in rows:
            rights = expected.copy()
            if not r['locked']:
                rights.update({('author','Jo','edit'), ('reviewer','Lee','approve')})
            if not r['active'] or r['tenant'] != 'red':
                rights.clear()
            self.assertEqual(r['allowed'], (r['role'],r['actor'],r['action']) in rights, r)

    def test_empty_identity(self):
        self.assertFalse(access.allowed(access.User('red','','author'),
                                        access.Report('red',''), 'read'))

    def test_unknown_role(self):
        self.assertFalse(access.allowed(access.User('red','Jo','other'),
                                        access.Report('red','Jo'), 'read'))

    def test_snapshot(self):
        self.assertEqual(list(access.matrix()), load('matrix'))


class Sessions(unittest.TestCase):
    def setUp(self):
        self.m = sessions.Sessions()
        self.k = self.m.issue('Jo', 0)

    def test_idle(self):
        self.assertFalse(self.m.visit(self.k, 10))

    def test_absolute_survives_rotation(self):
        for t in [9, 18, 27]:
            self.k = self.m.rotate(self.k, t)
        self.assertFalse(self.m.visit(self.k, 30))

    def test_logout(self):
        self.m.logout(self.k)
        with self.assertRaises(ValueError):
            self.m.rotate(self.k, 1)

    def test_clock(self):
        self.m.advance(3)
        with self.assertRaises(ValueError):
            self.m.advance(2)

    def test_reset_and_rotation(self):
        self.assertEqual([x[-1] for x in sessions.demo()], [False, True, False, False, True, False])

    def test_snapshot(self):
        self.assertEqual(list(sessions.demo()), load('trace'))


class Storage(unittest.TestCase):
    def setUp(self):
        self.items = load('design')['resources']

    def test_states(self):
        states = [r['state'] for r in storage.assess(self.items, DAY)]
        self.assertEqual(states.count('PASS'), 9)
        self.assertEqual(states[0], 'FAIL')
        self.assertEqual(states[2], 'UNKNOWN')
        self.assertEqual(states[7], 'EXCEPTION')

    def test_expiry(self):
        for day, expected in [(22, 'EXCEPTION'), (23, 'FAIL')]:
            self.assertEqual(storage.assess(self.items, DAY.replace(day=day))[7]['state'], expected)

    def test_string_is_not_boolean(self):
        self.items[0]['audit'] = 'true'
        self.assertEqual(storage.assess(self.items, DAY)[2]['state'], 'UNKNOWN')

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            storage.assess(self.items * 2, DAY)

    def test_clean(self):
        self.assertTrue(all(r['state']=='PASS' for r in storage.assess(self.items[-1:], DAY)))

    def test_snapshot(self):
        self.assertEqual(storage.assess(self.items, DAY), load('decisions'))


class Evidence(unittest.TestCase):
    def setUp(self):
        data = load('review')
        self.rules, self.records = data['catalog'], data['observations']

    def run_review(self):
        return list(evidence.evaluate(self.rules, self.records, DAY))

    def test_states(self):
        self.assertEqual([r['state'] for r in self.run_review()],
                         ['SUPPORTED','STALE','FAILED','CONFLICT','MISSING'])

    def test_future(self):
        self.records[0]['date'] = '2027-01-01'
        with self.assertRaises(ValueError):
            self.run_review()

    def test_duplicate(self):
        self.records.append(self.records[0])
        with self.assertRaises(ValueError):
            self.run_review()

    def test_boundary(self):
        self.records[0]['date'] = '2026-12-12'
        self.assertEqual(self.run_review()[0]['state'], 'SUPPORTED')

    def test_newest_wins(self):
        self.records.insert(0, dict(self.records[2], date='2026-12-19', ref='C2', result='pass'))
        self.assertEqual(self.run_review()[2]['state'], 'SUPPORTED')

    def test_snapshot(self):
        self.assertEqual(self.run_review(), load('coverage'))
