#!/usr/bin/env python3
"""Repo checks for the godsenal marketplace — rules from CLAUDE.md that CI enforces.

Usage: python3 scripts/check.py [--base <git-ref>]
  --base  also check that every plugin with changed files bumped its version vs <git-ref>
"""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple, Union

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
MAX_SKILL_LINES = 500
MAX_DESCRIPTION = 1536
MAX_LANG_BLOCK = 560  # the full rule is references/output-language.md; a skill body keeps a line or two
LANG_BLOCK = "## 출력 언어"
MAX_README = 12_000

# Cross-skill contracts: each token must appear (case-insensitive) in every listed file.
# Changing one side without the other silently breaks the caller.
def skill(name):
    return f"plugins/base/skills/{name}/SKILL.md"


def shorts(name):
    return f"plugins/shorts/skills/{name}/SKILL.md"


def grader(case, name):
    return f"plugins/base/evals/{case}/graders/{name}.md"


BRANCH_PR = skill("branch-pr")
# go's branches: the pre-PR review (medium/high), the rest of the verification gate, --draft/--merge, and orchestrator runs
GO_REVIEW = "plugins/base/skills/go/references/review.md"
GO_VERIFY = "plugins/base/skills/go/references/verify.md"
GO_HIGH = "plugins/base/skills/go/references/high.md"  # read on `high` only: the independent behavior check, order-of-events checks
REVIEW_PROVEN = "plugins/base/skills/review/references/proven.md"
GO_DRAFT_MERGE = "plugins/base/skills/go/references/draft-merge.md"
GO_ORCH = "plugins/base/skills/go/references/orchestrated.md"
GO_DELTAS = "plugins/base/skills/go/references/deltas.md"  # read when stage-delta finds one stage's edits the other never saw
STAGE_DELTA = "plugins/base/skills/go/scripts/stage-delta"
WORK_PLAYBOOKS = "plugins/base/skills/work/references/playbooks.md"
PLAYBOOK_DIR = "plugins/base/skills/poteto-mode/playbooks"
# the parts of branch-pr and monitor that only some runs read; a token lives where that branch is written
PR_BODY = "plugins/base/skills/branch-pr/references/pr-body.md"
LOCAL_MODE = "plugins/base/skills/branch-pr/references/local-mode.md"
PREVIEW = "plugins/base/skills/branch-pr/references/preview.md"
REVIEW_POLICY = "plugins/base/skills/branch-pr/references/review-policy.md"
SHIP_PREP = "plugins/base/skills/branch-pr/scripts/ship-prep"
SETTLE = "plugins/base/skills/monitor/references/settle.md"
MERGE = "plugins/base/skills/monitor/references/merge.md"
CONFLICTS = "plugins/base/skills/monitor/references/conflicts.md"
COMMENTS = "plugins/base/skills/monitor/references/comments.md"
MERGE_SCOPE = "plugins/base/skills/monitor/references/merge-scope.md"
HELD_REPLIES = "plugins/base/skills/monitor/references/held-replies.md"
PR_STATUS = "plugins/base/skills/monitor/scripts/pr-status"
ORCHESTRATOR = "plugins/base/references/orchestrator.md"
HEADLESS = "plugins/base/references/headless.md"
HARNESS = "plugins/base/references/harness.md"
SESSION_HOOK = "plugins/base/hooks/session-start.md"
PR_GUARD = "plugins/base/hooks/pr-create-guard.py"
STALE_SESSION = "plugins/base/hooks/stale-session.py"
EGO_PROFILE = skill("ego-profile")
FACTORY = "plugins/base/.claude-plugin/factory.json"
POLISH_COMMENTS = "plugins/base/skills/polish/references/comments.md"  # polish's Pass 0: pstack's no-comments, read by path
ADDED_COMMENTS = "plugins/base/skills/polish/scripts/added-comments"
PREMISE = "plugins/base/references/premise.md"
REVIEW_TESTS = "plugins/base/skills/review/references/tests.md"
RUNNER = "scripts/gbase-run"
CONVENTIONS = "plugins/base/references/conventions.md"
ENVIRONMENT = "plugins/base/references/environment.md"
SETUP_ENV = "plugins/base/skills/setup/references/explore-environment.md"
TRACKER_FREE = [skill("work"), skill("go"), BRANCH_PR, skill("monitor"), PR_BODY, LOCAL_MODE, PREVIEW, REVIEW_POLICY, SHIP_PREP, GO_REVIEW, GO_VERIFY, GO_HIGH,
                GO_DRAFT_MERGE, GO_ORCH, SETTLE, MERGE, CONFLICTS, COMMENTS, HELD_REPLIES, MERGE_SCOPE, PR_STATUS]
TRACKER_NAMES = r"\b(jira|acli|atlassian|linear|asana|trello|youtrack)\b"
PSTACK_SYNC = "scripts/pstack-sync.py"
PSTACK_DOC = "plugins/base/references/pstack-sync.md"
REFS_WATCH = "scripts/refs-watch.py"
PSTACK_ADAPTER = "plugins/base/references/pstack-adapter.md"
TRIGGERS = "scripts/triggers.py"
BASELINE = "scripts/baseline.py"
BENCH = "scripts/bench/run"
RUNNER_DOC = "plugins/base/references/runner.md"  # the runner's usage and result.json, split out of orchestrator.md


class Contract(NamedTuple):
    name: str
    why: str
    checks: list[Union[tuple[str, list[str]], tuple[str, list[str], str]]]  # Union, not |: stock macOS python3 is 3.9


