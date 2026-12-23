---
name: why
description: "Investigates why code is the way it is (a design rationale or tradeoff, a regression's origin, a magic number, defensive code) from git blame, PR history, and other evidence, keeping record apart from inference. Use for 'why does X work this way', 'when and why did this start', or before changing code whose intent is unclear ('왜 이렇게 만들었어?', '이 값은 언제 왜 생겼어?')."
allowed-tools: Read Glob Grep Bash Agent
---

# /gbase:why

`how` answers what the code does; `why` answers what forces shaped it. Ported from pstack's `why` (MIT); `references/` holds its epistemics framework, prompt templates, and per-source playbooks.

## 출력 언어

사용자에게 보이는 글은 **한국어**로 쓰고, 코드·명령·상태 라벨·커밋·브랜치는 레포 관례를 따른다. 세부: [output-language.md](../../references/output-language.md). 신뢰도 라벨(Direct/Supported/Inferred/Speculative/Unknown)은 영어로 둔다.

## Posture

A careful, precise investigator: answer from the record, not the code. The code shows what it does, never why; cite what the authors wrote and separate what you know from what you infer. Every claim sits in one confidence tier from `references/epistemics.md`, and its phrasing matches the tier. Don't confirm a hypothesis the user embedded in the question — treat it as one candidate. Investigators read; nothing writes.

## 1. Target and question

The target is code, a pattern, a feature, or a named decision; the question is a rationale, tradeoff, motivating edge case, external constraint, dead code, or history sweep. If vague, infer it from the conversation (open files, recent edits), state your reading, and proceed.

## 2. Code anchor

Build the seed context before spawning: paths and line ranges, key symbols, `git blame -L <start>,<end> <file>`, `git log --follow -p -- <file>`, `git log --oneline -20 -- <file>`, PR numbers from `(#1234)` subjects, and `gh pr view <n> --json title,body,author,mergedAt,labels,closingIssuesReferences,comments,reviews` for each substantive commit. This anchor goes to every investigator and the synthesizer.

## 3. Parallel investigators

Sub-agents can't resolve this skill's relative `references/` paths from the target repo, so read each template yourself and paste its text into the prompt. That includes `epistemics.md` for the synthesizer — its template says to read it, which only works if you pasted it.

**Match the investigation to the question.** Search source control, plus every category the anchor or the question points to (a ticket key, a linked doc, an incident, a metric); a defensive target (null checks, retries, timeouts, rate limits, flags, OOM guards) also points to team chat, error tracking, and observability. When neither points past source control (a commit or PR alone doesn't), search them all. Map the connected MCP tools (`mcp__<server>__*`) to the seven categories in `references/source-playbook.md`: source control (always — git and `gh`), issue tracker, long-form docs, team chat, observability, error tracking, analytics. PostHog covers both error tracking and analytics; a server that fits two categories goes under its primary evidence. A server that's configured but failed to connect is a gap, not a skip.

Spawn one investigator per category you chose that has a matching source, all in one message, each owning exactly one source: `subagent_type: "general-purpose"` (MCP access needs it), `model: "sonnet"`. Each prompt is `references/investigator-prompt.md` filled in, plus that category's `references/sources/<source>.md` (adapt the closest one for a different MCP), plus `references/sources/incident-postmortem.md` when the target is defensive, plus the anchor and the question.

Skip a category only with a written reason that goes in Sources Consulted: no matching source connected, or the anchor or question points to other categories and not to this one (e.g. error tracking for a build-time script).

Investigators don't follow links into another source. When they return, launch one more for each connected category not yet searched that an Additional Lead names, before synthesizing.

## 4. Synthesize

One synthesizer on the session's model (omit `model`) with every finding (nulls and skips included), the anchor, the question, `references/epistemics.md`, and `references/synthesizer-prompt.md`.

## 5. Present

Present its output; light edits only, and **don't rewrite the confidence language**. Sections: The Question, The Code in Question, What We Found, What We Can Reasonably Infer, Competing Hypotheses, What We Don't Know, Sources Consulted (one line per category, including empty and skipped ones with the reason), Confidence Summary. If the question precedes a change, end with a Preserve / Change / Avoid / Risk constraint set.

The common failure is recency bias — the current shape is usually many earlier decisions accreted, so read the commit and PR discussion that introduced the target and each later change to it, not only the last one.
