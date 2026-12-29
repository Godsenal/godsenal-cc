import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "plugins/base/hooks"
COMMAND = json.loads((HOOKS / "hooks.json").read_text())["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"]


class StaleSession(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.plugins, self.project, self.marks = self.tmp / "config/plugins", self.tmp / "project", self.tmp / "marks"
        self.project.mkdir()
        self.marks.mkdir()
        self.root = self.version("1.84.0")

    def version(self, version, parent=None):
        root = (parent or self.plugins / "cache/godsenal/gbase") / version
        (root / "hooks").mkdir(parents=True)
        (root / ".claude-plugin").mkdir()
        shutil.copy(HOOKS / "stale-session.py", root / "hooks")
        (root / ".claude-plugin/plugin.json").write_text(json.dumps({"version": version}))
        return root

    def entry(self, version, scope="user", **more):
        return {"scope": scope, "version": version, "installPath": str(self.plugins / "cache/godsenal/gbase" / version), **more}

    def installed(self, *entries, key="gbase@godsenal"):
        (self.plugins / "installed_plugins.json").write_text(json.dumps({"version": 2, "plugins": {key: list(entries)}}))

    def prompt(self, session="s1", root=None, stdin=None, **env):
        call = {"session_id": session, "cwd": str(self.project), "hook_event_name": "UserPromptSubmit", "prompt": "hi"}
        base = {k: v for k, v in os.environ.items() if k not in ("AGENT_HEADLESS", "CLAUDE_PROJECT_DIR")}
        p = subprocess.run(["sh", "-c", COMMAND], input=stdin or json.dumps(call), capture_output=True, text=True,
                           env={**base, "CLAUDE_PLUGIN_ROOT": str(root or self.root), "TMPDIR": str(self.marks), **env})
        self.assertEqual((p.returncode, p.stderr), (0, ""))  # exit 2 would block the user's prompt
        return p.stdout

    def test_older_session_tells_the_user_and_the_model(self):
        self.installed(self.entry("1.90.0"))
        out = json.loads(self.prompt())
        self.assertNotIn("decision", out)
        self.assertIn("옛 gbase(1.84.0)", out["systemMessage"])
        self.assertIn("설치된 버전 1.90.0", out["systemMessage"])
        model = out["hookSpecificOutput"]
        self.assertEqual(model["hookEventName"], "UserPromptSubmit")
        self.assertIn("still runs gbase 1.84.0, but 1.90.0 is installed", model["additionalContext"])
        for text in (out["systemMessage"], model["additionalContext"]):
            self.assertIn("/reload-plugins", text)

    def test_versions_compare_as_numbers(self):
        self.installed(self.entry("1.100.0"))
        self.assertTrue(self.prompt(root=self.version("1.99.0")))

    def test_same_or_older_install_is_silent(self):
        for version in ("1.84.0", "1.9.0"):
            self.installed(self.entry(version))
            self.assertEqual(self.prompt(), "", version)

    def test_said_once_per_session_and_installed_version(self):
        self.installed(self.entry("1.89.0"))
        self.assertTrue(self.prompt())
        self.assertEqual(self.prompt(), "")
        self.assertTrue(self.prompt(session="s2"))
        self.installed(self.entry("1.90.0"))
        self.assertTrue(self.prompt())

    def test_marker_that_cannot_be_written_is_silent(self):
        self.installed(self.entry("1.90.0"))
        self.assertTrue(self.prompt())
        marker, = self.marks.iterdir()
        marker.unlink()
        marker.mkdir()
        self.assertEqual(self.prompt(), "")

    def test_install_for_another_project_does_not_count(self):
        self.installed(self.entry("1.84.0"), self.entry("1.90.0", "project", projectPath="/elsewhere"))
        self.assertEqual(self.prompt(), "")

    def test_this_projects_older_install_keeps_it_silent(self):
        self.installed(self.entry("1.90.0"), self.entry("1.84.0", "project", projectPath=str(self.project)))
        self.assertEqual(self.prompt(), "")
        self.assertTrue(self.prompt(CLAUDE_PROJECT_DIR="/elsewhere"))

    def test_managed_install_counts(self):
        self.installed(self.entry("1.90.0", "managed"))
        self.assertTrue(self.prompt())

    def test_locale_that_is_not_utf8_still_gets_the_notice(self):
        project = str(self.tmp / "프로젝트")
        self.installed(self.entry("1.90.0", "project", projectPath=project))
        for locale in ("en_US.ISO8859-1", "en_US.US-ASCII"):
            call = json.dumps({"session_id": locale, "cwd": project, "prompt": "안녕"}, ensure_ascii=False)
            self.assertIn("1.90.0", json.loads(self.prompt(stdin=call, LC_ALL=locale))["systemMessage"], locale)

    def test_a_copy_that_is_not_the_installed_one_is_silent(self):
        self.installed(self.entry("1.90.0"))
        self.assertEqual(self.prompt(root=self.version("1.84.0", self.tmp / "a/b/c/checkout")), "")
        self.assertEqual(self.prompt(root=self.version("1.84.0", self.plugins / "cache/fork/gbase")), "")

    def test_headless_is_silent(self):
        self.installed(self.entry("1.90.0"))
        self.assertEqual(self.prompt(AGENT_HEADLESS="1"), "")

    def test_unreadable_record_is_silent(self):
        self.assertEqual(self.prompt(), "", "no record")
        for text in ("", "{", "[]", '{"plugins": []}', '{"plugins": {"gbase@godsenal": [{"scope": "user"}]}}'):
            (self.plugins / "installed_plugins.json").write_text(text)
            self.assertEqual(self.prompt(), "", text)
        self.installed(self.entry("62fc4b6cd83f"))
        self.assertEqual(self.prompt(), "", "a commit as the version")

    def test_bad_input_or_missing_script_lets_the_prompt_through(self):
        self.installed(self.entry("1.90.0"))
        self.assertEqual(self.prompt(stdin="not json"), "")
        self.assertEqual(self.prompt(root=self.tmp / "gone"), "")


if __name__ == "__main__":
    unittest.main()
