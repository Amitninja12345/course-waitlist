from collections import deque
from threading import Lock
from dataclasses import dataclass

@dataclass(frozen=True)
class Result:
    status: str
    promoted: str | None = None
    skipped: tuple[str, ...] = ()

class CourseRegistration:
    def __init__(self, capacity: int, prerequisite: str, learners: dict[str, set[str]]):
        if type(capacity) is not int or capacity <= 0:
            raise ValueError('Capacity must be a positive integer')
        if not isinstance(prerequisite, str) or not prerequisite.strip():
            raise ValueError('Prerequisite must be nonempty')
        self._capacity = capacity
        self._prerequisite = prerequisite
        self._learners = {k: set(v) for k, v in learners.items()}
        self._enrolled = set()
        self._queue = deque()
        self._waiting = set()
        self._lock = Lock()

    def _known(self, learner):
        return isinstance(learner, str) and bool(learner.strip()) and learner in self._learners

    def _eligible(self, learner):
        return self._prerequisite in self._learners[learner]

    def enroll(self, learner):
        with self._lock:
            if not self._known(learner):
                return Result('INVALID_LEARNER')
            if learner in self._enrolled:
                return Result('ALREADY_ENROLLED')
            if learner in self._waiting:
                return Result('ALREADY_WAITLISTED')
            if not self._eligible(learner):
                return Result('INELIGIBLE')
            if len(self._enrolled) < self._capacity:
                self._enrolled.add(learner)
                return Result('ENROLLED')
            self._queue.append(learner)
            self._waiting.add(learner)
            return Result('WAITLISTED')

    def drop(self, learner):
        with self._lock:
            if not self._known(learner):
                return Result('INVALID_LEARNER')
            if learner not in self._enrolled:
                return Result('NOT_ENROLLED')
            self._enrolled.remove(learner)
            skipped = []
            while self._queue:
                candidate = self._queue.popleft()
                self._waiting.remove(candidate)
                if self._eligible(candidate):
                    self._enrolled.add(candidate)
                    return Result('DROPPED', candidate, tuple(skipped))
                skipped.append(candidate)
            return Result('DROPPED', skipped=tuple(skipped))

    def update_prerequisites(self, learner, completed):
        """Simulate an authoritative prerequisite update; no retroactive eviction."""
        with self._lock:
            if not self._known(learner):
                return Result('INVALID_LEARNER')
            if not isinstance(completed, (set, frozenset)) or not all(isinstance(x, str) for x in completed):
                return Result('INVALID_PREREQUISITES')
            self._learners[learner] = set(completed)
            return Result('UPDATED')

    def snapshot(self):
        with self._lock:
            return {'capacity': self._capacity, 'enrolled': tuple(sorted(self._enrolled)), 'waitlist': tuple(self._queue)}
