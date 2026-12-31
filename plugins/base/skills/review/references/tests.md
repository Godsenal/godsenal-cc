# Tests the change adds, edits, or deletes

Read before Stage 2 when the target adds, changes, or deletes a test (a file the repo's test runner collects: `*.test.*`, `*_test.*`, `test_*.py`, `__tests__/`, `spec/`), including when the caller started you at Stage 2. The finder reads tests for bugs in them, not for whether they test anything, so this question is asked here. It is pstack's [test-behavior-not-implementation](../../principle-test-behavior-not-implementation/SKILL.md).

You read the tests yourself: no agent is launched for this. For each test the diff added or changed, with the code under test open, imagine two edits:

- **Break the behavior** (a wrong value, a skipped or doubled effect). Does the test fail? It doesn't when the assertion is loose, when the expected value is computed by the code under test or copied from its formula, or when it asserts data the test built itself.
- **Change the internals and keep every observable result** (rename a private helper, reorder internal calls, swap the algorithm). Does the test still pass? It doesn't when it asserts a call to an internal helper, a call order, or an intermediate value. What an external service receives is behavior, not internals.

Then two questions the edits don't answer:

- **Does a mock answer like the real thing?** Check what a mock of an external dependency returns, raises, or writes against a recorded response, the dependency's docs, or its types. A test can pass against an answer the real one never gives. Found no such source → not a candidate.
- **Did a test get easier?** A deleted test or test file, a new `.skip`, `.only`, `xfail`, or the like, an assertion removed or loosened. Fine when the behavior it checked was removed or changed on purpose, or another test in the repo still checks it: search for one before raising this.

A test that passes all four is fine: say nothing about it. One that fails becomes a candidate, with the edit, the real answer, or the lost check as its failure scenario:

- passes with the behavior broken → `medium`: "`<test>` still passes if `<behavior edit>`" (the suite reports coverage it doesn't have)
- fails on an internal-only edit → `low`: "`<test>` fails if `<internal edit>`, with `<observable result>` unchanged"
- a mock the real dependency contradicts → `medium`: "`<test>` mocks `<call>` as `<answer>`, but `<source>` says `<real answer>`"
- a test made easier → `medium`: "`<behavior>` is no longer checked: `<test>` is deleted, skipped, or left out by `.only`, or lost `<assertion>`"

These candidates join the finder's in Stage 2. When a skeptic is launched for the others, it takes these too, with this added to its brief, since the usual one looks for a guard or a missing caller and would call a test candidate refuted for lack of either:

> For a candidate about a test, the claim is the edit, not a product defect. Refute "still passes if `<behavior edit>`" by showing the assertion that fails under that edit. Refute "fails if `<internal edit>`" by showing an observable result the edit changes, or that the asserted call is to an external service. Refute a mock's wrong answer by citing the source that allows it. Refute "no longer checked" by naming the test that still checks it, or the change that removed the behavior on purpose. If you can't, concede.

With no other candidate, no skeptic is launched for these alone: the row stands on the edit, source, or lost check it names. A survivor is never auto-fixed (Stage 3 adds or removes no test): its action is `needs decision`, and the row names the rewrite, the public call with a concrete input and the expected value taken from the requirement (for a mock, the real answer; for a test made easier, the check to put back). Under `go` it is a deferred finding like any other.

Leave alone tests the diff didn't touch, and snapshot or generated fixtures.
