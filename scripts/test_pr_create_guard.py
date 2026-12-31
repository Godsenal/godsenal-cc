import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins/base"
BLOCKED = {
    "plain": "gh pr create --title t --body b",
    "draft after a push": "git push -u origin HEAD && gh pr create --draft --fill",
    "heredoc body": "gh pr create --title \"t\" --body \"$(cat <<'EOF'\n## Why\nit's (odd) \"text\" and `ticks`\nEOF\n)\"",
    "url captured": "url=$(gh pr create --fill); echo \"$url\"",
    "captured inside quotes": 'echo "opened: $(gh pr create --fill)"',
    "backticks": "url=`gh pr create --fill`",
    "in an unquoted heredoc": "cat <<EOF\n$(gh pr create --fill)\nEOF",
    "after a heredoc": "cat > body.md <<'EOF'\ntext\nEOF\ngh pr create --body-file body.md",
    "env prefix": "GH_PROMPT_DISABLED=1 gh pr create --fill",
    "env command": "env -u GH_TOKEN GH_PAGER=cat gh pr create --fill",
    "timeout": "timeout 60 gh pr create --fill",
    "bash -c": "bash -lc 'cd . && gh pr create --fill'",
    "eval": "eval \"gh pr create --fill\"",
    "alias new": "gh pr new --fill",
    "full path": "/opt/homebrew/bin/gh pr create --fill",
    "line continuation": "gh pr create \\\n  --title t \\\n  --body b",
    "words split over lines": "gh \\\n pr \\\n create --fill",
    "in a condition": "if ! gh pr create --fill; then echo failed; fi",
    "in a subshell": "(gh pr create --fill)",
    "after a pipe": "cat body.md | gh pr create --title t --body-file -",
    "redirected": "gh pr create --fill > out.txt 2>&1",
    "this repo named": "gh pr create -R acme/app --fill",
    "repo flag first": "gh -R https://github.com/acme/app pr create --fill",
    "cd inside the repo": "cd sub && gh pr create --fill",
    "cd to the toplevel": 'cd "$(git rev-parse --show-toplevel)" && gh pr create --fill',
    "cd to pwd": 'W=$(pwd); cd "$W" && gh pr create --fill',
    "back to a saved pwd": 'W=$(pwd); cd /tmp; cd "$W" && gh pr create --fill',
    "ansi-c quoted script": "bash -c $'true\\ngh pr create --fill'",
    "ansi-c quoted body": "gh pr create -t t -b $'it\\'s\\nok'",
    "after an ansi-c quoted message": "git commit -m $'don\\'t' && gh pr create --fill",
    "cd out in a subshell only": "(cd /tmp && ls) ; gh pr create --fill",
    "escape set to 0": "GBASE_PR_BY_HAND=0 gh pr create --fill",
}
ALLOWED = {
    "echo": "echo 'gh pr create --fill'",
    "echo unquoted": "echo gh pr create",
    "grep": 'grep -rn "gh pr create" docs',
    "rg alternation": "rg 'gh pr (create|new)' . | head",
    "commit message": 'git commit -m "stop running gh pr create by hand; use ship-prep"',
    "heredoc to a file": "cat > notes.md <<'EOF'\ngh pr create --fill\n$(gh pr create)\nEOF",
    "heredoc with a tab delimiter": "cat <<-EOF\n\tgh pr create --fill\n\tEOF\necho done",
    "comment": "ls # gh pr create --fill",
    "ansi-c quoted text": "echo $'it\\'s; gh pr create --fill'",
    "dollar before a quote inside quotes": """echo "cost $'5; gh pr create --fill" """,
    "here-string": "grep create <<< 'gh pr create'",
    "python source": "python3 - <<'EOF'\nimport subprocess\nprint('gh pr create')\nEOF",
    "pr body that mentions it": "gh pr edit 3 --body 'opened with gh pr create'",
    "other gh commands": "gh pr view --json url; gh pr checks; gh issue create --title 'pr create'",
    "help": "gh pr create --help",
    "dry run": "gh pr create --dry-run --fill",
    "ship-prep": "plugins/base/skills/branch-pr/scripts/ship-prep open draft.md --base stage",
    "the escape": "GBASE_PR_BY_HAND=1 gh pr create --fill",
    "the escape exported": "export GBASE_PR_BY_HAND=1; gh pr create --fill",
    "another repo named": "gh pr create -R other/thing --fill",
    "another repo by GH_REPO": "GH_REPO=other/thing gh pr create --fill",
    "a directory it can't know": 'cd "$(mktemp -d)" && gh pr create --fill',
    "unbalanced quotes": "gh pr create --title 'oops",
}


