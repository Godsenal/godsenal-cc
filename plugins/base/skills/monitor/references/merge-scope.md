# Merging without being asked

Read when `pr-status` prints `next: merge`. The owner's environment file says `merge without asking: screen flow unchanged` ([environment.md](../../../references/environment.md)): their yes, given once, for a PR of theirs whose screen flow stays as it is. The script has already checked the merge gate, that they opened the PR, that its Review focus leaves nothing to a person and folds in no open finding, that the local branch has no commit the PR lacks, and that the head is not a long-lived branch (a release). The self-review and the screen flow are yours.

## Self-review first

Unless `--no-review` was passed, `next: merge` waits for this run's self-review, also when it is in the first output, before the loop's step 4. Run the self-review now, settle what it found, and run the script again; go on here only when it still prints `next: merge`.

## Is the screen flow unchanged?

Read the whole diff (`gh pr diff`), not the PR body or the file names. The screen flow is which screens and steps a user meets, in what order, and what takes them from one to the next.

| The diff | Verdict |
|---|---|
| Touches nothing a user's path runs through: docs, tests, CI, build, a script, server code whose responses stay the same | unchanged |
| Changes how a screen looks and nothing about where it leads: spacing, color, a corrected word | unchanged |
| Adds, removes, or reorders a screen, step, tab, dialog, or button; changes a route, a redirect, a guard, what a tap does, or who sees which screen (a login, permission, plan, or flag condition) | changed |
| Changes logic, data, a default, or a flag that decides which screen, state, or message comes up, in whatever file it lives | changed |
| You can't tell, the diff is too large to read whole, or you are arguing for "unchanged" | unclear |

A note in parentheses after the setting's value narrows it (the `merge scope:` line shows it as written). When it might exclude this PR, that is unclear too.

## Then

- **Unchanged** → do what [merge.md](merge.md) says after `merge: gate passed`: the three things the script can't see, a merge that deploys among them, still stop it, and so do the retarget commands before it. Add `--match-head-commit <the full sha you judged>` to the printed `gh pr merge` command, so a push in between isn't merged unread. Report `merge: 묻지 않고 머지 — 화면 흐름 그대로 (<why, naming what the diff touches>)`.
- **Changed or unclear** → don't merge. Ask once, naming the screen or step and what differs: merge / leave it open. Headless, nothing is asked: `결정 필요: PR #<n> 머지 (화면 흐름: <what changed or is unclear>) → 하지 않음 (추천: 화면을 보고 머지; 사람이 할 일: PR #<n> 확인 후 머지)`. If they leave it open, run `pr-status --no-merge` once: the script stops bringing it up.

The setting replaces the request to merge and nothing else. It never covers a red check, an open comment, a due approval, a deploy, or a PR the user said not to merge (`--no-merge`, which the script remembers for the PR, in later watches too, until `--merge`).
