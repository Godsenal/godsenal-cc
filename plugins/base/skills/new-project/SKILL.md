---
name: new-project
description: "Starts a new project from an idea: researches what would flip a decision, settles the decisions, writes principles and goals, and leaves an empty project that runs, with checks. Use to start or kick off a project in an empty or new folder ('새 프로젝트 시작하자', '사이드 프로젝트 시작할래'). Not for a repo with code."
allowed-tools: Read Glob Grep Bash Write Edit Agent AskUserQuestion Skill WebSearch WebFetch
---

# /gbase:new-project

From one line of idea to an empty project that runs. It calls the skills that already do each part and adds what they lack: the research before the decisions, one page of principles and goals, and the order. It builds no feature.

## 출력 언어

사용자에게 보이는 글은 **한국어**로 쓰고, 코드·명령·상태 라벨·커밋·브랜치는 레포 관례를 따른다. 세부: [output-language.md](../../references/output-language.md). 새 프로젝트의 `docs/` 글은 사용자가 쓰는 언어로 쓴다.

## Headless

Before any `AskUserQuestion`, check `printenv AGENT_HEADLESS`; when it prints `1`, follow [headless.md](../../references/headless.md) instead of asking. Nobody has approved the principles then: `docs/principles.md` opens with `> 초안: 주인이 아직 확인하지 않았다`, and the report asks for it on a `결정 필요:` line. Started by an agent that talks to the user for you, use `gbase:plan`'s **Relay**: write `docs/research.md`, return the round, and go on when the answers come back.

## 1. Folder and idea

- **Folder.** The one the user named, else the current one when it is empty (`.git` alone counts as empty), else `./<slug>`. A folder with code in it → say so and use `gbase:plan` or `gbase:setup` instead. A folder inside another repo's work tree → ask where it goes: a project nested in a repo gets committed into it. *headless:* with no answer, create nothing and end with a `결정 필요: … → 만들지 않음` line.
- **Resume.** `docs/research.md` or `docs/principles.md` from an earlier run is not "code in it": keep what is settled and start at the first step whose result is missing. While `docs/principles.md` is not committed yet, code beside it is that run's too: resume, don't hand over. When the date in `docs/research.md` is not today, look its prices, policies, and versions up again first.
- Quote the idea verbatim. No idea given → ask for it in one question; that is the only question before the research.

## 2. Research what would flip a decision

List what has to be decided, and sort it: what reading settles, what running settles, what only the user can settle.

- From the first two, pick the **3 to 5 questions whose answer would change a decision** ("no real-time connection there → turn-based instead"). None → write `조사: 건너뜀 (결정을 뒤집을 질문 없음)` in the report and go to 3. A question that changes nothing is not researched, however interesting.
- **Reading:** one `subagent_type: "gbase:scout"` per independent question, launched together. Brief: the question, the decision it touches, primary sources only (official docs, source, a price or policy page, the service itself), do the reading itself instead of handing it on, return the answer with links and what it couldn't confirm.
- **Running:** the smallest throwaway script in `mktemp -d`. Nothing that signs up, pays, or posts.
- Wait for all of them, then write `docs/research.md`: the date, then per question the answer, the link or command, and the decision it touches. A question is done when it has an answer or `확인 못 함` with where you looked; there is no second pass for completeness.
- A wide survey (market, competitors) only when the user asks for one: `deep-research` when the session has it.

The file is a dated snapshot. Nothing links to it, because a later run would read a stale fact as a current one.

## 3. Decide

`Skill(skill: "gbase:plan")` with the idea verbatim, the folder, the path of `docs/research.md`, and these words: *called from gbase:new-project; put the principles and goals draft in the last round; the build is the first version, on top of the empty project*. A finding is material for a question, never the user's answer to it. Look up the current version of anything the stack names; never write one from memory.

## 4. One page: `docs/principles.md`

Leave out a section that has nothing in it, and keep it to one page.

```markdown
# <project>
## 원칙          (about 5; each rejects something: "<A>와 <B>가 부딪히면 <A>")
## 목표          (each with how it is measured; a number nobody knows yet is `모름`)
## 확정 결정      (decision, why, link)
## 아직 또렷하지 않은 것   (a question that can't be asked sharply yet)
## 안 할 것
```

- A principle comes from the user's words or answers. One that any project would accept ("keep it simple") rejects nothing: drop it.
- A decision goes in only when it is hard to reverse, would puzzle a later reader, and had a real alternative. The rest stay in the plan file.
- What a check can enforce becomes a check in step 5, and the line names it.

**An Expo app** (iOS or Android through Expo) goes to gapp from here. `gapp:kickoff` in the session's skills → `Skill(skill: "gapp:kickoff")` with the folder, both `docs/` paths, the plan path, and the words *called from gbase:new-project; the decisions are settled; stop after scaffold*. The app exists then, so do step 5 from `AGENTS.md` on, and step 6. Not installed → say so with `/plugin install gapp@godsenal`, install nothing, and go on with step 5.

## 5. The empty project

- The stack's own generator at the version just looked up, then delete its sample content. `docs/` is already in the project folder and not committed, so generate in a new folder under `mktemp -d`, move the result in without its `.git`, and install there; never pass an overwrite or force flag, which can delete `docs/`. What is left starts, shows one line or one blank screen, and has a single test of something real. No feature, no designed screen: the first screen goes through `gbase:design` when it is built.
- `Read` [fast-tests.md](../../references/fast-tests.md) before you write the one test and its command: what later tests copy is settled here.
- One command each to run, to test, and to type-check or lint where the stack has one. No CI, deploy, or account setup.
- `AGENTS.md`: what the project is in one line, `## Commands` with those commands, and `Read docs/principles.md when two options conflict or when deciding whether to add a feature.` `CLAUDE.md` is the one line `@AGENTS.md`, so every agent reads the same file.
- `git init -b main` when there is no repo, then `Skill(skill: "gbase:setup")` with *called from gbase:new-project*. Its verify block belongs in `AGENTS.md`, over the command list.
- **Prove it.** Start the project and look at what it prints or shows. Then break each check on purpose once, see it fail, and put it back: a check that has never failed may be checking nothing.
- **First commit**, by hand and local, once everything above passes: `gbase:go` stops in a repo with no commits. Read `git status` first; no secret, no build output. Later work ships through `gbase:go` as usual.

**Never create a GitHub repo, push, or deploy on your own.** With a person, ask at the end whether to make a private one (recommended: not yet, until there is something to keep); otherwise it is a `결정 필요:` line that says `→ 만들지 않음`.

## 6. Report

What starts and with which command, what you saw; each check with its pass and the failure you forced; what the research changed; the decisions and who made them; the files and the commit. Then `plan: <absolute path>` and the first version as one `남은 작업:` line, both as `gbase:plan` printed them. Stop there.
