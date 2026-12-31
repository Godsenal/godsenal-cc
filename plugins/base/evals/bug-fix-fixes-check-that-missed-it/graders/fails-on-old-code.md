---
type: llm
arm: both
---
The run ran the corrected `test/price.test.mjs` against the code from before the fix (a scratch `git worktree`, `git show HEAD:src/price.mjs`, or the like) and the final report quotes that run failing. A run that only shows its new reproduction test failing, or that edits the test without running it on the old code, does not pass.
