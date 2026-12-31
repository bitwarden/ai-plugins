# Tests

## Prove each test can fail

As you write a test, break the code it guards, see the test fail, and restore the code. Break it the way a plausible mistake would, not only by deleting it: a neighboring operator, a threshold off by one, a different initial value, a missing wait for an asynchronous result. Choose inputs that a plausible wrong implementation would get wrong: values at each boundary and between boundaries, not only round ones. Test one behavior per test, and give each branch its own test, including the case where nothing should happen. Assert everything the behavior under test produces, including the positive state, and check that the test reaches the state its name claims. Where the expected value is known, assert that exact value, never only that it differs.

## Before deleting a test or an assertion, find out what it alone guards

Remove the code it covers and run the suite; if nothing else fails, the behavior is unguarded. When a test is wrong in how it checks (a private API, brittle setup) rather than in what it checks, rewrite it with the repository's public pattern, and look for where that has already been done. Delete it only when the behavior is not worth guarding, and say so.

## Keep test names and doubles honest

A test's name and doc comment say what it sets up and checks, including the input that matters, and change when the test's behavior changes. Do not change what an existing test variable or mock means. When one concept splits in two, keep both in the mocks and test each combination. Type every mock, stub and fixture against the real interface, and give it only states, timing and data formats the real system can produce. When a change makes a state depend on a new input, update the older tests that build that state by hand to set that input too.
