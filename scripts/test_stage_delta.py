"""go's stage-delta: the snapshot leaves the repo as it was, and each `next:` line follows from what changed."""
import importlib.machinery
import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugins/base/skills/go/scripts/stage-delta"
_loader = importlib.machinery.SourceFileLoader("stage_delta", str(SCRIPT))
SD = importlib.util.module_from_spec(importlib.util.spec_from_loader("stage_delta", _loader))
_loader.exec_module(SD)
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@e", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@e", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "AGENT_HEADLESS": "", "AGENT_SHIP_OWNER": ""}


class Repo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.write("src/a.ts", "export const a = 1;\nexport const b = 2;\n")
        self.write(".gitignore", "build/\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "init")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, env=ENV, capture_output=True, text=True, check=True).stdout

    def write(self, path, text):
        file = self.dir / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)

    def run_script(self, *args, cwd=None, env=None):
        result = subprocess.run([str(SCRIPT), *args], cwd=cwd or self.dir, env={**ENV, **(env or {})},
                                capture_output=True, text=True)
        return result.returncode, result.stdout.strip().splitlines()

    def mark(self):
        code, out = self.run_script("mark", "medium")
        self.assertEqual(code, 0, out)
        self.assertTrue(out[0].startswith("mark: "), out)
        return out[0].split()[1]


