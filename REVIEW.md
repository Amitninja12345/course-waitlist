
| 1. Available seat | test_available |
| 2. Full course and duplicates | test_full_and_duplicates |
| 3. FIFO promotion | test_fifo, test_two_seats_successive_promotions |
| 4. Eligibility | test_prerequisite, test_skip_revoked, test_all_ineligible |
| 5. Invalid and repeated drops | test_invalid_and_repeated_drop |
| 6. Automated tests and concurrency | verification.txt, test_concurrent_enrollment, test_concurrent_drop |
| 7. AI use | AI_USE.md; candidate review remains outstanding |



python3 -m unittest -v
test_all_ineligible (test_registration.RegistrationTests.test_all_ineligible) ... ok
test_available (test_registration.RegistrationTests.test_available) ... ok
test_concurrent_drop (test_registration.RegistrationTests.test_concurrent_drop) ... ok
test_concurrent_enrollment (test_registration.RegistrationTests.test_concurrent_enrollment) ... ok
test_fifo (test_registration.RegistrationTests.test_fifo) ... ok
test_full_and_duplicates (test_registration.RegistrationTests.test_full_and_duplicates) ... ok
test_invalid_and_repeated_drop (test_registration.RegistrationTests.test_invalid_and_repeated_drop) ... ok
test_invalid_capacity (test_registration.RegistrationTests.test_invalid_capacity) ... ok
test_prerequisite (test_registration.RegistrationTests.test_prerequisite) ... ok
test_skip_revoked (test_registration.RegistrationTests.test_skip_revoked) ... ok
test_two_seats_successive_promotions (test_registration.RegistrationTests.test_two_seats_successive_promotions) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.001s

OK
