# Headless runs

Applies when `AGENT_HEADLESS=1`: no person is watching, so a question would hang or vanish. Every gbase skill that would call `AskUserQuestion` follows this instead. Unset, or any other value, means ask as usual. `AGENT_ASK_CMD` is only read under `AGENT_HEADLESS=1`.

## Instead of asking

1. Write the question as you would have asked it, with one recommended option and the others.
2. `AGENT_ASK_CMD` set → hand the question to it (below). An answer is applied as if the person had picked it.
3. No command, or no answer → apply the recommendation and continue. The recommendation is the skill's own `headless:` note when it has one; otherwise the reversible option that does less — leave the out-of-scope edit unapplied, keep the current approach, carry the finding in the report, skip the optional step. Never the option that deletes, overwrites, or widens the change.
4. Unless an answer came back, add a `결정 필요:` line to the final report.

A check-in ("continue?", "does this look right?") isn't a question here — continue.

## Irreversible steps stay closed

Merging, deploying (including a merge or push that triggers a deploy), force-pushing, rewriting pushed history, deleting data, publishing or store submission, paying, messaging people, committing a secret, and ticking a box the run has no evidence for (약관·법적 동의, 대표자·본인 확인 체크, 사실 진술 체크박스) are never taken on a recommendation or on an `AGENT_ASK_CMD` answer: runs decide the same box differently from one to the next. The step is not done; it gets a `결정 필요:` line saying what a person would do. A step the invocation itself requested (`--merge`), or a merge the environment file's `merge without asking:` line covers ([merge-scope.md](../skills/monitor/references/merge-scope.md)), still runs when the skill's own conditions hold without asking — a gate that would ask means the step is not done.

## End when the work ends

Don't schedule a wakeup, cron, or `sleep` as a fallback for a background agent or check — wait on the result itself (the agent's completion notice, or a foreground poll that returns within 5 minutes). Once the final report is written, stop. A fallback wakeup keeps a finished run open, and the caller waits on the process, not the report; it can also end the run on an empty turn that buries the `ship:` line. `scripts/gbase-run` runs with `--disallowedTools ScheduleWakeup,CronCreate`; a caller of its own should too.

## `AGENT_ASK_CMD`

The value is a shell command line. Call it once per question, in the foreground, with a 2-minute tool timeout:

```bash
sh -c "$AGENT_ASK_CMD \"\$@\"" ask "<question>" --recommend "<recommended option>" --option "<other option>" --option "<…>"
```

`sh -c` makes a value with arguments (`tool ask-human`) split the same way in bash and zsh; the question and options arrive as separate arguments, never re-parsed. The question must stand alone — include `file:line`, the failure, what each option does.

- Exit 0 with non-empty stdout → that text (trimmed) is the answer: an option label, or a person's free-text instruction.
- Exit 0 with empty stdout, a non-zero exit, or a timeout → no answer: apply the recommendation; the `결정 필요:` line ends with `· AGENT_ASK_CMD 에 넘김`.
- Don't ask the same question twice in one run. stderr is ignored.

## `결정 필요:` lines

One line per decision, at the end of the final report, each starting at column 0 so a caller can `grep '^결정 필요:'`:

```
결정 필요: <질문> → <적용한 것> (추천: <추천한 것>; 다른 선택지: <a> / <b>)
결정 필요: <되돌리기 어려운 단계> → 하지 않음 (추천: <추천한 것>; 사람이 할 일: <…>)
```

Each line stands alone: a bot that greps only these lines has to be able to ask the person from it. Name the thing in the line (the flag, the file, the PR number) instead of pointing at the report — no `위 2건`, `아래`, `이 PR의 2건`; two decisions are two lines. A line that only points back ("위 2건을 확인해 주세요", no options) can't be answered.

A step the caller put out of scope or forbade (push, PR, deploy: "do not push", "Out of scope: push/PR") gets no `결정 필요:` line; a `ship: skip — <reason>` line (or the usual `ship: local …`) says it wasn't done. Asking about it makes a decision the bot has to drop as noise.

`→` is followed by what this run actually applied; `추천:` is what the skill would pick with a person present, even when it equals the applied default. A caller parses these parts, so keep the order, the `; ` between them, and the ` / ` between options, and keep the reasoning out of the line — put it in the report above.

A skill called by another skill hands its lines up; the outermost skill's report carries all of them.

## `환경 문제:` lines

When the environment or the harness made the run go around something or leave it undone, say so in the final report, one line per problem at column 0:

```
환경 문제: <안 된 것> → <대신 한 것, 또는 못 한 것>
```

That covers a file or command that isn't there, a login or permission that failed, a tool that failed without saying so, instructions that contradict each other, and skill text that doesn't match what the repo or tool does. Name the thing (the path, the command, the skill file and its sentence) so the line can be acted on without the log. Nobody watches the run, so a problem it only worked around stays in the harness for the next run to hit; these lines are what its maintainer fixes from. A routine detour that changed nothing in the result (a retry that passed, a second search) gets no line, and a run that met no problem writes none (no `환경 문제: 없음`).

A `환경 문제:` line reports a fact and asks nothing; a choice a person has to make is a `결정 필요:` line. When one problem needs both, the `환경 문제:` line says what failed and the `결정 필요:` line asks.
