# Course waitlist
Python 3.10+; no dependencies. From this directory run `python -m unittest -v`.

Example:
```python
from registration import CourseRegistration
s = CourseRegistration(1, 'INTRO', {'a': {'INTRO'}, 'b': {'INTRO'}})
print(s.enroll('a')) # ENROLLED
print(s.enroll('b')) # WAITLISTED
print(s.drop('a')) # DROPPED, promoted='b'
print(s.snapshot())
```
See DESIGN.md, AI_USE.md, REVIEW.md and verification.txt. No starter or rubric was supplied in the visible request; this uses the permitted fallback. Candidate must personally review, rerun and document independent verification before submission.
