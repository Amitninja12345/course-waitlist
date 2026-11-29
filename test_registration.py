import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from registration import CourseRegistration

class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.s = CourseRegistration(1, 'INTRO', {**{x: {'INTRO'} for x in 'abcd'}, 'x': set()})

    def test_available(self):
        self.assertEqual(self.s.enroll('a').status, 'ENROLLED')
        self.assertEqual(self.s.snapshot()['enrolled'], ('a',))

    def test_full_and_duplicates(self):
        self.s.enroll('a')
        self.assertEqual(self.s.enroll('a').status, 'ALREADY_ENROLLED')
        self.assertEqual(self.s.enroll('b').status, 'WAITLISTED')
        self.assertEqual(self.s.enroll('b').status, 'ALREADY_WAITLISTED')
        self.assertEqual(self.s.snapshot()['waitlist'], ('b',))

    def test_fifo(self):
        for x in 'abc': self.s.enroll(x)
        self.assertEqual(self.s.drop('a').promoted, 'b')
        self.assertEqual(self.s.drop('b').promoted, 'c')
        self.assertEqual(self.s.snapshot()['enrolled'], ('c',))

    def test_prerequisite(self):
        self.assertEqual(self.s.enroll('x').status, 'INELIGIBLE')
        self.s.enroll('a')
        self.assertEqual(self.s.enroll('x').status, 'INELIGIBLE')
        self.assertEqual(self.s.snapshot()['waitlist'], ())

    def test_skip_revoked(self):
        for x in 'abc': self.s.enroll(x)
        self.s.update_prerequisites('b', set())
        result = self.s.drop('a')
        self.assertEqual((result.promoted, result.skipped), ('c', ('b',)))
        self.assertEqual(self.s.snapshot()['waitlist'], ())
        self.assertEqual(self.s.enroll('b').status, 'INELIGIBLE')

    def test_all_ineligible(self):
        self.s.enroll('a'); self.s.enroll('b')
        self.s.update_prerequisites('b', set())
        self.assertIsNone(self.s.drop('a').promoted)
        self.assertEqual(self.s.snapshot()['enrolled'], ())
        self.assertEqual(self.s.snapshot()['waitlist'], ())
        self.assertEqual(self.s.enroll('c').status, 'ENROLLED')

    def test_invalid_and_repeated_drop(self):
        self.s.enroll('a'); self.s.enroll('b')
        before = self.s.snapshot()
        for x in (None, [], '', 'unknown'):
            self.assertEqual(self.s.drop(x).status, 'INVALID_LEARNER')
            self.assertEqual(self.s.enroll(x).status, 'INVALID_LEARNER')
        self.assertEqual(self.s.drop('b').status, 'NOT_ENROLLED')
        self.assertEqual(self.s.snapshot(), before)
        self.s.drop('a')
        before = self.s.snapshot()
        self.assertEqual(self.s.drop('a').status, 'NOT_ENROLLED')
        self.assertEqual(self.s.snapshot(), before)

    def test_two_seats_successive_promotions(self):
        service = CourseRegistration(2, 'INTRO', {x: {'INTRO'} for x in 'abcde'})
        for learner in 'abcde':
            service.enroll(learner)
        self.assertEqual(service.drop('a').promoted, 'c')
        self.assertEqual(service.snapshot()['waitlist'], ('d', 'e'))
        self.assertEqual(service.drop('b').promoted, 'd')
        self.assertEqual(service.snapshot()['enrolled'], ('c', 'd'))
        self.assertEqual(service.snapshot()['waitlist'], ('e',))
        self.assertEqual(service.enroll('a').status, 'WAITLISTED')
        self.assertEqual(service.snapshot()['waitlist'], ('e', 'a'))

    def test_invalid_capacity(self):
        for capacity in (0, -1, True, 1.5):
            with self.subTest(capacity=capacity):
                with self.assertRaises(ValueError):
                    CourseRegistration(capacity, 'INTRO', {})

    def test_concurrent_enrollment(self):
        ids = list('abcd') * 2
        barrier = Barrier(len(ids))
        def enroll(x):
            barrier.wait(timeout=5)
            return self.s.enroll(x).status
        with ThreadPoolExecutor(max_workers=len(ids)) as pool:
            results = list(pool.map(enroll, ids))
        state = self.s.snapshot()
        self.assertEqual(results.count('ENROLLED'), 1)
        self.assertEqual(results.count('WAITLISTED'), 3)
        self.assertEqual(len(state['enrolled']), 1)
        self.assertEqual(len(state['waitlist']), 3)
        self.assertEqual(set(state['enrolled']) | set(state['waitlist']), set('abcd'))

    def test_concurrent_drop(self):
        for x in 'abc': self.s.enroll(x)
        barrier = Barrier(2)
        def drop(_):
            barrier.wait(timeout=5)
            return self.s.drop('a').status
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(list(pool.map(drop, range(2))), ['DROPPED', 'NOT_ENROLLED'])
        self.assertEqual(self.s.snapshot()['enrolled'], ('b',))
        self.assertEqual(self.s.snapshot()['waitlist'], ('c',))

if __name__ == '__main__': unittest.main()