class Mark(Repo):
    def test_leaves_index_stash_and_tree_alone(self):
        self.write("src/a.ts", "export const a = 3;\nexport const b = 2;\n")
        self.write("src/new.ts", "export const c = 1;\n")
        self.git("add", "src/a.ts")
        before = (self.git("diff", "--cached", "--name-only"), self.git("status", "--porcelain"),
                  self.git("stash", "list"))
        self.mark()
        after = (self.git("diff", "--cached", "--name-only"), self.git("status", "--porcelain"),
                 self.git("stash", "list"))
        self.assertEqual(before, after)

    def test_captures_untracked_files_and_skips_ignored_ones(self):
        self.write("src/new.ts", "export const c = 1;\n")
        self.write("build/out.js", "x\n")
        tree = self.mark()
        names = self.git("ls-tree", "-r", "--name-only", tree).split()
        self.assertIn("src/new.ts", names)
        self.assertNotIn("build/out.js", names)

    def test_the_mark_lives_in_the_git_dir(self):
        tree = self.mark()
        self.assertEqual((self.dir / ".git/gbase/stage-mark").read_text(), f"{tree}\nfinder: code-review medium\n")
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_low_owes_a_finder_attended_or_not(self):
        code, out = self.run_script("mark", "low")
        self.assertEqual(code, 0)
        self.assertEqual(out[1], "finder: code-review low — owed")
        code, out = self.run_script("mark", "low", env={"AGENT_HEADLESS": "1"})
        self.assertEqual(code, 0)
        self.assertEqual(out[1], "finder: code-review low — owed")
        self.assertTrue(out[-1].startswith("next: launch polish and the finder in one message"), out)

    def test_no_review_owes_no_finder(self):
        _, out = self.run_script("mark", "high", "--no-review", env={"AGENT_HEADLESS": "1"})
        self.assertEqual(out[1:], ["finder: none — review skipped (--no-review, or a scope review skips)", "next: launch polish"])

    def test_mark_needs_a_risk(self):
        code, _ = self.run_script("mark")
        self.assertEqual(code, 2)
        code, _ = self.run_script("mark", "urgent")
        self.assertEqual(code, 2)

    def test_the_owed_finder_survives_polish(self):
        self.run_script("mark", "low", env={"AGENT_HEADLESS": "1"})
        _, out = self.run_script("polish")
        self.assertTrue(out[-1].startswith("next: wait for the finder (code-review low), then Step 3 of /"), out)
        self.assertTrue((self.dir / ".git/gbase/stage-mark").read_text().endswith("finder: code-review low\n"))

    def test_without_a_finder_nothing_waits(self):
        self.run_script("mark", "low", "--no-review")
        _, out = self.run_script("polish")
        self.assertEqual(out[-1], "next: nothing to review")

    def test_an_orchestrator_owned_low_run_owes_a_finder(self):
        _, out = self.run_script("mark", "low", env={"AGENT_SHIP_OWNER": "orchestrator"})
        self.assertEqual(out[1], "finder: code-review low — owed")

    def test_mark_names_the_script_for_its_later_calls(self):
        _, out = self.run_script("mark", "medium")
        self.assertTrue(out[-1].endswith(f"its later calls are `{SCRIPT.resolve()} polish|review`"), out)

    def test_an_unknown_command_prints_usage(self):
        code, out = self.run_script("polsih")
        self.assertEqual(code, 2)
        self.assertIn("stage-delta mark", "\n".join(out))

    def test_says_what_comes_next(self):
        _, out = self.run_script("mark", "medium")
        self.assertEqual(out[1], "finder: code-review medium — owed")
        self.assertRegex(out[-1], r"^next: launch polish and the finder in one message: .*/go/references/review\.md")

    def test_a_failed_mark_leaves_no_earlier_mark_behind(self):
        self.mark()
        stale = self.dir / ".git/gbase/stage-mark"
        objects = self.dir / ".git/objects"
        objects.chmod(0o500)
        try:
            self.write("src/a.ts", "export const a = 9;\n")
            code, out = self.run_script("mark", "medium")
        finally:
            objects.chmod(0o755)
        self.assertEqual(code, 1)
        self.assertTrue(out[-1].startswith("next: launch polish and the finder in one message"), out)
        self.assertFalse(stale.exists())
        code, out = self.run_script("polish")
        self.assertEqual(code, 1, out)

    def test_a_failed_mark_still_names_what_to_launch(self):
        with tempfile.TemporaryDirectory() as bare:
            code, out = self.run_script("mark", "medium", cwd=bare)
        self.assertEqual(code, 1)
        self.assertEqual(out[0], "mark: none — git failed")
        self.assertEqual(out[1], "finder: code-review medium — owed")
        self.assertTrue(out[-1].startswith("next: launch polish and the finder in one message"), out)
        self.assertIn("take each stage's changes from its report", out[-1])
        self.assertIn("in its own Agent as Step 2 says, git or not", out[-1])

    def test_a_failed_mark_keeps_no_review(self):
        with tempfile.TemporaryDirectory() as bare:
            code, out = self.run_script("mark", "low", "--no-review", cwd=bare)
        self.assertEqual(code, 1)
        self.assertEqual(out[1], "finder: none — review skipped (--no-review, or a scope review skips)")
        self.assertTrue(out[-1].startswith("next: launch polish;"), out)
        self.assertNotIn("owed", "\n".join(out))

    def test_a_low_docs_only_change_skips_polish_but_not_the_finder(self):
        self.write("README.md", "# tally\n\n## Instalation\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "readme")
        self.write("README.md", "# tally\n\n## Installation\n")
        code, out = self.run_script("mark", "low")
        self.assertEqual(code, 0, out)
        self.assertEqual(out[1:3], ["finder: code-review low — owed", "polish: skip — no code line in the change"])
        self.assertTrue(out[-1].startswith("next: launch the finder:"), out)
        _, out = self.run_script("mark", "low", "--no-review")
        self.assertEqual(out[-1], "next: nothing to launch — go on to Step 4")

    def test_a_docs_only_change_above_low_still_gets_polish(self):
        self.write("README.md", "# a\n")
        code, out = self.run_script("mark", "medium")
        self.assertNotIn("polish: skip — no code line in the change", out)
        self.assertTrue(out[-1].startswith("next: launch polish and the finder"), out)

    def test_a_low_code_change_gets_polish(self):
        self.write("src/a.ts", "export const a = 3;\nexport const b = 2;\n")
        _, out = self.run_script("mark", "low")
        self.assertTrue(out[-1].startswith("next: launch polish and the finder"), out)

    def test_a_committed_low_docs_change_skips_polish(self):
        self.write("docs/guide.md", "Instalation\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "docs")
        _, out = self.run_script("mark", "low")
        self.assertIn("polish: skip — no code line in the change", out)

    def test_unpushed_commits_with_code_get_polish(self):
        bare = tempfile.TemporaryDirectory()
        self.addCleanup(bare.cleanup)
        upstream = Path(bare.name) / "up.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(self.dir), str(upstream)], env=ENV, check=True)
        self.git("remote", "add", "origin", str(upstream))
        self.git("fetch", "-q", "origin")
        self.git("branch", "-u", "origin/main")
        self.write("src/a.ts", "export const a = 5;\nexport const b = 2;\n")
        self.git("commit", "-qam", "wip: code")
        self.write("docs/guide.md", "Instalation\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "wip: docs")
        _, out = self.run_script("mark", "low")
        self.assertNotIn("polish: skip — no code line in the change", out)

    def test_a_low_comment_only_change_to_code_gets_polish(self):
        self.write("src/a.ts", "// workaround: retry twice because the API flakes\nexport const a = 1;\nexport const b = 2;\n")
        code, out = self.run_script("mark", "low")
        self.assertEqual(code, 0, out)
        self.assertNotIn("polish: skip — no code line in the change", out)
        self.assertTrue(out[-1].startswith("next: launch polish and the finder"), out)

    def test_low_in_a_repo_with_no_commits_still_marks(self):
        fresh = tempfile.TemporaryDirectory()
        self.addCleanup(fresh.cleanup)
        subprocess.run(["git", "init", "-q"], cwd=fresh.name, env=ENV, check=True)
        (Path(fresh.name) / "a.ts").write_text("f();\n")
        code, out = self.run_script("mark", "low", cwd=fresh.name)
        self.assertEqual(code, 0, out)
        self.assertNotEqual(out[0], "mark: none — git failed")
        self.assertTrue(out[-1].startswith("next: launch polish and the finder"), out)
        (Path(fresh.name) / "a.ts").unlink()
        (Path(fresh.name) / "README.md").write_text("# a\n")
        _, out = self.run_script("mark", "low", cwd=fresh.name)
        self.assertIn("polish: skip — no code line in the change", out)

    def test_unpushed_pause_commits_without_upstream_are_read_together(self):
        self.write("src/a.ts", "export const a = 5;\nexport const b = 2;\n")
        self.git("commit", "-qam", "wip: code", "-m", "Intent: finish a")
        self.write("README.md", "# a\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "wip: docs", "-m", "Intent: finish a")
        _, out = self.run_script("mark", "low")
        self.assertNotIn("polish: skip — no code line in the change", out)

    def test_upstreams_newer_commits_are_not_the_change(self):
        bare = tempfile.TemporaryDirectory()
        self.addCleanup(bare.cleanup)
        upstream = Path(bare.name) / "up.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(self.dir), str(upstream)], env=ENV, check=True)
        other = Path(bare.name) / "other"
        subprocess.run(["git", "clone", "-q", str(upstream), str(other)], env=ENV, check=True)
        (other / "src/a.ts").write_text("export const a = 9;\nexport const b = 2;\n")
        subprocess.run(["git", "commit", "-qam", "code"], cwd=other, env=ENV, check=True)
        subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=other, env=ENV, check=True)
        self.git("remote", "add", "origin", str(upstream))
        self.git("fetch", "-q", "origin")
        self.git("branch", "-u", "origin/main")
        self.write("docs/guide.md", "Instalation\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "docs")
        _, out = self.run_script("mark", "low")
        self.assertIn("polish: skip — no code line in the change", out)

    def test_from_a_subdirectory_it_starts_from_the_real_index(self):
        self.write("gen/x.py", "a = 1\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "gen")
        self.write(".gitignore", "build/\ngen/\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "ignore gen")
        sub = self.dir / "src"
        self.run_script("mark", "medium", cwd=sub)
        self.write("gen/x.py", "a = 2\n")
        _, out = self.run_script("polish", cwd=sub)
        self.assertIn("gen/x.py: -1, +1", out)

    def test_diff_relative_does_not_hide_files_outside_cwd(self):
        self.git("config", "diff.relative", "true")
        self.write("lib/b.ts", "export const b = 1;\n")
        sub = self.dir / "src"
        self.run_script("mark", "medium", cwd=sub)
        self.write("lib/b.ts", "export const b = 2;\n")
        _, out = self.run_script("polish", cwd=sub)
        self.assertIn("lib/b.ts: -1, +1", out)


class Polish(Repo):
    def test_outside_a_repo_says_read_the_diff_yourself(self):
        with tempfile.TemporaryDirectory() as bare:
            code, out = self.run_script("polish", cwd=bare)
        self.assertEqual(code, 1)
        self.assertEqual(out[-1], "next: read the diff yourself — a polish edit to a line that is not a comment → review it; none → nothing to review")

    def test_polish_without_a_mark_says_read_the_diff_yourself(self):
        code, out = self.run_script("polish")
        self.assertEqual(code, 1)
        self.assertEqual(out[-1], "next: read the diff yourself — a polish edit to a line that is not a comment → review it; none → nothing to review")

    def test_no_change_since_the_mark(self):
        self.write("src/a.ts", "export const a = 5;\nexport const b = 2;\n")  # the change under review
        tree = self.mark()
        _, out = self.run_script("polish")
        self.assertEqual(out[:2], [f"mark: {tree}", "polish delta: none"])
        self.assertTrue(out[-1].startswith("next: wait for the finder (code-review medium), then Step 3 of "), out)

    def test_deleted_comments_only_need_no_review(self):
        self.write("src/a.ts", "// narrates a\nexport const a = 1;\nexport const b = 2;\n")
        self.mark()
        self.write("src/a.ts", "export const a = 1;\nexport const b = 2;\n")
        self.write("README.md", "prose\n")
        _, out = self.run_script("polish")
        self.assertTrue(out[-1].startswith("next: wait for the finder (code-review medium), then Step 3 of "), out)
        self.assertTrue(out[1].startswith("polish delta: comments or prose only, in 2 files"), out)

    def test_a_code_edit_is_sent_to_review_with_its_lines(self):
        tree = self.mark()
        self.write("src/a.ts", "export const a = 1;\nexport const b = a + 1;\n")
        _, out = self.run_script("polish")
        self.assertIn("src/a.ts: -2, +2", out)
        self.assertIn("polish delta: code in 1 file", out)
        self.assertTrue(any(line.startswith(f"diff: git diff --no-relative {tree} ") for line in out), out)
        self.assertRegex(out[-1], r"^next: review the polish delta — .*candidates; read /.*/go/references/deltas\.md$")

    def test_an_edit_to_an_untracked_file_counts(self):
        self.write("src/new.ts", "export const c = 1;\n")
        self.mark()
        self.write("src/new.ts", "export const c = 2;\n")
        _, out = self.run_script("polish")
        self.assertIn("src/new.ts: -1, +1", out)

    def test_a_json_edit_is_code(self):
        self.write("cfg.json", '{"a": 1}\n')
        self.mark()
        self.write("cfg.json", '{"a": 2}\n')
        _, out = self.run_script("polish")
        self.assertRegex(out[-1], r"^next: review the polish delta — .*candidates; read /.*/go/references/deltas\.md$")

    def test_its_mark_is_where_review_starts(self):
        tree = self.mark()
        self.write("src/a.ts", "export const a = 1;\nexport const b = a + 1;\n")
        _, out = self.run_script("polish")
        after = out[0].split()[1]
        self.assertNotEqual(after, tree)
        _, out = self.run_script("review")
        self.assertEqual(out, ["review delta: none", "next: nothing to polish"])

    def test_a_binary_or_mode_change_is_code(self):
        self.write("img.bin", "a\0b")
        self.write("run.sh", "echo hi\n")
        self.mark()
        self.write("img.bin", "a\0c")
        (self.dir / "run.sh").chmod(0o755)
        _, out = self.run_script("polish")
        self.assertIn("img.bin: binary or mode change", out)
        self.assertIn("run.sh: binary or mode change", out)
        self.assertRegex(out[-1], r"^next: review the polish delta")

    def test_a_deleted_comment_line_alone_is_not_code(self):
        self.write("src/a.ts", "export const a = 1; \n/* note */\nexport const b = 2;\n")
        self.mark()
        self.write("src/a.ts", "export const a = 1; \nexport const b = 2;\n")
        _, out = self.run_script("polish")
        self.assertTrue(out[-1].startswith("next: wait for the finder (code-review medium), then Step 3 of "), out)

    def test_noprefix_does_not_cut_paths(self):
        self.git("config", "diff.noprefix", "true")
        self.write("b/a.ts", "export const a = 1;\n")
        self.mark()
        self.write("b/a.ts", "export const a = 2;\n")
        _, out = self.run_script("polish")
        self.assertIn("b/a.ts: -1, +1", out)


class CodeLines(unittest.TestCase):

    def rows(self, before, after):
        with tempfile.TemporaryDirectory() as tmp:
            for side, files in (("a", before), ("b", after)):
                for path, text in files.items():
                    file = Path(tmp, side, path)
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_text(text)
            diff = subprocess.run(["git", "diff", "--no-index", "--no-color", "--no-ext-diff", "--no-renames", "-U0",
                                   "--src-prefix=", "--dst-prefix=", "a", "b"], cwd=tmp, env=ENV, capture_output=True, text=True)
            self.assertIn(diff.returncode, (0, 1), diff.stderr)
            return SD.rows(SD.code_lines(diff.stdout))

    def test_a_code_line_with_a_trailing_comment_is_code(self):
        self.assertEqual(self.rows({"src/a.ts": "export const a = 1;\nexport const b = 2;\n"},
                                   {"src/a.ts": "export const a = 1;\nexport const b = 3; // was 2\n"}), ["src/a.ts: -2, +2"])

    def test_an_open_block_comment_does_not_hide_the_next_hunk(self):
        body = ["/**", " * doc", " */", "export const a = 1;"] + [f"export const x{i} = {i};" for i in range(8)] + ["export const b = 2;"]
        changed = list(body)
        changed[0] = "/** reworded"  # a hunk that opens a block comment and leaves it open
        changed[-1] = "export const b = 5;"  # a later hunk with code
        self.assertEqual(self.rows({"src/a.ts": "\n".join(body) + "\n"}, {"src/a.ts": "\n".join(changed) + "\n"}),
                         [f"src/a.ts: -{len(body)}, +{len(body)}"])

    def test_requirements_and_cmake_files_are_code(self):
        self.assertEqual(self.rows({"requirements-dev.txt": "pytest==7\n", "CMakeLists.txt": "add_executable(a a.c)\n", "notes.txt": "prose\n"},
                                   {"requirements-dev.txt": "pytest==8\n", "CMakeLists.txt": "add_executable(a b.c)\n", "notes.txt": "more prose\n"}),
                         ["CMakeLists.txt: -1, +1", "requirements-dev.txt: -1, +1"])

    def test_a_line_that_only_starts_like_a_comment_is_code(self):
        cases = {
            "src/m.ts": ["  * b; // x", "/* a */ f(2);", "--i; // dec"],
            "src/m.c": ["#define X 1 // y", "*/ foo();"],
            "src/m.html": ["<!-- x --> <div>"],
            "src/m.css": ["* { color: red } /* x */"],
        }
        before = {path: "\n".join(f"keep{i}();" for i in range(len(code))) + "\n" for path, code in cases.items()}
        after = {path: "\n".join(code) + "\n" for path, code in cases.items()}
        self.assertEqual(self.rows(before, after), sorted(
            f"{path}: " + ", ".join([f"-{i + 1}" for i in range(len(code))] + [f"+{i + 1}" for i in range(len(code))])
            for path, code in cases.items()))

    def test_comments_in_each_language_are_not_code(self):
        cases = {"src/m.ts": ["// a", "/* b */", "/*", " * c", "*/"], "src/m.py": ["# a", '"""b"""'],
                 "src/m.sql": ["-- a"], "src/m.html": ["<!-- a -->"], "src/m.css": ["/*", " * a", " */"]}
        self.assertEqual(self.rows({path: "" for path in cases}, {path: "\n".join(c) + "\n" for path, c in cases.items()}), [])

    def test_a_star_line_outside_a_known_block_is_code(self):
        self.assertEqual(self.rows({"src/a.ts": "export const z = 0\n  * height\n"},
                                   {"src/a.ts": "export const z = 0\n  * (height + pad)\n"}), ["src/a.ts: -2, +2"])

    def test_a_string_built_from_a_triple_quoted_literal_is_code(self):
        self.assertEqual(self.rows({"q.py": "Q = 1\n'''SELECT a'''.format(x)\n"}, {"q.py": "Q = 1\n'''SELECT b'''.format(x)\n"}),
                         ["q.py: -2, +2"])


class Review(Repo):
    def test_a_fix_without_a_comment(self):
        self.mark()
        self.write("src/a.ts", "export const a = 1;\nexport const b = a ?? 2;\n")
        _, out = self.run_script("review")
        self.assertEqual(out[0], "review delta: 1 file, no comment on an added line")
        self.assertEqual(out[-1], "next: nothing to polish")

    def test_a_fix_that_adds_a_comment_gets_the_comment_pass(self):
        self.write("src/a.ts", "// already here\nexport const a = 1;\nexport const b = 2;\n")
        self.mark()
        self.write("src/a.ts", "// already here\nexport const a = 1;\n// The first check counts nothing.\nexport const b = 2;\n")
        _, out = self.run_script("review")
        self.assertEqual(out[0], "src/a.ts: 3")
        self.assertIn("review delta: 1 file, 1 comment on added lines", out)
        self.assertRegex(out[-1], r"^next: comment pass on review's fixes — .*risk: low.*; read /.*/go/references/deltas\.md$")

    def test_review_without_a_mark_says_read_the_diff_yourself(self):
        code, out = self.run_script("review")
        self.assertEqual(code, 1)
        self.assertEqual(out[-1], "next: read the diff yourself — a comment a review fix added → comment pass on it; none → nothing to polish")

    def test_outside_a_repo_review_says_read_the_diff_yourself(self):
        with tempfile.TemporaryDirectory() as bare:
            code, out = self.run_script("review", cwd=bare)
        self.assertEqual(code, 1)
        self.assertTrue(out[-1].startswith("next: read the diff yourself — a comment a review fix added"), out)

    def test_no_fix(self):
        self.mark()
        _, out = self.run_script("review")
        self.assertEqual(out, ["review delta: none", "next: nothing to polish"])


if __name__ == "__main__":
    unittest.main()
