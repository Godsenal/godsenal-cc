---
description: Find skills that match your project's tech stack
---

$ARGUMENTS

## Skill Finder

Find and recommend Claude Code skills that match the current project's tech stack, then install the ones the user picks.

### 출력 언어

사용자에게 보이는 텍스트는 **한국어**로 쓴다 — 진행 보고, 추천 이유, 요약, `AskUserQuestion`의 질문·헤더·옵션·설명까지 전부.

영어 그대로 두는 것: 스킬/패키지/레포 이름, 파일 경로, 설치 명령어, 아래 리포트의 고정 헤딩과 표 헤더. 헤딩은 그대로 두되 채워 넣는 설명·추천 이유 문장은 한국어로 쓴다.

사용자가 다른 언어로 요청하면 그 언어를 따른다.

## Headless

Before any `AskUserQuestion`, check `printenv AGENT_HEADLESS`; when it prints `1`, follow [headless.md](../references/headless.md) instead of asking.

### What to search for

- No arguments: take the keywords from the project's stack (`package.json`, `CLAUDE.md`, or whatever manifest it has).
- Other arguments: they are the keywords.
- `--online`: also run `npx skills find <keyword>` (the skills.sh marketplace) for each keyword.

Always search the skill collections under `~/.claude/skills/` first, by directory name and `SKILL.md` description. Recommend only a skill you found there or in the marketplace output, and leave out one that doesn't fit the stack or is already installed (a folder with its own `SKILL.md` directly under `~/.claude/skills/` or the project's `.claude/skills/`). Take `<owner/repo>` only from the collection's git remote or the marketplace output; never guess it.

### Report

The detected stack, then one table per relevance level (`### High Relevance`, `### Medium Relevance`) with the columns `Skill | Source | Install Command`, and one line per skill on why it fits.

### Install

Nothing gets installed without the user choosing where. Ask with `AskUserQuestion` which skills to install and the scope: **project local** (`.claude/skills/`, recommended) or **global** (`~/.claude/skills/`). Then, per skill:

```bash
npx skills add <owner/repo@skill-name> -a claude-code -y      # project local
npx skills add <owner/repo@skill-name> -g -a claude-code -y   # global
```

Always pass `-a`: without it the CLI picks the agents itself (its config, or every agent it detects) and can leave their folders in the project root. Add another agent name to `-a` only when the user asks for it. The CLI also writes `skills-lock.json` in the project root on a project install; mention it in the report.
