# Following a pstack playbook under `work`

Read once per session, before the first playbook. The playbooks in `../../poteto-mode/playbooks/` are generated copies of pstack's (never edited here), written for Cursor and for pstack on its own. Put the playbook's numbered steps into the todo list verbatim, ahead of task-specific items; a skipped step stays as `skip: <reason>`. Follow the steps with these changes; where a playbook and `work` differ, `work` wins.

| The task is | Its playbook in `../../poteto-mode/playbooks/` |
|---|---|
| New or changed behavior | `feature.md` |
| Structure changes, behavior doesn't | `refactoring.md` |
| A measured slowness | `perf-issue.md` |
| A capture to diagnose: a CPU profile, trace, heap snapshot, spindump | `trace-forensics.md` |
| A live process that spins, leaks, or glitches, no capture yet | `runtime-forensics.md` |
| One metric pushed to a target over many tries; a port that must look identical; a blind comparison of skills or prompts | `hillclimb.md`; `visual-parity.md`; `eval.md` |
| A decision to make cheaply (which layout, which approach) | `prototype.md`. It doesn't ship. |
| "Until X passes", "keep going", unattended | `autonomous-run.md` |
| Work the user asked for as several PRs | `multi-phase-plan.md` for the plan file. A task that also asks to build phases builds the first by its own row; the rest are `남은 작업:` lines. |

No row fits → say so and plan the steps under [principles.md](principles.md).

- **A step that commits, pushes, opens, watches, or merges a PR is `work`'s Ship** ("Run Opening a PR", "commit liberally", "rebase into small ordered commits", "stage the commits so the failing repro lands first", "babysit"). Make no commits along the way, and where a playbook reverts a failed try, undo your own edit (never `git checkout` a file that holds accepted work): `branch-pr` groups the change into commits, and PR format comes from [conventions.md](../../../references/conventions.md).
- **A step that splits the work into PRs** ("stack follow-ups", "split it out and ship the structural change first") gives way to `work`'s one request, one PR; a bug or a missing feature found outside the request is a `남은 작업:` line.
- **"Trace the affected subsystem"** is `gbase:how`, skipped when the task names the files and the shape (`skip: the task names the files`).
- **"The control skill", "the matching surface"** is the repo's verify skill (`.claude/skills/verify-*/` or `.claude/skills/verify/`), else the CLI or the screen itself. Type check and tests alone are not the surface.
- **A step that writes a test** starts at [fast-tests.md](../../../references/fast-tests.md). A test suite to make faster is `perf-issue.md` in the order of [slow-suite.md](../../../references/slow-suite.md).
- **"Delegate to a subagent"** follows `work`'s subagent rule ([workers.md](workers.md)): `gbase:worker` for code, `gbase:scout` for reading, no `model`, no reasoning level. A single unit, a design call, or units that write the same files stay in the main session, even where the playbook calls delegation mandatory.
- **`architect`** runs on `work`'s "While working" bullet, which holds pstack's condition and the two skips; from here the file is `../../architect/SKILL.md`, and a skip is also the step's todo item. A task that lists files and to-dos says where the code goes, not what shape it takes, so such a list is not a reason to skip.
- **Another skill a step names** (`arena`, `interrogate`, `swarm`, `tdd`, `show-me-your-work`, a `principle-*`) is read at `../../<name>/SKILL.md` when that step is reached and the call it settles is still open. `/loop` is the session's `loop` skill when it has one.
- **A "throughput checkpoint"** stays as the playbook writes it: four todo items, or the one `n/a` line.
- **A question a playbook would ask** follows `work`'s Headless section, and a step that "waits for the operator" is a `결정 필요:` line in a headless run.
- **`multi-phase-plan.md` ends at the plan file** ("Do not implement"). When the task also asks to build phases, build the first by its own route after the plan is written; every later phase is a `남은 작업:` line that names the plan file.
- Any other Cursor name (`Task`, `AskQuestion`, a model slug, Bugbot, cloud agents): [pstack-adapter.md](../../../references/pstack-adapter.md).

Playbooks `work` doesn't route to, because a gbase skill does the job: `bug-fix.md` (`gbase:bug-fix`), `investigation.md` (`gbase:how` / `gbase:why`), `opening-a-pr.md`, `shipping.md`, `babysit.md` (`gbase:go`, `gbase:monitor`), `session-pickup.md` (`gbase:pickup`), `pause-safely.md` (`gbase:pause`), `authoring-a-skill.md` (the target repo's own skill rules). `autopilot-full.md` and `autopilot-stack.md` have each PR's owner merge on its own verdict; here `go` ships the request's one PR.