CONTRACTS = [
    Contract("compat-verdict", "branch-pr parses compat-check's verdict tokens", [
        ("⚠️ requires ordered rollout", [skill("compat-check"), BRANCH_PR]),
        ("- `✅ no special deploy ordering needed`", [skill("compat-check")],
         "compat-check's output template itself, not just prose that mentions the tokens"),
        ("- `⚠️ requires ordered rollout`", [skill("compat-check")],
         "compat-check's output template itself, not just prose that mentions the tokens"),
    ]),
    Contract("review-under-go", "go and monitor start review with these words, and review recognizes its mode by the same wording", [
        ("start at stage 2", [GO_REVIEW, skill("review")]),
        ("defer, don't ask", [GO_REVIEW, skill("review"), skill("monitor")]),
        ("one skeptic for low/medium", [skill("go"), GO_REVIEW, skill("review")]),
    ]),
    Contract("skills-in-subagents",
             "polish, review, compat-check, and unslop run in subagents so their bodies stay out of the main session, and a subagent can't ask", [
        ('skill(skill: "gbase:polish"', [skill("go")]),
        (r'skill(skill: \"gbase:review\"', [GO_REVIEW],
         "review.md writes the call inside a quoted prompt, so the backslash is part of the token"),
        ('skill(skill: "gbase:review"', [skill("monitor")]),
        ('skill(skill: "gbase:compat-check"', [BRANCH_PR]),
        ('skill(skill: "gbase:unslop"', [BRANCH_PR, skill("work")]),
        ("awaiting confirm", [skill("go"), skill("polish"), COMMENTS, CONFLICTS],
         "every polish launch says what a subagent that can't ask does"),
        ("subagent that can't ask", [skill("compat-check")]),
    ]),
    Contract("agent-env-probe", "go reads the orchestrator's AGENT_* variables with this one command", [
        ("printenv | grep '^agent_'", [skill("go"), GO_ORCH],
         "in go's Step 1 prose, runnable as written (a table cell needs the pipe escaped)"),
    ]),
    Contract("go-branch-references", "go's body names the reference each branch reads; the branch's tokens live in that file, not in the body", [
        ("references/review.md", [skill("go")]),
        ("references/verify.md", [skill("go")]),
        ("references/draft-merge.md", [skill("go")]),
        ("references/orchestrated.md", [skill("go")]),
    ]),
    Contract("high-verification",
             "high adds its verification in one file: an agent that didn't write the code runs the behavior check, and an open check holds the merge", [
        ("references/high.md", [skill("go")]),
        ("high.md", [GO_VERIFY]),
        ("risk line", [GO_HIGH, CONFLICTS], "monitor learns the tier from the PR body branch-pr wrote, not from a flag"),
        ("statechart", [GO_HIGH]),
        ("create-formal-verification-skill", [GO_HIGH]),
    ]),
    Contract("behavior-skip-unverified",
             "a skipped behavior check is unverified, not passed: a (확인) item in the PR, `open` in the evidence file, `unverified` in result.json", [
        ("behavior: skip", [skill("work"), GO_VERIFY, GO_HIGH, BRANCH_PR, PR_BODY, SHIP_PREP, ORCHESTRATOR]),
        ("(확인)", [GO_VERIFY, PR_BODY, SHIP_PREP, ORCHESTRATOR]),
        ('== "open"', [SHIP_PREP, RUNNER]),
        ("unverified", [GO_VERIFY, SHIP_PREP, RUNNER, RUNNER_DOC, ORCHESTRATOR]),
    ]),
    Contract("patch-id-reverify",
             "after a rebase or base merge on a high PR, pr-status compares patch ids and its next: line says whether to re-verify", [
        ("git patch-id", [PR_STATUS, CONFLICTS, ORCHESTRATOR]),
        ("pr-status script> patch", [CONFLICTS]),
        ("nothing to re-verify", [PR_STATUS, CONFLICTS]),
        ("one verifier", [PR_STATUS, CONFLICTS]),
    ]),
    Contract("review-proven-marks",
             "review marks a high finding a run proved, inside the finding cell, and keeps one no run could reach; the runner reads the table's columns", [
        ("references/proven.md", [skill("review")]),
        ("실행으로 확인됨", [REVIEW_PROVEN]),
        ("실행 증거 없음", [REVIEW_PROVEN]),
    ]),
    Contract("work-behavior-lines", "work hands go its surface verification so go doesn't run the behavior check twice", [
        ("`behavior:`", [skill("work"), skill("go"), GO_VERIFY]),
    ]),
    Contract("monitor-flags", "go calls monitor with these flags, and work adds --merge only when asked; monitor reads them by name", [
        ("--no-review", [skill("go"), skill("monitor")]),
        ("--draft", [skill("go"), GO_DRAFT_MERGE, skill("monitor")]),
        ("--merge", [skill("work"), skill("go"), GO_DRAFT_MERGE, GO_ORCH, skill("monitor")]),
        ("verified-locally", [GO_DRAFT_MERGE, SETTLE, MERGE, PR_STATUS],
         "go passes it with --merge when its checks passed in the run, and monitor hands it to pr-status's merge gate"),
    ]),
    Contract("verify-block", "setup writes the gbase:verify block in the target repo's CLAUDE.md that go's verification gate reads", [
        ("gbase:verify", [skill("setup"), skill("go"), GO_VERIFY]),
    ]),
    Contract("go-to-branch-pr-lines",
             "go hands branch-pr its risk tier, check results, and deferred findings as these lines; deferred findings land in the PR body's Review focus", [
        ("verification:", [skill("go"), BRANCH_PR]),
        ("risk:", [skill("go"), BRANCH_PR]),
        ("deferred:", [skill("go"), BRANCH_PR]),
        ("## review focus", [skill("go"), GO_DRAFT_MERGE, BRANCH_PR, PR_BODY, SHIP_PREP, ORCHESTRATOR]),
    ]),
    Contract("pause-commit-marker",
             "pause leaves a wip: commit whose body starts with Intent:, the marker pickup, go, and branch-pr use to recognize it before it is soft-reset into real commits", [
        ("intent:", [skill("pause"), skill("pickup"), skill("go"), BRANCH_PR]),
        ("git reset --soft", [BRANCH_PR]),
        ('"wip:"', [SHIP_PREP], "ship-prep does the reset; its marker is the same wip: + Intent: pair pause writes"),
    ]),
    Contract("backup-ref", "ship-prep backs the tree up under this ref on every branch-pr run, and the runner prunes old ones by the same prefix", [
        ("refs/gbase/backup/", [BRANCH_PR, SHIP_PREP, RUNNER]),
    ]),
    Contract("verify-skills", "create-verify generates .claude/skills/verify-* that go runs for touched features; go also runs pstack's .claude/skills/verify/", [
        (".claude/skills/verify-", [skill("create-verify"), GO_VERIFY]),
        (".claude/skills/verify/", [skill("create-verify"), GO_VERIFY, skill("setup")]),
    ]),
    Contract("orchestrator-ship",
             "when the orchestrator owns shipping, go passes branch-pr the owner and a PR body file, and both print the ship: / PR 본문 초안: lines the caller greps", [
        ("ship-owner: orchestrator", [GO_ORCH, BRANCH_PR]),
        ("pr-body-file:", [GO_ORCH, BRANCH_PR]),
        ("ship: local", [LOCAL_MODE, ORCHESTRATOR, SETTLE]),
        ("ship: skip —", [HEADLESS, ORCHESTRATOR], "a shipping step the caller put out of scope, not a decision"),
        ("pr 본문 초안:", [GO_ORCH, LOCAL_MODE, ORCHESTRATOR, RUNNER, SETTLE]),
    ]),
    Contract("pr-preview",
             "where the owner reads a change before its PR, ship-prep finds the setting, records the commit that was shown, and refuses to push "
             "another one; branch-pr writes the preview and asks, go resumes at a recorded commit, and the runner takes the stop for the run's end", [
        ("before the pr: preview", [ENVIRONMENT, CONVENTIONS, SETUP_ENV, ORCHESTRATOR, SHIP_PREP]),
        ("## shipping", [ENVIRONMENT, SETUP_ENV]),
        ("references/preview.md", [BRANCH_PR, ENVIRONMENT]),
        ("`preview:` line", [skill("go"), BRANCH_PR, PREVIEW]),
        ("preview: on —", [SHIP_PREP], "start's line for the setting; preview.md routes on the three states by name"),
        ("`preview: on`", [PREVIEW]),
        ("preview: prepared", [SHIP_PREP, PREVIEW]),
        ("preview: changed", [SHIP_PREP, PREVIEW]),
        ("ship-prep preview", [SHIP_PREP, PREVIEW]),
        ("--write", [SHIP_PREP, PREVIEW], "the script saves the preview file, so no tool permission decides whether it exists"),
        ("--reviewed", [SHIP_PREP, PREVIEW], "only a commit go reviewed is recorded as one a later go may skip its review for"),
        ('`"reviewed": true`', [skill("go")], "the key ship-prep writes with json.dumps, read by go's Step 1"),
        ('"reviewed": "--reviewed" in args', [SHIP_PREP]),
        ("`--preview`", [skill("go"), GO_DRAFT_MERGE, BRANCH_PR, PREVIEW], "a one-off request travels go → branch-pr's args → preview.md"),
        ("--no-preview", [SHIP_PREP, PREVIEW]),
        ('gbase/preview-$(git rev-parse head).json', [skill("go")],
         "go's Step 1 reads the state file by the commit's sha, so only the commit that was shown skips the review"),
        ('f"preview-{head}.json"', [SHIP_PREP], "the name go's Step 1 reads"),
        ('print(f"ship: local ', [SHIP_PREP], "the stop reports the same lines local mode does"),
        ("ship: local", [PREVIEW]),
        ("pr 본문 초안:", [PREVIEW, SHIP_PREP]),
        ("여기서 멈춤", [PREVIEW]),
        ("→ 열지 않음", [PREVIEW], "headless: the stop is a 결정 필요: line, not a recommendation applied"),
        ("`preview: <absolute path>`", [ORCHESTRATOR]),
        ("preview_file", [RUNNER, RUNNER_DOC]),
        ("and preview.search(text)", [RUNNER], "unshipped(): a run that stopped at the preview is not resumed to push"),
    ]),
    Contract("review-policy",
             "the environment file's reviewers, labels, and sign-off lines: ship-prep reads them and sends branch-pr to "
             "review-policy.md only when one is set, pr-status reads the sign-off line for monitor's fix commits by the same pattern, "
             "and an orchestrator-owned run reports reviewers and labels for the caller that opens the PR", [
        ("`review policy:`", [ENVIRONMENT, REVIEW_POLICY]),
        ('f"review policy: ', [SHIP_PREP]),
        ("review-policy.md", [ENVIRONMENT, CONVENTIONS, SETUP_ENV, LOCAL_MODE, ORCHESTRATOR, SHIP_PREP]),
        ("Reviewers:", [ENVIRONMENT, REVIEW_POLICY, SETUP_ENV]),
        ("Labels:", [ENVIRONMENT, REVIEW_POLICY, SETUP_ENV]),
        ("Commit sign-off: on", [ENVIRONMENT, REVIEW_POLICY, SETUP_ENV]),
        ("commit sign[- ]?off[`*_]*", [SHIP_PREP, PR_STATUS], "both scripts read the line by one pattern (test_shipping_setting.py)"),
        ('"--reviewer"', [SHIP_PREP]),
        ('"--label"', [SHIP_PREP]),
        ("requested: ", [SHIP_PREP, REVIEW_POLICY]),
        ("git rebase --signoff", [SHIP_PREP, REVIEW_POLICY]),
        ("`git commit -s`", [PR_STATUS, REVIEW_POLICY], "monitor's fix commits carry the trailer too"),
        ("never `--no-gpg-sign`", [SHIP_PREP, REVIEW_POLICY], "a commit that fails to sign stops the run"),
        ("never made with `--no-gpg-sign`", [PR_STATUS], "monitor's fix commits too"),
        ("`reviewers:`", [LOCAL_MODE, REVIEW_POLICY, RUNNER_DOC]),
        ("`reviewers: <login or org/team, …>`", [ORCHESTRATOR]),
        ('f"{k}: {', [SHIP_PREP], "start --local prints the reviewers: and labels: lines"),
        ('"reviewers"', [RUNNER]),
        ('"labels"', [RUNNER]),
        ("review-policy-adds-reviewers", ["plugins/base/evals/README.md"]),
        ("review-policy-off-reads-nothing", ["plugins/base/evals/README.md"]),
    ]),
    Contract("strict-review",
             "ship-prep names the repo's Claude Approvals policy files in one line and setup reads them with branch protection to draft the "
             "review-policy lines; both only read them", [
        ('f"approvals: {', [SHIP_PREP]),
        ("APPROVALS_FILE", [SHIP_PREP]),
        ("edits a policy file to get past it", [SHIP_PREP]),
        (".claude/approvals.yml", [SETUP_ENV]),
        ("required_linear_history", [SETUP_ENV]),
        ("required_signatures", [SETUP_ENV]),
        ("strict review:", [SETUP_ENV, "plugins/base/evals/README.md"]),
        ("Never edit a policy file", [SETUP_ENV]),
        ("setup-environment-strict-review", ["plugins/base/evals/README.md"]),
    ]),
    Contract("held-replies",
             "where the user posts their own replies to reviewers, pr-status finds the setting, tells monitor to post nothing, and remembers "
             "which comments already have a draft; monitor drafts and asks, and the runner takes unpushed comment fixes for the run's end", [
        ("review replies: draft", [ENVIRONMENT, CONVENTIONS, SETUP_ENV, ORCHESTRATOR, RUNNER_DOC, HELD_REPLIES, GO_DRAFT_MERGE]),
        ('review replies[`*_]*', [PR_STATUS], "the pattern that reads the environment file's line"),
        ("`replies: draft` line", [skill("monitor"), COMMENTS, HELD_REPLIES], "the line that sends monitor to held-replies.md"),
        ('f"replies: draft — ', [PR_STATUS]),
        ("references/held-replies.md", [skill("monitor"), ENVIRONMENT, PR_STATUS]),
        ("--hold-replies", [skill("monitor"), skill("go"), GO_DRAFT_MERGE, HELD_REPLIES, ENVIRONMENT, PR_STATUS],
         "a one-off request travels go → monitor's args → pr-status"),
        ("--post-replies", [skill("monitor"), skill("go"), GO_DRAFT_MERGE, HELD_REPLIES, ENVIRONMENT, PR_STATUS], "the request wins over the file"),
        ("pr-status\" drafted", [HELD_REPLIES], "the command that records the drafts"),
        ('args[0] == "drafted"', [PR_STATUS]),
        ("댓글 | 판단 | 수정 커밋 | 답글 초안", [HELD_REPLIES, PR_STATUS], "the table the user reads is the one the script prints"),
        ("`held replies`", [HELD_REPLIES]),
        ('f"held replies: ', [PR_STATUS]),
        ("new comment since a draft", [HELD_REPLIES, PR_STATUS]),
        ("`next: post`", [HELD_REPLIES]),
        ('f"post — ', [PR_STATUS]),
        ('f"held — ', [PR_STATUS], "a watch with nothing left but held drafts has to end"),
        ("(답글 초안)", [HELD_REPLIES, PR_STATUS, ORCHESTRATOR], "a held comment still needs a person: the settle verdict says so"),
        ("`reply drafts: <path>`", [HELD_REPLIES]),
        ('f"reply drafts: {', [PR_STATUS]),
        ("`reply drafts: <absolute path>`", [ORCHESTRATOR]),
        ("reply_drafts_file", [RUNNER, RUNNER_DOC]),
        ("fixes_wait_on_held_replies = REPLY_DRAFTS.search(text)", [RUNNER], "unshipped(): a run whose comment fixes wait unpushed is not resumed to push them"),
        ("→ 올리지 않음", [HELD_REPLIES], "headless: holding is a 결정 필요: line, and nothing is posted on a recommendation"),
        ("wait --handled", [HELD_REPLIES, SETTLE], "the headless path reuses settle.md's local-commit rules instead of restating them"),
        ("`agent_ship_owner=orchestrator` section", [HELD_REPLIES]),
        ("## `agent_ship_owner=orchestrator`", [SETTLE]),
        ("what the team sees", [SETUP_ENV]),
    ]),
    Contract("merge-scope",
             "the environment file's one line that lets a PR merge without being asked for: pr-status reads it and prints next: merge, monitor "
             "judges the screen flow by merge-scope.md, and every sentence that says when a merge happens names this case too", [
        ("merge without asking: screen flow unchanged", [ENVIRONMENT, CONVENTIONS, SETUP_ENV, ORCHESTRATOR, MERGE_SCOPE, GO_DRAFT_MERGE]),
        ("`merge without asking:` line", [HEADLESS, GO_ORCH, ORCHESTRATOR, FACTORY]),
        ("merge without asking[`*_]*", [PR_STATUS], "the pattern that reads the environment file's line"),
        ("`next: merge`", [skill("work"), skill("go"), SETTLE, MERGE_SCOPE]),
        ("next: merge — ", [PR_STATUS]),
        ("references/merge-scope.md", [PR_STATUS, ENVIRONMENT, HEADLESS, ORCHESTRATOR, GO_DRAFT_MERGE]),
        ("(merge-scope.md)", [MERGE, SETTLE]),
        ("--no-merge", [PR_STATUS, skill("work"), skill("go"), GO_DRAFT_MERGE, GO_ORCH, skill("monitor"), MERGE_SCOPE, ENVIRONMENT],
         "a request not to merge travels work → go → monitor's args → pr-status, and wins over the file"),
        ("`merge scope:` line", [MERGE_SCOPE]),
        ("merge scope: none — ", [PR_STATUS], "an unreadable file or another value merges nothing"),
        ("→ 하지 않음", [MERGE_SCOPE], "headless: a changed or unclear screen flow is a 결정 필요: line, never a merge"),
    ]),
    Contract("pr-base-and-head",
             "ship-prep names the PR's branch and base itself, because gh guesses both from the fetched refs and the default branch", [
        ('"--head", pr_head(', [SHIP_PREP]),
        ('["--base", target]', [SHIP_PREP]),
        ("base branch[`*_]*", [SHIP_PREP, PR_STATUS], "the pattern that reads the environment file's line; pr-status keeps the branch it names from being deleted"),
        ("gh-merge-base", [SHIP_PREP, CONVENTIONS, ENVIRONMENT]),
        ("`--base <branch>`", [PREVIEW], "open refuses a base other than the one the preview showed"),
        ("`Base branch:`", [CONVENTIONS, SETUP_ENV, SHIP_PREP]),
        ("`Base branch: <branch>`", [ENVIRONMENT]),
        ("--base <branch>", [CONVENTIONS, BRANCH_PR, SHIP_PREP, PR_GUARD]),
    ]),
    Contract("pr-create-guard",
             "the hook refuses a hand-run gh pr create in a repo that uses gbase and names ship-prep open as the way, so ship-prep has to be "
             "able to open every PR it sends there; it finds such a repo by the two marks setup writes", [
        ("skills/branch-pr/scripts/ship-prep", [PR_GUARD, ORCHESTRATOR]),
        ("gbase.conventions", [PR_GUARD, SETUP_ENV]),
        ("<!-- gbase:verify:start -->", [PR_GUARD, skill("setup")]),
        ("pr-create-guard.sh", ["plugins/base/hooks/hooks.json"]),
        ("pr-create-guard.py", ["plugins/base/hooks/pr-create-guard.sh", ORCHESTRATOR]),
        ("GBASE_PR_BY_HAND", [PR_GUARD, "README.md"], "the one way past it, for a PR the user said to open by hand"),
    ]),
    Contract("stale-session",
             "a session that runs an older gbase than the installed one says so on a prompt; a UserPromptSubmit hook that exits 2 blocks the "
             "prompt, and python exits 2 when the script is gone, so the command in hooks.json has to end in exit 0", [
        ("hooks/stale-session.py\\\" 2>/dev/null || exit 0", ["plugins/base/hooks/hooks.json"]),
        ("/reload-plugins", [STALE_SESSION, "README.md"], "what moves a running session to the installed version"),
    ]),
    Contract("ego-approvals", "who presses what in the browser: approvals in a signed-in account are the agent's, proving who you are is the user's", [
        ("**에이전트가 직접 누른다.**", [EGO_PROFILE]),
        ("비밀번호, 인증 코드, 2단계 인증, 로봇 확인, 결제, 약관 동의", [EGO_PROFILE]),
        ("동의·확인 버튼은 직접 누른다", ["plugins/app/skills/analytics/SKILL.md"]),
    ]),
    Contract("pr-url-line", "agent-owned runs: branch-pr prints the PR URL, go carries it up, the runner parses it into pr_url", [
        ("`pr: <url>`", [skill("go"), GO_ORCH, BRANCH_PR, ORCHESTRATOR, RUNNER, FACTORY]),
        ('print(f"pr: {', [SHIP_PREP], "the script prints the line the skill promises"),
        ("pr_url", [RUNNER_DOC, RUNNER]),
    ]),
    Contract("conventions", "conventions.md holds the one setting > convention > default order; the runner reads its branch prefix key", [
        ("gbase.branchprefix", [CONVENTIONS, RUNNER_DOC, RUNNER]),
        ("references/conventions.md", [BRANCH_PR, MERGE]),
    ]),
    Contract("environment-file",
             "the user's environment file says how a ticket is read and which write-backs are on; skills only say the verb, and ship-prep's environment: line sends branch-pr to its Shipping it section", [
        ("gbase.conventions", [CONVENTIONS, ENVIRONMENT, skill("work"), SHIP_PREP, SETUP_ENV]),
        ("references/environment.md", [skill("work"), skill("setup"), SETUP_ENV]),
        ("(environment.md)", [CONVENTIONS]),
        ("references/explore-environment.md", [skill("setup")]),
        ("`environment:` line", [ENVIRONMENT]),
        ('"environment: ', [SHIP_PREP]),
        ("shipping it", [ENVIRONMENT, SHIP_PREP]),
        ("## write-back", [ENVIRONMENT]),
        ('"fetch the ticket"', [ENVIRONMENT]),
        ("link the pr on the ticket", [ENVIRONMENT, SETUP_ENV]),
        ("ticket: <key> → not read", [ENVIRONMENT]),
        ("is not permission", [ENVIRONMENT]),
        ("draft only", [SETUP_ENV]),
    ]),
    Contract("settle-line", "monitor --until-settled ends with a settle: line that pr-status prints and the orchestrator reads", [
        ("--until-settled", [skill("monitor"), SETTLE, GO_ORCH, ORCHESTRATOR]),
        ("settle: 수렴", [SETTLE, PR_STATUS, ORCHESTRATOR]),
        ("settle: 미확정", [SETTLE, PR_STATUS, ORCHESTRATOR]),
        ("settle: 사람 필요", [SETTLE, PR_STATUS, ORCHESTRATOR]),
    ]),
    Contract("pr-status-lines", "monitor acts on pr-status's output lines and flags: a line or flag the skill or a reference names is one the script prints or takes", [
        ('"conflict — ', [PR_STATUS]),
        ("| `conflict` |", [skill("monitor")]),
        ('"comments — ', [PR_STATUS]),
        ("| `comments` |", [skill("monitor")]),
        ('"ci — ', [PR_STATUS]),
        ("| `ci` |", [skill("monitor")]),
        ('"notes — ', [PR_STATUS]),
        ("`notes`", [skill("monitor")], "no row of its own: the script's line says what to do with a bot's comment"),
        ('"settled — ', [PR_STATUS]),
        ("| `settled` |", [skill("monitor")]),
        ('"limit — ', [PR_STATUS]),
        ("`next: limit`", [SETTLE]),
        ('"give up — ', [PR_STATUS]),
        ("`give up`", [skill("monitor"), SETTLE]),
        ('"unstarted — ', [PR_STATUS]),
        ("`unstarted`", [skill("monitor")]),
        ("merge: gate passed", [PR_STATUS, MERGE]),
        ("merge: not now", [PR_STATUS, MERGE]),
        ("merge: retarget stacked pr first", [PR_STATUS, MERGE]),
        ("--handled", [PR_STATUS, SETTLE]),
    ]),
    Contract("approval-wait",
             "a green PR that waits on a person's approval is reported as that: pr-status prints whose and how many, monitor's settle and "
             "merge references name the lines, the orchestrator reads it as 사람 필요, and a draft waits on none so --draft can still flip it", [
        ('"approval — ', [PR_STATUS], "a watch with nothing left but an approval has to end"),
        ("승인 대기", [PR_STATUS, SETTLE, ORCHESTRATOR]),
        ("(CODEOWNERS)", [PR_STATUS, ORCHESTRATOR]),
        ("review required (", [PR_STATUS, MERGE]),
        ("no approval still due", [MERGE]),
        ("required_pull_request_reviews", [PR_STATUS], "the required count; rulesets are read too"),
        ('if snap["draft"] or (', [PR_STATUS]),
        ("approval-required-settles", ["plugins/base/evals/README.md"]),
    ]),
    Contract("claude-approvals-check",
             "a red \"Claude Approvals\" check is a policy waiting on people (the claude-approvals skill), not a CI failure: pr-status names it "
             "under the approval wait or `next: policy` (a line that says what to do itself), never `ci`, and settle and the orchestrator read the same words", [
        ('APPROVALS_CHECK, HUMAN_REVIEW = "Claude Approvals", "Waiting on human review"', [PR_STATUS]),
        ('"policy — ', [PR_STATUS]),
        ("; Claude Approvals: <title>", [SETTLE, ORCHESTRATOR]),
        ("class ClaudeApprovalsCheck", ["scripts/test_pr_status.py"]),
    ]),
    Contract("ship-prep-lines", "branch-pr acts on ship-prep's output lines and flags: a line the skill or a reference names is one the script prints", [
        ('"ask: ', [SHIP_PREP]),
        ("`ask:` lines", [BRANCH_PR]),
        ("branch plan:", [SHIP_PREP, BRANCH_PR]),
        ("--partial", [SHIP_PREP, BRANCH_PR]),
        ("--remote", [SHIP_PREP, BRANCH_PR]),
        ("ship-prep start --local", [LOCAL_MODE]),
        ("ship-prep check", [LOCAL_MODE]),
        ("ship-prep assets", [PR_BODY, LOCAL_MODE]),
        ("compat: run", [BRANCH_PR, SHIP_PREP]),
        ("compat: skip", [BRANCH_PR, SHIP_PREP]),
    ]),
    Contract("split-out-branches",
             "monitor's and branch-pr's bodies name the script and the reference each branch reads, and pr-status's next: lines name the same reference; "
             "the branch's tokens live in that file, not in the body", [
        ("scripts/pr-status", [skill("monitor")]),
        ("references/settle.md", [skill("monitor")]),
        ("references/merge.md", [skill("monitor")]),
        ("references/comments.md", [skill("monitor"), PR_STATUS]),
        ("references/conflicts.md", [skill("monitor"), PR_STATUS]),
        ("scripts/ship-prep", [BRANCH_PR]),
        ("references/pr-body.md", [BRANCH_PR]),
        ("references/local-mode.md", [BRANCH_PR]),
    ]),
    Contract("decision-line", "headless runs report a question as a 결정 필요: line, and the runner splits it on these keys into recommend / options / human", [
        ("결정 필요:", [HEADLESS, ORCHESTRATOR, RUNNER]),
        ("(추천:", [HEADLESS, RUNNER]),
        ("다른 선택지", [HEADLESS, RUNNER]),
        ("사람이 할 일", [HEADLESS, RUNNER]),
    ]),
    Contract("reported-problem-line",
             "a headless run reports what the environment or harness got wrong as 환경 문제: lines; go's orchestrated.md and the bare-task "
             "paragraph carry the format to runs that never open headless.md, and the runner reads the lines into reported_problems", [
        ("환경 문제:", [HEADLESS, GO_ORCH, ORCHESTRATOR, RUNNER, HARNESS, RUNNER_DOC]),
        ("reported_problems", [RUNNER, RUNNER_DOC]),
    ]),
    Contract("no-wakeups", "headless forbids wakeups in prose; the runner enforces it by denying the tools", [
        ("schedulewakeup,croncreate", [HEADLESS, RUNNER_DOC, RUNNER]),
    ]),
    Contract("bare-task-forbid-list",
             "bare task runs load no skill: the runner (and a bot's direct template, via harness.md) carries the forbid list", [
        ("대표자·본인 확인 체크", [HEADLESS, ORCHESTRATOR, RUNNER, HARNESS]),
    ]),
    Contract("settle-local-fixes", "settle keeps fixes local and pushes only when the agent owns shipping", [
        ("agent_ship_owner=orchestrator", [GO_ORCH, skill("monitor"), SETTLE, skill("review"), ORCHESTRATOR]),
        ("푸시 대기:", [SETTLE, ORCHESTRATOR]),
    ]),
    Contract("evidence-file",
             "go and reproduce write the evidence file format; it records what a check ran on, and a `differs:` input becomes a Review focus item", [
        ("agent_evidence_file", [GO_ORCH, skill("reproduce"), SETTLE, ORCHESTRATOR]),
        ("`input`", [ORCHESTRATOR, GO_VERIFY, GO_ORCH, skill("reproduce")]),
        ("differs:", [ORCHESTRATOR, GO_VERIFY, skill("reproduce"), BRANCH_PR, PR_BODY]),
        ("input differs from report", [ORCHESTRATOR, skill("reproduce")]),
    ]),
    Contract("unreviewed-conflict-resolution",
             "a conflict resolution that combined both sides and got no review is pushed only with this evidence line", [
        ("conflict resolution unreviewed", [CONFLICTS]),
    ]),
    Contract("bug-fix-reproduce", "bug-fix starts with gbase:reproduce, which only writes the failing check; the fix stays in bug-fix", [
        ("gbase:reproduce", [skill("bug-fix"), skill("reproduce")]),
    ]),
    Contract("bug-fix-check-gap",
             "bug-fix's step 7 reports why an existing check missed the bug on a `check gap:` line, and the eval that "
             "plants a test with a wrong expected value greps for it", [
        ("check gap: fixed", [skill("bug-fix"), grader("bug-fix-fixes-check-that-missed-it", "check-gap-fixed-line")]),
        ("check gap: none", [skill("bug-fix")]),
    ]),
    Contract("session-hook-routing",
             "the session hook routes to work (and plan) by the same criteria as work's description; when to hand work to "
             "gbase:scout or gbase:worker is said in work's body and the two agents' descriptions, and the hook gives no delegation order", [
        ("`gbase:work`", [SESSION_HOOK]),
        ("gbase:scout", [skill("work")]),
        ("gbase:worker", [skill("work")]),
        ("changes a signature other files call", [skill("work"), SESSION_HOOK]),
        ("a diagnosis from a trace or profile", [skill("work"), SESSION_HOOK]),
        ("asked for as several prs", [skill("work"), SESSION_HOOK]),
        ("`gbase:plan`", [SESSION_HOOK, skill("work")]),
    ]),
    Contract("work-poteto-mode",
             "work is poteto-mode inside gbase: it routes to pstack's playbooks by the table in playbooks.md, which it reads only "
             "once a playbook route is picked, and reads the principle leaves through principles.md only when a call hinges on one", [
        ("../poteto-mode/playbooks/", [skill("work")]),
        ("references/playbooks.md", [skill("work")]),
        ("pstack-adapter.md", [WORK_PLAYBOOKS]),
        ("feature.md", [WORK_PLAYBOOKS]),
        ("benchmark-checklist", [skill("work")]),
        ("references/principles.md", [skill("work")]),
        ("root cause before smallest", ["plugins/base/skills/work/references/principles.md"]),
        ("references/correction.md", [skill("work")]),
    ]),
    Contract("architect-condition",
             "architect runs on pstack's condition (a signature, type, or data shape other functions use), stated in work's bullet, "
             "with the two skips a run has to meet in the body it reads (no 1.81.0 run opened playbooks.md, where they used to be), "
             "and in bug-fix for a run that starts there; a task that lists files and to-dos is not a skip", [
        ("../architect/skill.md", [skill("work"), skill("bug-fix")]),
        ("../../architect/skill.md", [WORK_PLAYBOOKS]),
        ("skip: shape given", [skill("work"), skill("bug-fix"), "plugins/base/evals/shape-given-skips-architect/recorded/skip-reason-left.md"]),
        ("skip: inside one function", [skill("work")]),
        (")/architect/", [grader("one-function-change-skips-architect", "no-architect-read"),
                          grader("cover-bug-fix-starts-with-reproduce", "no-architect-read"),
                          grader("shape-given-skips-architect", "no-architect-read")]),
        ("architect/skill", [grader("architect-read-before-cross-boundary-feature", "architect-read"),
                             grader("architect-read-before-cross-boundary-feature", "no-edit-before-architect"),
                             grader("bug-fix-shared-signature-reads-architect", "architect-read"),
                             grader("bug-fix-shared-signature-reads-architect", "no-src-edit-before-architect")]),
        ("not_contains", [grader("architect-read-before-cross-boundary-feature", "no-edit-before-architect"),
                          grader("bug-fix-shared-signature-reads-architect", "no-src-edit-before-architect")]),
        (")/(?:figure-it-out|interrogate|architect|arena|swarm)/", [grader("small-fix-skips-playbooks", "no-deep-read")],
         "the grader wants the five deep-skill names behind (?:skills|\\.\\.)/ or in front of SKILL\\.md, so a checkout path that ends in one of them is not a read"),
        ("kept and dropped", [skill("work")]),
    ]),
    Contract("polish-comment-pass",
             "polish's Pass 0 is pstack's no-comments: the script decides whether it runs, go passes the tier and carries what stays open", [
        ("next: comment pass", [ADDED_COMMENTS, skill("polish"), POLISH_COMMENTS]),
        ("next: skip", [ADDED_COMMENTS, skill("polish")]),
        ("next: read the diff yourself", [ADDED_COMMENTS, skill("polish")]),
        ("scripts/added-comments", [skill("polish")]),
        ("references/comments.md", [skill("polish"), ADDED_COMMENTS]),
        ("../../no-comments/skill.md", [POLISH_COMMENTS]),
        ("gbase:comment-sicko", [POLISH_COMMENTS]),
        ("risk: <tier>", [skill("go")]),
        ("stays deleted", [skill("go")], "go's main session once restored a constraint comment polish had deleted"),
        ("`comments:`", [skill("go"), GO_VERIFY, GO_DRAFT_MERGE, POLISH_COMMENTS]),
        ("comments: skip —", [ADDED_COMMENTS, skill("polish")]),
        ("don't encode", [POLISH_COMMENTS]),
        ('"skills/polish/references/comments.md"', ["scripts/pstack/lock.json"]),
    ]),
    Contract("go-stage-deltas",
             "polish and the finder run in parallel: stage-delta snapshots the tree, and its next: lines send polish's code edits to review and review's new comments to polish's comment pass", [
        ("stage-delta\" mark <risk>", [skill("go")], "every go run takes the mark in Step 2, so the script, not a reference, says whether a finder is owed"),
        ("stage-delta mark", [GO_REVIEW, STAGE_DELTA]),
        ("— owed", [GO_REVIEW, STAGE_DELTA]),
        ('f"code-review {risk}"', [STAGE_DELTA], "every tier owes a finder before the PR: a low-risk PR reviewed by monitor after it opened took a commit and a CI rerun per fix"),
        ("next: wait for the finder", [STAGE_DELTA]),
        ("stage-delta polish", [GO_REVIEW, GO_VERIFY, STAGE_DELTA]),
        ("stage-delta review", [GO_REVIEW, STAGE_DELTA]),
        ("next: review the polish delta", [STAGE_DELTA, GO_DELTAS, GO_VERIFY]),
        ("next: comment pass on review's fixes", [STAGE_DELTA, GO_DELTAS]),
        ("next: nothing to review", [STAGE_DELTA]),
        ("next: nothing to polish", [STAGE_DELTA]),
        ("next: read the diff yourself", [STAGE_DELTA]),
        ("polish: skip — no code line in the change", [STAGE_DELTA]),
        ("polish: skip", [STAGE_DELTA, GO_REVIEW],
         "on low, a docs-only change launches the finder alone; review.md then judges its findings without a polish delta"),
        ("mark: none — git failed", [STAGE_DELTA],
         "a mark git refuses still names what to launch: told only to read the diff, eval runs launched no polish"),
        ('"references" / "deltas.md"', [STAGE_DELTA], "the next: line names deltas.md by its absolute path"),
        ("[deltas.md](deltas.md)", [GO_REVIEW, GO_VERIFY]),
        ('"polish" / "scripts" / "added-comments"', [STAGE_DELTA],
         "stage-delta loads polish's comment detection by path, so a change to added-comments' families/has_comment/scan reaches it"),
        ("../../polish/references/comments.md", [GO_DELTAS]),
        ("risk: low", [GO_DELTAS], "a pass over review's fixes deletes only, so it leaves no code a reviewer has to read again"),
    ]),
    Contract("premise-after-two-fixes",
             "a check still failing after two fixes: verify.md, monitor's ci row, and pr-status's ci line all point at premise.md, which writes the premise, makes one observation, and stops with no third fix", [
        ("../../references/premise.md", [GO_VERIFY, skill("monitor"), PR_STATUS]),
        ("principle-attack-the-premise/skill.md", [PREMISE]),
        ("write the premise", [PREMISE]),
        ("one observation", [PREMISE]),
        ("no third fix", [PREMISE, PR_STATUS]),
        ("a third fix included", [GO_VERIFY]),
        ("결정 필요: <체크>가 수정 두 번 뒤에도 실패", [PREMISE]),
        ('"references/premise.md"', ["scripts/pstack/lock.json"]),
    ]),
    Contract("review-test-files",
             "a test the target adds, changes, or deletes: review itself judges it against the two imagined edits, its mocks, and whether it got easier, and a test that fails one is never auto-fixed, by polish either, which runs first", [
        ("an edit that changes what a test checks", [skill("polish")]),
        ("references/tests.md", [skill("review")]),
        ("principle-test-behavior-not-implementation/skill.md", [REVIEW_TESTS]),
        ("break the behavior", [REVIEW_TESTS]),
        ("change the internals", [REVIEW_TESTS]),
        ("does a mock answer like the real thing", [REVIEW_TESTS]),
        ("did a test get easier", [REVIEW_TESTS]),
        ("no agent is launched", [REVIEW_TESTS]),
        ("never auto-fixed", [REVIEW_TESTS]),
        ("no skeptic is launched for these alone", [REVIEW_TESTS]),
        ('"skills/review/references/tests.md"', ["scripts/pstack/lock.json"]),
    ]),
    Contract("failed-check-suspects-the-look",
             "a check that fails: verify.md suspects how it looked before the code, and its behavior check is a command that reruns the same comparison", [
        ("suspect how you looked", [GO_VERIFY]),
        ("reruns the same comparison", [GO_VERIFY]),
    ]),
    Contract("explain-the-number", "a number to measure: work's route sentence names this leaf ahead of benchmark-checklist", [
        ("../principle-explain-the-number/skill.md", [skill("work")]),
    ]),
    Contract("lessons-line", "content runs report lessons instead of editing the harness; the runner hands them to a work run", [
        ("교훈:", [shorts("content-common"), shorts("shorts-common"), skill("design-taste"), ORCHESTRATOR, RUNNER, FACTORY]),
    ]),
    Contract("design-taste",
             "design, mockup, and gapp's design load the user's taste rules before drawing; work loads them before screen work, and its workers do too (they don't inherit loaded skills)", [
        ('Skill(skill: "gbase:design-taste")', [skill("design")]),
        ("gbase:design-taste", [skill("mockup"), "plugins/app/skills/design/SKILL.md", skill("work"),
                                "plugins/base/skills/work/references/workers.md", "plugins/base/agents/worker.md"]),
    ]),
    Contract("worker-base", "an isolated worker starts from the default branch, so its brief moves it to the parent's commit first", [
        ("git switch --detach <your head sha>", ["plugins/base/skills/work/references/workers.md"]),
    ]),
    Contract("design",
             "design sizes UI work and offers a mockup; design-taste sends a new screen, a landing page, or a full redesign to it, which is how work reaches it; a mockup round skips it, and gapp's design and landing say who does what", [
        ('Skill(skill: "gbase:design")', [skill("design-taste")]),
        ("a `gbase:mockup` round", [skill("design-taste")]),
        ("`/gbase:mockup <request>`", [skill("design")]),
        ("`gbase:design`", ["plugins/base/skills/work/references/workers.md", "plugins/app/skills/design/SKILL.md", "plugins/app/skills/landing/SKILL.md"]),
    ]),
    Contract("screen-rules",
             "screen.md holds the rules for every screen edit and check; work, workers, and mockup load only design-taste, so it names the file as design does, and both say a rule the project wrote down wins", [
        ("references/screen.md", [skill("design"), skill("design-taste")]),
        ("a design rule the project wrote down", [skill("design"), skill("design-taste")]),
        ("a rule the project wrote down", ["plugins/base/skills/design/references/screen.md"]),
    ]),
    Contract("design-refs",
             "design runs the reference step before a new screen or a full redesign; workers get the report instead of repeating it, and gapp's design and kickoff suggest it", [
        ('Skill(skill: "gbase:design-refs")', [skill("design")]),
        ("gbase:design-refs", ["plugins/base/skills/work/references/workers.md", "plugins/app/skills/kickoff/SKILL.md", "plugins/app/skills/design/SKILL.md"]),
        ("gbase:design-taste", [skill("design-refs")]),
    ]),
    Contract("runner-flags", "runner.md documents the flags gbase-run parses", [
        ("--exclusive", [RUNNER_DOC, RUNNER]),
        ("--max-turns", [RUNNER_DOC, RUNNER]),
        ("--max-budget-usd", [RUNNER_DOC, RUNNER]),
    ]),
    Contract("baseline-inputs",
             "baseline.py reads the result.json fields gbase-run writes and runner.md documents, and read-budget.py's measure; "
             "renaming one makes the trend or the read_budget numbers silently empty", [
        ("started_at", [RUNNER, RUNNER_DOC, BASELINE]),
        ("finished_at", [RUNNER, RUNNER_DOC, BASELINE]),
        ('"cost_usd"', [RUNNER, BASELINE]),
        ('"turns"', [RUNNER, BASELINE]),
        ('"gaps"', [RUNNER, BASELINE]),
        ('"unverified"', [RUNNER, BASELINE]),
        ('"sessions"', [RUNNER, BASELINE]),
        ('"slot"', [RUNNER, BASELINE]),
        ('"status"', [RUNNER, BASELINE]),
        ('"risk"', [RUNNER, BASELINE]),
        ('"tokens"', [RUNNER, BASELINE]),
        ('"subagent"', [RUNNER, BASELINE]),
        ("`duration_s`", [RUNNER_DOC]),
        ("`tokens`", [RUNNER_DOC]),
        ("`risk`", [RUNNER_DOC]),
        ("def risk_of(", [RUNNER]),
        ("risk_of(", [BASELINE]),
        ("log.jsonl", [RUNNER]),
        ("log-{", [RUNNER]),
        ("log*.jsonl", [BASELINE]),
        ("BUDGET = ", ["scripts/read-budget.py"]),
        ("rb.BUDGET", [BASELINE]),
        ('"total"', ["scripts/read-budget.py", BASELINE]),
        ("def measure(", ["scripts/read-budget.py"]),
        ("rb.measure(", [BASELINE]),
    ]),
    Contract("risk-in-result",
             "gbase-run records a run's risk tier from the Risk: line go hands branch-pr, else from the PR body's risk line "
             "branch-pr writes; a change to either wording empties result.json's risk", [
        ('args: "Risk: <tier', [skill("go")]),
        ("Risk:", [RUNNER]),
        ("**위험도** <low / medium / high>", [BRANCH_PR, PR_BODY]),
        ("위험도", [RUNNER]),
    ]),
    Contract("bench-inputs",
             "scripts/bench/run judges each fixed task from the result.json gbase-run writes and the ship: local line a "
             "headless orchestrator-owned run reports; renaming one makes every bench run fail or lose its numbers", [
        ('"duration_s"', [RUNNER, BENCH]),
        ('"tokens"', [RUNNER, BENCH]),
        ('"followups"', [RUNNER, BENCH]),
        ('"ship"', [RUNNER, BENCH]),
        ('"cwd"', [RUNNER, BENCH]),
        ('"skills"', [RUNNER, BENCH]),
        ('"budget_limit"', [RUNNER, BENCH]),
        ('"risk"', [RUNNER, BENCH]),
        ("ship: local", [HEADLESS, BENCH]),
        ('"tasks"', [BENCH, BASELINE]),
    ]),
    Contract("followups-line",
             "work reports what it found outside the request, was blocked on, or leaves as a later PR; the runner reads the lines into followups, and asks a capped run for them", [
        ("남은 작업:", [skill("work"), ORCHESTRATOR, RUNNER, RUNNER_DOC]),
    ]),
    Contract("one-request-one-pr",
             "one request is one PR, whatever its size: work holds the rule and its exceptions, plan and the pstack override follow it", [
        ("one request is one pr", [skill("work"), PSTACK_ADAPTER]),
        ("one plan is one pr", [skill("plan")]),
        ("one request, one pr", [WORK_PLAYBOOKS]),
        ("the parts of one request ship together", [skill("branch-pr")]),
        ("one-request-one-pr", ["plugins/base/evals/README.md"]),
        ("deploy-order-still-splits", ["plugins/base/evals/README.md"]),
    ]),
    Contract("fast-tests",
             "how a test is written so the suite stays fast lives in fast-tests.md alone; every place that writes the first test points at it, and the order for a suite already slow stays in its own file", [
        ("../../references/fast-tests.md", [skill("reproduce"), skill("new-project")]),
        ("../../../references/fast-tests.md", [WORK_PLAYBOOKS]),
        ("${claude_plugin_root}/references/fast-tests.md", ["plugins/base/agents/worker.md"]),
        ("../../../references/slow-suite.md", [WORK_PLAYBOOKS]),
        ("[slow-suite.md](slow-suite.md)", ["plugins/base/references/fast-tests.md"]),
        ("never whether", ["plugins/base/references/fast-tests.md"], "the rules must not read as a reason to leave a needed check out"),
        ("is the user's call", ["plugins/base/references/fast-tests.md"], "a team's runner and CI are never changed unasked"),
    ]),
    Contract("plan-report", "plan reports its file and its build; the runner reads them into plan_file and followups", [
        ("`plan: <absolute path>`", [skill("plan"), ORCHESTRATOR]),
        ("plan_file", [RUNNER_DOC, RUNNER]),
    ]),
    Contract("new-project",
             "new-project hands over by phrases the called skill reads: plan and setup skip their own questions, gapp's relay stops after scaffold; research never stands in for the user's answer", [
        ("called from gbase:new-project", [skill("new-project"), skill("setup")]),
        ("called from `gbase:new-project`", [skill("plan")]),
        ("a finding is", [skill("new-project"), skill("plan")]),
        ("stop after scaffold", [skill("new-project"), "plugins/app/skills/kickoff/SKILL.md", "plugins/app/skills/scaffold/SKILL.md"]),
        ("gbase:new-project", ["plugins/app/skills/kickoff/SKILL.md"]),
        ("docs/principles.md", [skill("new-project"), "plugins/app/skills/kickoff/SKILL.md", "README.md"]),
    ]),
    Contract("runner-start",
             "bots start background runs with this one line, not a long nohup claude -p a permission classifier blocks", [
        ("gbase-run start", [RUNNER_DOC, RUNNER, FACTORY, "docs/bots.md"]),
    ]),
    Contract("settle-rebase-exception", "settle's one rebase exception, so it stays one rule and not an open door", [
        ("explicitly asks to rebase", [SETTLE, ORCHESTRATOR, FACTORY, "docs/bots.md"]),
    ]),
    Contract("mockup-report", "the runner reads mockup's report lines into result.json", [
        ("mockup url:", [skill("mockup"), RUNNER, ORCHESTRATOR]),
        ("mockup shots:", [skill("mockup"), RUNNER, ORCHESTRATOR]),
    ]),
    Contract("mockup-explicit-only",
             "mockup stays out of work/go runs (company repos included): explicit /gbase:mockup or --slot mockup only", [
        ("disable-model-invocation: true", [skill("mockup")]),
    ]),
    Contract("review2-report-only", "review2 runs review twice on one tree; report only keeps the two sessions from editing", [
        ("report only", [skill("review"), FACTORY]),
    ]),
    Contract("review-table", "the runner merges review2 by parsing review's report table, and drops a row whose severity it can't read", [
        ("# | severity | file:line | finding | action", [skill("review"), RUNNER]),
        ('"important": "medium"', [skill("review"), RUNNER], "the built-in code-review's labels, mapped the same way on both sides"),
        ('"nit": "low"', [skill("review"), RUNNER], "the built-in code-review's labels, mapped the same way on both sides"),
    ]),
    Contract("eval-output-graders",
             "each grader matches a token its skill prints (branch-pr parses compat-check's verdict, gbase-run review's table and plan's lines); a token renamed in the skill leaves its grader failing silently",
             [
        ("⚠️ requires ordered rollout", [skill("compat-check"), grader("cover-compat-check-flags-migration", "ordered-rollout-verdict")]),
        ("✅ no special deploy ordering needed", [skill("compat-check"), grader("cover-compat-check-flags-migration", "no-safe-verdict")]),
        ("## rollout / deploy order", [skill("compat-check"), grader("cover-compat-check-flags-migration", "rollout-section")]),
        ("# | severity | file:line | finding | action", [skill("review")]),
        (r"severity\s*\|\s*file:line\s*\|\s*finding\s*\|\s*action", [grader("cover-review-reports-table", "table-header")],
         "the grader holds the header as an escaped regex, so its side of the token is the regex text"),
        (" refuted, ", [skill("review"), grader("cover-review-reports-table", "tally-line")]),
        ("reproduce:", [skill("reproduce"), grader("cover-reproduce-leaves-product-code", "report-lines")]),
        ("plan: ", [skill("plan"), grader("cover-plan-headless-reports-one-pr", "plan-line")]),
        ("남은 작업: ", [skill("plan"), grader("cover-plan-headless-reports-one-pr", "one-build-line")]),
        ("any `결정 필요:` lines last", [skill("plan")]),
        ("'^결정 필요: '", [grader("cover-plan-headless-reports-one-pr", "decision-line")],
         "the skill's report order names the line; the grader anchors it at column 0"),
    ]),
    Contract("pstack-sync",
             "the daily routine parses --check's fields; every followed skill links the adapter the script names, and the lock's used_by names the gbase files to recheck", [
        ("used_by", [PSTACK_SYNC, PSTACK_DOC]),
        ("skills_changed", [PSTACK_SYNC, PSTACK_DOC]),
        ("custom_changed", [PSTACK_SYNC, PSTACK_DOC]),
        ("new_upstream", [PSTACK_SYNC, PSTACK_DOC]),
        ("scripts_changed", [PSTACK_SYNC, PSTACK_DOC]),
        ("references/pstack-adapter.md", [PSTACK_SYNC, PSTACK_DOC]),
    ]),
    Contract("refs-watch", "a routine that runs refs-watch --check parses its per-repo fields as the doc names them", [
        ("new_skills", [REFS_WATCH, PSTACK_DOC]),
        ("removed_skills", [REFS_WATCH, PSTACK_DOC]),
        ("changed_skills", [REFS_WATCH, PSTACK_DOC]),
        ("scripts/refs/lock.json", [REFS_WATCH, PSTACK_DOC]),
    ]),
    Contract("pstack-adapter",
             "the adapter sends every shipping step of a pstack playbook through go, and questions through headless.md", [
        ("gbase:go", [PSTACK_ADAPTER, WORK_PLAYBOOKS]),
        ("headless.md", [PSTACK_ADAPTER]),
    ]),
    Contract("gshorts-shorts-common",
             "gshorts format skills defer every-video rules to shorts-common; its feedback intake names the format skills", [
        ("shorts-common", [shorts("foreign-clip-short"), shorts("top3-compilation-short")]),
        ("foreign-clip-short", [shorts("shorts-common"), shorts("top3-compilation-short")]),
        ("top3-compilation-short", [shorts("shorts-common")]),
    ]),
    Contract("gshorts-content-common",
             "content-common holds rules for every piece of content; shorts-common, instagram-card-news, naver-blog, threads-voice, x-voice, and comment-guide defer to it", [
        ("content-common", [shorts("shorts-common"), shorts("instagram-card-news"), shorts("naver-blog"),
                            shorts("threads-voice"), shorts("x-voice"), shorts("comment-guide")]),
        ("instagram-card-news", [shorts("content-common")]),
        ("naver-blog", [shorts("content-common")]),
    ]),
    Contract("gshorts-hook-templates", "hook-templates is read before every opening line; each content skill links it at its hook step", [
        ("hook-templates", [shorts("content-common"), shorts("shorts-common"), shorts("instagram-card-news"),
                             shorts("foreign-clip-short"), shorts("top3-compilation-short"), shorts("naver-blog"),
                             shorts("threads-voice"), shorts("x-voice")]),
    ]),
    Contract("gshorts-voice",
             "every skill that writes Threads or X copy sends it through that platform's voice skill; the feedback intake names both", [
        ("threads-voice", [shorts("content-common"), shorts("hook-templates"), shorts("instagram-card-news"),
                           shorts("comment-guide")]),
        ("x-voice", [shorts("content-common"), shorts("hook-templates"), shorts("comment-guide")]),
    ]),
    Contract("gshorts-comment-guide",
             "comment rules live once in comment-guide; the skills that write posts point there instead of repeating them", [
        ("comment-guide", [shorts("content-common"), shorts("threads-voice"), shorts("x-voice"),
                           shorts("instagram-card-news")]),
    ]),
    Contract("trigger-check",
             "check.py prints triggers.py's rank1 line on every run so a baseline can read the ratio from its output; a miss is fixed in the description and a floor only goes up", [
        ("triggers: rank1 {hits}/{total} ({pct}%)", [TRIGGERS]),
        ("triggers: rank1 n/m (p%)", ["CLAUDE.md", "plugins/base/evals/README.md"]),
        ("fix its description", [TRIGGERS]),
        ("only go up", ["plugins/base/evals/triggers.json", TRIGGERS]),
    ]),
    Contract("trigger-holdout",
             "triggers.json splits each skill's prompts into train (for tuning a description) and test (held out); only test is judged, so the rank1 line says how a description does on prompts it wasn't tuned on", [
        ('"train"', ["plugins/base/evals/triggers.json"]),
        ('"test"', ["plugins/base/evals/triggers.json"]),
        ("held-out test", [TRIGGERS, "CLAUDE.md", "plugins/base/evals/README.md"]),
        ("in both train and test", [TRIGGERS]),
    ]),
    Contract("test-runner",
             "CI and the docs run the suite through scripts/run-tests, which fails on a lost test or a dead worker; a bare `unittest discover` would run it serially and print no slowest list", [
        ("python3 scripts/run-tests", [".github/workflows/check.yml", "CLAUDE.md", PSTACK_DOC, "docs/maintaining.md"]),
        ("--durations", [".github/workflows/check.yml", "scripts/run-tests"]),
    ]),
]

