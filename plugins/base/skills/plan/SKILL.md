---
name: plan
description: "Turns an idea or a vague request into a plan a work run can build without guessing: checks the premise, settles the decisions only the user can make, and ends with ordered steps that each carry their own check. Read-only. Use for 기획, 계획 세워, 설계해 줘, plan this, grill me, an idea, or a feature with open product choices. Not for a task that already names the change and its check."
allowed-tools: Read Glob Grep Bash Write Agent AskUserQuestion Skill
---

# /gbase:plan

Asked to start or create a new project in an empty or new folder, hand over to `gbase:new-project`, which calls this skill. A request for only a plan, or a call from it, stays here.

Decide before building. The output is a plan file that can be handed to `gbase:work` as it is. The interview is modeled on Matt Pocock's `grilling` (a design tree asked frontier by frontier) and the decision classes on gstack's `autoplan`; unlike both, it runs with or without a person and its steps are checked the way this harness ships.

## 출력 언어


사용자에게 보이는 글은 **한국어**로 쓰고, 코드·명령·상태 라벨·커밋·브랜치는 레포 관례를 따른다. 세부: [output-language.md](../../references/output-language.md).

## Headless

Before any `AskUserQuestion`, check `printenv AGENT_HEADLESS`; when it prints `1`, follow [headless.md](../../references/headless.md) instead of asking, and use the headless column of the table in step 3.

## Rules

- **No code, no commits.** The only file written is the plan. A prototype someone has to look at or use is named as a step (`gbase:mockup` for a screen, the Prototype route of `gbase:work` otherwise), not built here.
- **Facts are yours, decisions are the user's.** Never ask what you can look up: what the code does, what exists already, what a library supports, what the store or API allows. Send `subagent_type: "gbase:scout"` for anything that takes more than a few reads, and wait for it before the round goes out: a finding that lands while the user is answering changes a question they already have. A fact a small script settles (does the API return this, can the library do that) is run, not guessed: a throwaway in `mktemp -d`, nothing that signs up, pays, or posts; keep the result, not the code.
- **A finding is not an answer.** Research says what is possible; which way to go on a taste decision is still asked, with the finding in the question.
- **Quote the request.** The plan opens with the user's words verbatim. Everything else is marked as decided by the user, decided here, or assumed.

## 1. Premise

Read the request and the area of the repo it touches (`gbase:how` when the area is unfamiliar). Then answer, in the plan, with evidence:

1. What is the user trying to get, in one sentence, and who notices when it works?
2. What already exists that does part of it? Name files. Reuse beats new code.
3. What happens if nothing is built? A real cost, or a guess?
4. Is there a smaller thing that gets most of it?

If the answers say the request as stated is the wrong thing to build (it exists, it can't work, a tenth of it gets the result), that is a **direction change**: step 3 says what to do with it.

## 2. Design tree

List every decision the work needs before it can be built, and what each depends on: scope (what is in, what is explicitly out), behavior at the edges (empty, error, offline, first run, existing data), data shape and where it lives, what the user sees and where, how it reaches users (migration, flag, store review, deploy order), and how you will know it works. The **frontier** is the set of decisions whose prerequisites are settled.

## 3. Settle the frontier, round by round

Classify each frontier decision, then act:

| class | what it is | with a person | headless |
|---|---|---|---|
| mechanical | one clearly right answer given the repo and the request | decide, list it | decide, list it |
| taste | reasonable people would differ: a product choice, a tradeoff, a default | ask, with your recommendation | apply the recommendation, add a `결정 필요:` line |
| direction change | you recommend something other than what was asked | ask, alone, before anything else | keep the user's direction, add a `결정 필요:` line with your case |

Relayed (below) counts as "with a person": the questions go back to the caller instead of to `AskUserQuestion`.

Asking: one `AskUserQuestion` call per round carries the whole frontier of taste decisions (up to its limit; the rest wait a round). Put your recommended option first, say in its description what it costs and what the other option would cost, and word it so accepting every first option is a complete answer. This user answers in a word; never ask for prose, and never ask the same thing twice. A round's answers move the frontier: recompute it and ask the next round. Three rounds is normal.

**Relay.** When you were started by an agent that talks to the user for you (its brief says to return the questions), you can't ask and must not decide for the user. Do steps 1 and 2 and the mechanical decisions, then stop and return the round: each taste decision as a question with your recommended option first, what it costs, and the alternatives; a direction change alone, before anything else. Write no plan file yet. When the answers come back, recompute the frontier: return the next round, or finish with steps 4 and 5.

Stop when the frontier is empty: every fact you can reach from here looked up, nothing left silently assumed. `가정:` is for a fact that can't be checked from here, with what you tried and what would falsify it; listing one you could have looked up is not settling it.

## 4. Steps

One plan is one PR: one `gbase:work` run builds all of it. It is several PRs only when the user asked for that, the repo or team has its own PR practice (stacked PRs), or one deploy of the whole would break something (`gbase:compat-check`); the plan says which in one line and which steps go in each PR.

Order the work into steps:

- **Vertical.** A step goes through every layer it needs and can be shown or checked on its own. A step that is only "the schema" or only "the UI" is wrong unless nothing else can land first. Tests for a step are part of that step.
- **Its own check.** Each step names how its result is verified on the surface the user touches: a command and the output to expect, a screen and what it shows. "Tests pass" is not a check.
- **Order.** Each step lists the steps it is blocked by. What others depend on goes first; a mechanical change that touches everything (a rename, a retyped field) is expand, migrate in batches, contract.
- **Self-contained.** The plan is the whole task for a fresh session that has read nothing else, at any step: the user's decisions that apply, the files to start from, what is out of scope, the check.

## 5. Write the plan and report

Write `${GBASE_HOME:-$HOME/.gbase}/plans/<repo>-<slug>.md`:

```
# <title>
> <the request, verbatim>
## Premise        (the four answers, with files)
## Decisions      (table: decision | answer | by: user / plan / 가정 | why, with the link when it rests on a fact from outside the repo)
## Out of scope
## Steps          (numbered; each: what to build, files, blocked by, check)
## Open           (what only the user can still settle; empty when none)
```

Then report, in this order: the plan path as `plan: <absolute path>` at column 0; the decisions the user made and the ones made here, in a short table; the build as one `남은 작업: <what to build, and the plan's absolute path>` line at column 0 (a caller starts it as a work run; when the plan is several PRs, one line per PR, in order); and any `결정 필요:` lines last. Start nothing. With a person present, ask once whether to start building it with `gbase:work`; called from `gbase:new-project`, don't ask and return to it.
