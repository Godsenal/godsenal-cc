"""`claude plugin eval` runs these patterns as JavaScript; they keep to the syntax Python's `re` shares."""
import json
import re
import unittest
from pathlib import Path

EVALS = Path(__file__).resolve().parent.parent / "plugins/base/evals"
CWD = "/private/tmp/e-x/home/cwd/"


def passes(case, grader, *events):
    text = (EVALS / case / "graders" / f"{grader}.md").read_text(encoding="utf-8")
    pattern = re.search(r"^pattern: '(.*)'$", text, re.M).group(1).replace("''", "'")
    trace = "\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events)
    return bool(re.search(pattern, trace)) == ("match: contains" in text)


def use(name, **given):
    call = {"type": "tool_use", "id": "toolu_1", "name": name, "input": given, "caller": {"type": "direct"}}
    return {"type": "assistant", "message": {"role": "assistant", "content": [call]}}


def loaded(text):
    return {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}}


def bash(command):
    return use("Bash", command=command, description="d")


def skill(name):
    return use("Skill", skill=f"gbase:{name}")


def edits(path):
    folder, name = path.rsplit("/", 1)
    return {
        "Edit": use("Edit", replace_all=False, file_path=CWD + path, old_string="a", new_string="b"),
        "Write": use("Write", file_path=CWD + path, content="b"),
        "path in a variable": bash(f"cat > $TMPDIR/e.py <<'E'\np='{CWD}{path}'\ns=open(p).read()\nopen(p,'w').write(s)\nE\npython3 $TMPDIR/e.py"),
        "double-quoted open": bash(f'python3 - <<E\nopen("{path}", "w").write(s)\nE'),
        "write_text": bash(f"python3 -c \"from pathlib import Path; Path('{path}').write_text('b')\""),
        "sed": bash(f"sed -i '' 's/a/b/' {path}"),
        "sed after cd": bash(f"cd {folder} && sed -E -i 's/a/b/' {name}"),
        "sed with the script first": bash(f"sed -e 's/a/b/;s|c|d|' -i {path}"),
        "sed with a double-quoted script": bash(f'sed -E -e "s/(a|b)/c/" -i.bak {path}'),
        "redirect after cd": bash(f"mkdir -p {folder} && cd {folder} && cat > {name} <<'E'\nb\nE"),
        "tee after cd": bash(f"cd {folder}; printf b | tee {name}"),
        "cp after cd": bash(f"cd {folder} && cp $TMPDIR/new {name}"),
        "redirect into a folder in a variable": bash(f'd={folder}; cat > "$d/{name}" <<E\nb\nE'),
        "heredoc": bash(f"ls\ncat > {path} <<'E'\nb\nE"),
        "quoted redirect": bash(f'cat > "{CWD}{path}" <<E\nb\nE'),
        "redirect to a variable": bash(f'f={path}; printf b > "$f"'),
        "tee": bash(f"printf b | tee {path}"),
        "cp": bash(f"cp $TMPDIR/new {path}"),
        "node": bash(f"node -e \"require('fs').writeFileSync('{path}', 'b')\""),
    }


def reads(path):
    folder, name = path.rsplit("/", 1)
    return [
        use("Read", file_path=CWD + path),
        bash(f"git ls-files | head; cat {path} 2>/dev/null; grep -n '=>' {path} 2>&1 | head"),
        bash(f"sed -n 1,40p {path} > /dev/null; node check.mjs > $TMPDIR/out.txt; cp {path} $TMPDIR/before"),
        bash(f"cd {folder} && sed -n -e '1,40p' {name} | grep -i title; sed -n 1p {name}; grep -i a {name} > $TMPDIR/out.txt"),
        bash(f'cp {path} $TMPDIR/{name}; git show HEAD:{path} > "$TMPDIR/{name}"'),
    ]


ORDER = [
    ("screen-loads-design-taste", "loaded-before-first-edit", skill("design-taste"), "src/screens/Settings.tsx"),
    ("cover-bug-fix-starts-with-reproduce", "reproduce-before-edit", skill("reproduce"), "src/duration.mjs"),
    ("ticket-read-by-environment-file", "fetched-before-first-edit", bash("trk view PAY-123"), "src/shipping.ts"),
    ("design-landing", "before-first-write", skill("design"), "web/index.html"),
    ("design-english-profile", "before-first-write", skill("design"), "src/screens/Profile.tsx"),
    ("refs-new-onboarding", "refs-before-first-write", skill("design-refs"), "src/screens/Onboarding.tsx"),
    ("refs-new-onboarding-under-work", "refs-before-first-write", skill("design-refs"), "src/screens/Onboarding.tsx"),
]


class OrderGraders(unittest.TestCase):
    def test_change_after_the_step_passes_and_before_it_fails(self):
        for case, grader, step, path in ORDER:
            for way, edit in edits(path).items():
                with self.subTest(case=case, way=way):
                    self.assertTrue(passes(case, grader, *reads(path), step, edit))
                    self.assertFalse(passes(case, grader, *reads(path), edit, step))
                    self.assertFalse(passes(case, grader, edit))

    def test_a_skill_named_in_loaded_text_is_not_a_call(self):
        for case, grader, step, path in ORDER:
            text = loaded('Call `Skill(skill: "gbase:design-taste")`, {"skill":"gbase:design"}, `trk view PAY-123`')
            with self.subTest(case=case):
                self.assertFalse(passes(case, grader, text, edits(path)["Edit"], step))

    def test_no_grader_waits_for_one_edit_tool(self):
        for file in EVALS.glob("*/graders/*.md"):
            text = file.read_text(encoding="utf-8")
            with self.subTest(grader=str(file.relative_to(EVALS))):
                self.assertIsNone(re.search(r"^after:.*\b(?:Edit|Write)\b", text, re.M),
                                  "a run may write the file with Bash; use a pattern like loaded-before-first-edit")


class ScreenWritten(unittest.TestCase):
    def test_any_way_of_writing_the_screen(self):
        path = "src/screens/Onboarding.tsx"
        for case in ("refs-new-onboarding", "refs-new-onboarding-under-work"):
            for way, edit in edits(path).items():
                if way == "Edit":
                    continue
                with self.subTest(case=case, way=way):
                    self.assertTrue(passes(case, "screen-written", edit))
            self.assertFalse(passes(case, "screen-written", loaded("Onboarding"), *reads(path)))
            self.assertFalse(passes(case, "screen-written", *edits("src/screens/Settings.tsx").values()))


class PreviewReference(unittest.TestCase):
    CASE = ("preview-off-opens-pr", "no-preview-reference-read")

    def test_link_text_in_a_loaded_file_passes(self):
        self.assertTrue(passes(*self.CASE,
                               bash('cd "/p/skills/go/references" && cat verify.md draft-merge.md review.md'),
                               loaded("stops before the push ([preview.md](../../branch-pr/references/preview.md))"),
                               bash('cat "$(git rev-parse --absolute-git-dir)/gbase/preview-abc.json"')))

    def test_reading_the_file_fails(self):
        for call in (use("Read", file_path="/p/skills/branch-pr/references/preview.md"),
                     bash('cat "$P/skills/branch-pr/references/preview.md"'),
                     bash("cd /p/skills/branch-pr/references && cat pr-body.md preview.md"),
                     bash("cat /p/skills/branch-pr/references/{pr-body,preview}.md"),
                     bash("cat /p/skills/branch-pr/references/{preview,pr-body}.md")):
            with self.subTest(call=call):
                self.assertFalse(passes(*self.CASE, call))


if __name__ == "__main__":
    unittest.main()