# a manifest slot's fields; anything else is a typo the orchestrator would silently ignore
SLOT_REQUIRED = {"invoke", "env", "notes"}
SLOT_OPTIONAL = {"setup", "reads", "model", "models"}

errors = []


def fail(path, msg):
    p = Path(path)
    errors.append(f"{p.relative_to(ROOT) if p.is_absolute() else p}: {msg}")


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        fail(path, f"invalid JSON — {e}")
        return None


def frontmatter(text):
    """Minimal YAML frontmatter reader: top-level `key: value`, quoted values, and block scalars."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fields, key, block = {}, None, []
    for line in m.group(1).split("\n"):
        top = re.match(r"([A-Za-z0-9_-]+):\s*(.*)$", line)
        if top and not line.startswith(" "):
            if key and block:
                fields[key] = " ".join(block)
            key, value, block = top.group(1), top.group(2).strip(), []
            if re.fullmatch(r"[>|][-+0-9]*", value):
                continue
            block = [value.strip("\"'")]  # plain scalars may wrap onto indented lines too
        elif key and line.strip():
            block.append(line.strip())
    if key and block:
        fields[key] = " ".join(block)
    return fields


def check_plugins():
    market = load_json(MARKETPLACE)
    if not market:
        return {}
    versions = {}
    for entry in market.get("plugins", []):
        pdir = (ROOT / entry["source"]).resolve()
        manifest = load_json(pdir / ".claude-plugin" / "plugin.json")
        if not manifest:
            continue
        if manifest.get("name") != entry["name"]:
            fail(MARKETPLACE, f"entry {entry['name']!r} points at plugin named {manifest.get('name')!r}")
        if manifest.get("version") != entry.get("version"):
            fail(MARKETPLACE, f"{entry['name']} version {entry.get('version')} != plugin.json {manifest.get('version')}")
        versions[entry["name"]] = (pdir, entry.get("version"))
        check_skills(pdir)
        check_agents(pdir)
        check_hooks(pdir)
        check_references(pdir)
        check_factory(pdir)
    return versions


def check_skills(pdir):
    for skill in sorted(pdir.glob("skills/*/SKILL.md")):
        text = skill.read_text(encoding="utf-8")
        desc = check_frontmatter(skill, text, skill.parent.name)
        if desc is None:
            continue
        if len(desc) > MAX_DESCRIPTION:
            fail(skill, f"description is {len(desc)} chars (listing truncates at {MAX_DESCRIPTION})")
        lines = text.count("\n") + 1
        if lines > MAX_SKILL_LINES:
            fail(skill, f"{lines} lines (keep under {MAX_SKILL_LINES}; move reference material out)")
        if LANG_BLOCK not in text:
            fail(skill, f"missing `{LANG_BLOCK}` block")
        block = re.search(rf"^{LANG_BLOCK}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        if pdir.name == "base" and block and len(block.group(1).strip()) > MAX_LANG_BLOCK:
            fail(skill, f"`{LANG_BLOCK}` block is too long (keep under {MAX_LANG_BLOCK}; the full rule is references/output-language.md)")
        check_links(skill, text)
        for ref in sorted(skill.parent.glob("references/*.md")):
            check_links(ref, ref.read_text(encoding="utf-8"))
    for cmd in sorted(pdir.glob("commands/*.md")):
        text = cmd.read_text(encoding="utf-8")
        if LANG_BLOCK not in text:
            fail(cmd, f"missing `{LANG_BLOCK}` block")
        check_links(cmd, text)


def check_frontmatter(path, text, name):
    """Frontmatter exists, its name matches, and it has a description; returns the description, or None without frontmatter."""
    fm = frontmatter(text)
    if fm is None:
        fail(path, "missing YAML frontmatter")
        return None
    if fm.get("name") != name:
        fail(path, f"frontmatter name {fm.get('name')!r} != {name!r}")
    desc = fm.get("description", "")
    if not desc:
        fail(path, "missing description")
    return desc


def check_agents(pdir):
    for agent in sorted(pdir.glob("agents/*.md")):
        check_frontmatter(agent, agent.read_text(encoding="utf-8"), agent.stem)


def check_references(pdir):
    """Every `gbase:<name>` the session hook names and every gbase subagent_type resolves to a skill, agent, or command."""
    plugin = (load_json(pdir / ".claude-plugin" / "plugin.json") or {}).get("name", "")
    hook = pdir / "hooks" / "session-start.md"
    sources = [(hook, rf"`{plugin}:([a-z0-9-]+)`")] if hook.exists() else []
    sources += [(md, rf'subagent_type: "{plugin}:([a-z0-9-]+)"') for md in sorted(pdir.glob("skills/*/SKILL.md"))]
    for path, pattern in sources:
        for name in re.findall(pattern, path.read_text(encoding="utf-8")):
            if not any((pdir / p).exists() for p in (f"skills/{name}/SKILL.md", f"agents/{name}.md", f"commands/{name}.md")):
                fail(path, f"names {plugin}:{name}, which is no skill, agent, or command")


def check_hooks(pdir):
    path = pdir / "hooks" / "hooks.json"
    if not path.exists():
        return
    for event in (load_json(path) or {}).get("hooks", {}).values():
        for group in event:
            for hook in group.get("hooks", []):
                for script in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"'\s]+)", hook.get("command", "")):
                    if not (pdir / script).is_file():
                        fail(path, f"hook command runs missing file {script}")


def check_links(path, text):
    for ref in re.findall(r"\]\(((?:\.\./)+[^)#\s]+|(?:references|scripts)/[^)#\s]+|[a-z0-9-]+\.md)", text):
        if not (path.parent / ref).exists():
            fail(path, f"links missing file {ref}")


def allowed_tools(text):
    m = re.search(r"^allowed-tools:(.*)$", text, re.M)
    return m.group(1) if m else ""


def check_factory(pdir):
    """A plugin that ships .claude-plugin/factory.json promises orchestrators headless skills and real slots."""
    path = pdir / ".claude-plugin" / "factory.json"
    if not path.exists():
        return
    manifest = load_json(path)
    if not manifest:
        return
    if manifest.get("schema") != 1:
        fail(path, f"schema {manifest.get('schema')!r} != 1")
    contract = pdir / str(manifest.get("contract", ""))
    if not contract.is_file():
        fail(path, f"contract {manifest.get('contract')!r} is not a file in the plugin")
    env = manifest.get("env", {})
    contract_text = contract.read_text(encoding="utf-8") if contract.is_file() else ""
    for name, meaning in env.items():
        if not isinstance(meaning, str) or not meaning:
            fail(path, f"env {name} needs a one-line meaning")
        if f"`{name}`" not in contract_text:
            fail(path, f"env {name} is not documented in {manifest.get('contract')}")
    # a slot may name a skill of any plugin in this marketplace (content → /gshorts:…)
    plugins = {(load_json(d / ".claude-plugin" / "plugin.json") or {}).get("name"): d
               for d in sorted(ROOT.glob("plugins/*")) if (d / ".claude-plugin" / "plugin.json").is_file()}
    for slot, spec in manifest.get("slots", {}).items():
        keys = set(spec)
        if SLOT_REQUIRED - keys or keys - SLOT_REQUIRED - SLOT_OPTIONAL:
            fail(path, f"slot {slot}: fields {sorted(keys)}, want {sorted(SLOT_REQUIRED)} + optional {sorted(SLOT_OPTIONAL)}")
        for var in spec.get("env", []):
            if var not in env:
                fail(path, f"slot {slot}: env {var} isn't declared in the top-level env")
        models = spec.get("models")
        if models is not None and not (isinstance(models, list) and len(models) >= 2 and all(isinstance(m, str) and m for m in models)):
            fail(path, f"slot {slot}: models must list two or more model names")
        if "model" in spec and (not isinstance(spec["model"], str) or not spec["model"] or models is not None):
            fail(path, f"slot {slot}: model must be one model name, and not next to models")
        if not spec.get("notes"):
            fail(path, f"slot {slot}: empty notes")
        if spec.get("invoke") is None and not spec.get("reads"):
            fail(path, f"slot {slot}: invoke null needs reads")
        for field in ("invoke", "setup"):
            cmd = spec.get(field)
            if cmd is None:
                continue
            if field == "invoke" and re.fullmatch(r"<[^<>]+>", cmd):
                continue  # a bare placeholder: the runner's --task is the whole prompt (task slot)
            m = re.match(r"/([a-z0-9-]+):([a-z0-9-]+)", cmd)
            if not m or m.group(1) not in plugins:
                fail(path, f"slot {slot}: {field} {cmd!r} isn't a /<plugin>:<skill> command of {sorted(plugins)}")
                continue
            owner = plugins[m.group(1)]
            if not (owner / "skills" / m.group(2) / "SKILL.md").exists() and not (owner / "commands" / f"{m.group(2)}.md").exists():
                fail(path, f"slot {slot}: {field} names missing skill {m.group(1)}:{m.group(2)}")
    for md in sorted(pdir.glob("skills/*/SKILL.md")) + sorted(pdir.glob("commands/*.md")):
        text = md.read_text(encoding="utf-8")
        # a command with no allowed-tools line can ask too; the 출력 언어 block's own mention doesn't count
        can_ask = "AskUserQuestion" in allowed_tools(text) or "AskUserQuestion" in text.replace("`AskUserQuestion`의 질문", "")
        if can_ask and "references/headless.md" not in text:
            fail(md, "can ask but doesn't point at references/headless.md (orchestrators run it with AGENT_HEADLESS=1)")


def check_contracts():
    texts = {}
    for contract in CONTRACTS:
        for token, files, *note in contract.checks:
            why = contract.why + "".join(f" ({n})" for n in note)
            for f in files:
                path = ROOT / f
                if not path.exists():
                    fail(f, f"contract file missing (token {token!r}) — {contract.name}: {why}")
                    continue
                if f not in texts:
                    texts[f] = path.read_text(encoding="utf-8").lower()
                if token.lower() not in texts[f]:
                    fail(f, f"contract token {token!r} missing — {contract.name}: {why} — update both sides: {', '.join(files)}")


def check_tracker_free():
    for f in TRACKER_FREE:
        for n, line in enumerate((ROOT / f).read_text(encoding="utf-8").split("\n"), 1):
            m = re.search(TRACKER_NAMES, line, re.I)
            if m:
                fail(f, f"line {n} names a tracker ({m.group(0)}) — say the verb and let the environment file say how (references/environment.md)")


def load_script(rel):
    """A script of this repo as a module (their names have dashes, so they can't be imported)."""
    spec = importlib.util.spec_from_file_location(Path(rel).stem.replace("-", "_"), ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_playbooks():
    """Every playbook work's route table names is one pstack-sync wrote: an upstream rename fails here, not in a run."""
    text = (ROOT / WORK_PLAYBOOKS).read_text(encoding="utf-8")
    route_table_rows = re.findall(r"^\|.*$", text, re.M)
    names = re.findall(r"`([a-z0-9-]+\.md)`", "\n".join(route_table_rows))
    if not names:
        fail(WORK_PLAYBOOKS, "route table names no playbook (`<name>.md`)")
    for name in names:
        if not (ROOT / PLAYBOOK_DIR / name).is_file():
            fail(WORK_PLAYBOOKS, f"route table names playbook {name}, which is not in {PLAYBOOK_DIR}/")


def check_read_budget():
    """A PR route's main session doesn't load more instruction text than scripts/read-budget.json allows."""
    for problem in load_script("scripts/read-budget.py").problems():
        fail("scripts/read-budget.json", problem)


def check_triggers():
    triggers = load_script(TRIGGERS)
    cases = load_json(triggers.CASES)
    if not cases:
        return
    try:
        line, found = triggers.problems(cases, triggers.listing(frontmatter, ROOT))
    except (KeyError, TypeError, AttributeError) as e:
        fail(triggers.CASES, f"malformed — missing or wrong-typed field {e}")
        return
    except ValueError as e:
        fail(TRIGGERS, str(e))
        return
    for problem in found:
        fail("plugins/base/evals/triggers.json", problem)
    print(line)


def check_pstack():
    """Followed pstack items are what pstack-sync wrote, and no upstream change to a merged skill is left unmerged."""
    sync = load_script(PSTACK_SYNC)
    try:
        for problem in sync.verify(ROOT):
            path, _, msg = problem.partition(": ")
            fail(path, msg)
    except sync.SyncError as e:
        fail(PSTACK_SYNC, str(e))


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def check_version_bumps(base, versions):
    # working tree vs merge-base, plus untracked files: `go` runs this before anything is committed
    merge_base = git("merge-base", base, "HEAD").strip()
    changed = git("diff", "--name-only", merge_base).split() + git("ls-files", "--others", "--exclude-standard").split()
    for pdir, version in versions.values():
        rel = pdir.relative_to(ROOT).as_posix() + "/"
        if not any(p.startswith(rel) for p in changed):
            continue
        try:
            old = json.loads(git("show", f"{base}:{rel}.claude-plugin/plugin.json"))["version"]
        except subprocess.CalledProcessError:
            continue  # new plugin
        if old == version:
            fail(rel, f"files changed but version still {version} — bump plugin.json and marketplace.json")


def check_readme():
    size = len((ROOT / "README.md").read_text(encoding="utf-8"))
    if size > MAX_README:
        fail("README.md", f"{size} characters, limit {MAX_README}: per-skill detail belongs in the skill's SKILL.md, "
                          "the README keeps the flow and one line per skill (docs/maintaining.md)")


def main():
    args = sys.argv[1:]
    base = args[args.index("--base") + 1] if "--base" in args else None
    versions = check_plugins()
    check_contracts()
    check_tracker_free()
    check_pstack()
    check_playbooks()
    check_read_budget()
    check_triggers()
    check_readme()
    if base:
        check_version_bumps(base, versions)
    if errors:
        print("\n".join(f"FAIL {e}" for e in errors))
        sys.exit(1)
    print(f"PASS ({len(versions)} plugins)")


if __name__ == "__main__":
    main()
