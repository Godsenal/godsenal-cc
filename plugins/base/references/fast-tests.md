# Tests that start fast

Read before you write a test, or set up a new project's test command. A suite gets slow one test at a time, and each rule here costs a line now and a rewrite later. The rules say how to write a test, never whether to: a reproduction of a bug, and a behavior this change adds or changes, still gets its check.

They cover the tests this change writes. In a repo that already has tests, use its runner, environment, and helpers as they are. Changing the runner, its config, or CI, or deleting or merging tests that still check something, is the user's call: say what it would save and ask (headless: a `결정 필요:` line).

## Each test

- **Pay for a heavy environment only where the behavior needs it.** A rule about values (a parser, a classifier, a table of accepted forms) is called in-process with the cases in one table; the real path through a browser DOM, a repository, or a subprocess gets a test for what only that path shows. Not sure the code runs without the environment → keep it: an import can need the DOM when the test never names it.
- **Copy a costly fixture, don't share it.** Build the repository or database once and give each test its own copy. One shared instance is safe only for tests that read it.
- **Wait for the condition, not a time.** Poll for the file, line, or state, with a generous deadline that fails and says what never came. A fixed sleep costs its full length on every run, and on a busy machine it fails a good change or passes a broken one. For "the slow path wasn't taken", assert what the subprocess, network, or database received, or another visible result: not a call to an internal helper, and not how long it took.
- **Safe beside any other test, from the first one.** Its own temp directory, port, and data; no dependence on order, and no real network or signed-in CLI.
- **Skip only a real duplicate.** Look for a test that already covers the behavior; it is one when it fails on the same break, on the same path. Then give that test the new input as a case instead of writing another. Not sure → write the test.

## A new project's test command

Set these while there is one test; no extra dependency for what the runner already does:

- The runner's parallel mode, where it has one.
- The light environment by default and the heavy one named by the tests that need it.
- A time limit per test, where the runner has one, that fails the run and names the test that hung.

A suite that is already slow: [slow-suite.md](slow-suite.md).
