# A test suite that is already slow

Read only when the task is to make an existing suite faster. New tests follow [fast-tests.md](fast-tests.md). The order matters: most of the time is in how the tests run, not in how many there are.

1. **Measure.** The CI step's time over a few runs, and the slowest tests by name. On a shared machine compare CPU time, or runs under a like load. Time one very slow test step by step before you change it: it can be waiting on its own cleanup.
2. **Change how they run first**, checks untouched: rewrite the tests that break under load (fixed sleeps, wall-clock assertions), then run in parallel, then move tests that don't need the heavy environment out of it. Every step runs the same set of test ids with the same results as before; put back a file that differs. Runner config, CI, and a required check's name (sharding changes it) belong to the team: propose them with the numbers, and change them only when the request or an answer says so.
3. **Plant bugs, before and after.** Break the code the changed tests guard, one bug at a time in a scratch copy, and run the old and the new tests on it: the same bugs must be caught. First see that a planted bug fails the old test; one that doesn't proves nothing.
4. **Delete or merge last, and only what the user agreed to.** For each, name the test that stays and catches the same break, then ask what only the deleted one runs through: a planted bug caught by the rest is not enough by itself.

Report the time before and after from the same place, the count of tests before and after with the reason for each one gone, and the planted bugs with which side caught them. Mark an estimate as one.