class Guard(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull, "CLAUDE_PLUGIN_ROOT": str(PLUGIN)}
        for name in ("GBASE_PR_BY_HAND", "GH_REPO"):
            self.env.pop(name, None)
        self.gbase, self.oss = self.repo("gbase repo", "git@github.com:acme/app.git"), self.repo("oss", "https://github.com/them/lib.git")
        (self.gbase / "sub").mkdir()
        self.git(self.gbase, "config", "gbase.conventions", str(self.tmp / "env.md"))

    def git(self, cwd, *args):
        subprocess.run(["git", *args], cwd=cwd, env=self.env, check=True, capture_output=True)

    def repo(self, name, url):
        path = self.tmp / name
        path.mkdir()
        self.git(path, "init", "-q")
        self.git(path, "remote", "add", "origin", url)
        return path

    def hook(self, command, cwd=None, plugin=PLUGIN, raw=None):
        hooks = json.loads((PLUGIN / "hooks/hooks.json").read_text())["hooks"]["PreToolUse"]
        self.assertEqual([h["matcher"] for h in hooks], ["Bash"])
        entry = hooks[0]["hooks"][0]
        call = {"session_id": "s", "transcript_path": "/dev/null", "cwd": str(cwd or self.gbase), "permission_mode": "bypassPermissions",
                "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command, "description": "x"}, "tool_use_id": "t"}
        p = subprocess.run(["sh", "-c", entry["command"]], input=json.dumps(call) if raw is None else raw, capture_output=True, text=True,
                           env={**self.env, "CLAUDE_PLUGIN_ROOT": str(plugin)}, timeout=entry["timeout"])
        self.assertEqual((p.returncode, p.stderr), (0, ""))
        return json.loads(p.stdout)["hookSpecificOutput"] if p.stdout.strip() else None

    def test_commands_that_open_a_pr_are_refused(self):
        for name, command in BLOCKED.items():
            with self.subTest(name):
                out = self.hook(command)
                self.assertIsNotNone(out, command)
                self.assertEqual((out["hookEventName"], out["permissionDecision"]), ("PreToolUse", "deny"))

    def test_text_and_other_commands_pass(self):
        for name, command in ALLOWED.items():
            with self.subTest(name):
                self.assertIsNone(self.hook(command), command)

    def test_the_refusal_names_the_way_and_the_escape(self):
        reason = self.hook("gh pr create --fill")["permissionDecisionReason"]
        self.assertIn(f"{PLUGIN}/skills/branch-pr/scripts/ship-prep open", reason)
        self.assertIn("gbase:go", reason)
        self.assertIn("GBASE_PR_BY_HAND=1", reason)

    def test_a_repo_without_gbase_is_left_alone(self):
        self.assertIsNone(self.hook("gh pr create --fill", cwd=self.oss))
        self.assertIsNone(self.hook("gh pr create --fill", cwd=self.tmp))
        self.assertIsNone(self.hook(f"cd '{self.oss}' && gh pr create --fill"))
        self.assertIsNone(self.hook(f"D={self.oss}\ncd $D && gh pr create --fill"))
        self.assertIsNotNone(self.hook(f"cd '{self.gbase}' && gh pr create --fill", cwd=self.oss))

    def test_the_verify_block_marks_a_gbase_repo_too(self):
        for name in ("CLAUDE.md", "AGENTS.md"):
            with self.subTest(name):
                (self.oss / name).write_text("# app\n<!-- gbase:verify:start -->\n- test: `make`\n<!-- gbase:verify:end -->\n")
                self.assertIsNotNone(self.hook("gh pr create --fill", cwd=self.oss))
                (self.oss / name).unlink()

    def test_a_broken_hook_lets_the_command_through(self):
        for raw in ("", "gh pr create", '{"tool_input": {"command": ["gh pr create"]}, "cwd": 3}', "[]"):
            with self.subTest(raw):
                self.assertIsNone(self.hook("", raw=raw))
        broken = self.tmp / "plugin"
        shutil.copytree(PLUGIN / "hooks", broken / "hooks")
        script = broken / "hooks/pr-create-guard.py"
        script.write_text("this is not python (\n")
        self.assertIsNone(self.hook("gh pr create --fill", plugin=broken))
        script.unlink()  # python exits 2 for a missing file, and 2 is the code that blocks
        self.assertIsNone(self.hook("gh pr create --fill", plugin=broken))

    def test_it_has_a_short_timeout_and_stays_out_of_other_commands(self):
        entry = json.loads((PLUGIN / "hooks/hooks.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]
        self.assertLessEqual(entry["timeout"], 10)
        fake = self.tmp / "fake-python"
        fake.mkdir()
        ran = self.tmp / "python-ran"
        (fake / "python3").write_text(f"#!/bin/sh\ntouch '{ran}'\n")
        (fake / "python3").chmod(0o755)
        self.env["PATH"] = f"{fake}:/usr/bin:/bin"
        self.assertIsNone(self.hook("npm test && git push"))
        self.assertFalse(ran.exists(), "a command that opens no PR started python")
        self.assertIsNone(self.hook("gh pr create --fill"))
        self.assertTrue(ran.exists())


if __name__ == "__main__":
    unittest.main()
