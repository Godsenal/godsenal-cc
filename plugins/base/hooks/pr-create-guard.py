import json
import os
import re
import subprocess
import sys
from pathlib import Path

ESCAPE = "GBASE_PR_BY_HAND"
SHIP_PREP = Path(__file__).resolve().parents[1] / "skills/branch-pr/scripts/ship-prep"
REASON = (f"gbase: `gh pr create` by hand is refused in this repo, because a PR opened that way skips the draft check, the right --head and --base, "
          f"and gbase:monitor. Ship the change with Skill(skill: \"gbase:go\"), or, with the draft already written, run "
          f"`{SHIP_PREP} open <draft>` (`--base <branch>` for another base, `--draft`). If it fails, fix or report its `error:` line. "
          f"Only when the user said in words to open this PR by hand: `{ESCAPE}=1 gh pr create …`.")
RUNTIME_ONLY = "\0"
KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "!", "{", "time"}
WRAPPERS = {"command", "builtin", "exec", "nohup", "sudo", "env", "timeout", "gtimeout", "nice", "stdbuf", "caffeinate", "xargs"}
WRAPPER_VALUE_FLAGS = {"-u", "-n", "-I", "-P", "-L", "-s", "-k", "-g", "-C"}
SHELLS = {"sh", "bash", "zsh", "dash"}
ASSIGNMENT = re.compile(r"([A-Za-z_]\w*)=(.*)", re.S)
VARIABLE = re.compile(r"\$(?:(\w+)|\{(\w+)\})")
ANSI_C_QUOTED = re.compile(r"\$'((?:[^'\\]|\\.)*)'", re.S)
ANSI_C_ESCAPES = {"n": "\n", "t": "\t", "'": "'", '"': '"', "\\": "\\"}
HEREDOC = re.compile(r"<<(-?)[ \t]*((?:'[^'\n]*'|\"[^\"\n]*\"|\\.|[^\s'\"\\;&|<>()])+)")
REDIRECTION = re.compile(r"&>>?|<<<|[<>]{1,2}[&|]?")


class Unreadable(Exception):
    pass


class Shell:
    def __init__(self, cwd):
        self.dir, self.vars, self.opens = cwd, {}, []

    def nested(self, source, start, stop):
        saved = self.dir, dict(self.vars)
        end = self.walk(source, start, stop)
        self.dir, self.vars = saved
        return end

    def walk(self, s, i=0, stop=None):
        words, word, heredocs = [], None, []
        redirect = False

        def end_word():
            nonlocal word, redirect
            if word is not None:
                if not redirect:
                    words.append(word)
                redirect = False
            word = None

        def end_command():
            nonlocal words, redirect
            end_word()
            redirect = False
            if words:
                self.run(words)
            words = []

        while i < len(s):
            c = s[i]
            if c == stop:
                end_command()
                return i + 1
            if c == "\\":
                if s[i + 1:i + 2] != "\n":
                    word = (word or "") + s[i + 1:i + 2]
                i += 2
            elif c == "'":
                end = s.find("'", i + 1)
                if end < 0:
                    raise Unreadable
                word, i = (word or "") + s[i + 1:end], end + 1
            elif c == '"':
                text, i = self.expand(s, i + 1, '"')
                word = (word or "") + text
            elif m := ANSI_C_QUOTED.match(s, i):
                word, i = (word or "") + re.sub(r"\\(.)", lambda e: ANSI_C_ESCAPES.get(e[1], e[0]), m.group(1), flags=re.S), m.end()
            elif c in "$`":
                text, i = self.substitution(s, i)
                word = (word or "") + text
            elif c == "#" and word is None:
                end = s.find("\n", i)
                i = len(s) if end < 0 else end
            elif s.startswith("<<", i) and not s.startswith("<<<", i):
                if word and not word.isdigit():
                    end_word()
                word = None
                m = HEREDOC.match(s, i)
                if not m:
                    raise Unreadable
                heredocs.append((re.sub(r"['\"\\]", "", m.group(2)), bool(m.group(1)), not re.search(r"['\"\\]", m.group(2))))
                i = m.end()
            elif c in "<>" or s.startswith("&>", i):
                if s[i:i + 2] in ("<(", ">("):
                    i = self.nested(s, i + 2, ")")
                    word = (word or "") + RUNTIME_ONLY
                    continue
                if word and word.isdigit():
                    word = None
                end_word()
                i = REDIRECTION.match(s, i).end()
                redirect = True
            elif c == "\n":
                end_command()
                i += 1
                for delimiter, tabs, live in heredocs:
                    i = self.heredoc(s, i, delimiter, tabs, live)
                heredocs = []
            elif c == "(":
                end_command()
                i = self.nested(s, i + 1, ")")
            elif c in ";&|)":  # a `)` nobody opened ends a `case` pattern
                end_command()
                i += 1
            elif c in " \t\r":
                end_word()
                i += 1
            else:
                word = (word or "") + c
                i += 1
        if stop:
            raise Unreadable
        end_command()
        return i

    def heredoc(self, s, i, delimiter, tabs, live):
        body = []
        while i < len(s):
            end = s.find("\n", i)
            end = len(s) if end < 0 else end
            line = s[i:end]
            i = end + 1
            if (line.lstrip("\t") if tabs else line) == delimiter:
                break
            body.append(line)
        if live:  # an unquoted delimiter: the shell runs the substitutions in the body
            self.expand("\n".join(body), 0, None)
        return min(i, len(s))

    def expand(self, s, i, stop):
        text = ""
        while i < len(s):
            c = s[i]
            if c == stop:
                return text, i + 1
            if c == "\\":
                text += s[i + 1:i + 2] if s[i + 1:i + 2] in ('"', "\\", "$", "`") else "" if s[i + 1:i + 2] == "\n" else s[i:i + 2]
                i += 2
            elif c in "$`":
                part, i = self.substitution(s, i)
                text += part
            else:
                text += c
                i += 1
        if stop:
            raise Unreadable
        return text, i

    def substitution(self, s, i):
        if s[i] == "`":
            return RUNTIME_ONLY, self.nested(s, i + 1, "`")
        if s.startswith("$((", i):
            end = s.find("))", i)
            if end < 0:
                raise Unreadable
            return RUNTIME_ONLY, end + 2
        if s.startswith("$(", i):
            end = self.nested(s, i + 2, ")")
            here = re.fullmatch(r"\s*(pwd|git rev-parse --show-toplevel(\s+2>\s*/dev/null)?)\s*", s[i + 2:end - 1])
            return (self.dir or RUNTIME_ONLY if here else RUNTIME_ONLY), end
        if m := VARIABLE.match(s, i):
            name = m.group(1) or m.group(2)
            return self.vars.get(name, os.environ.get(name, RUNTIME_ONLY)), m.end()
        if s.startswith("${", i):
            end = s.find("}", i)
            if end < 0:
                raise Unreadable
            return RUNTIME_ONLY, end + 1
        return "$", i + 1

    def run(self, words):
        words, local = list(words), {}
        wrapped = False
        while words:
            w = words[0]
            if m := ASSIGNMENT.fullmatch(w):
                local[m.group(1)] = m.group(2)
            elif os.path.basename(w) in WRAPPERS:
                wrapped = True
            elif wrapped and w in WRAPPER_VALUE_FLAGS:
                words.pop(0)
            elif not (w in KEYWORDS or wrapped and (w.startswith("-") or re.fullmatch(r"[\d.]+[smhd]?", w))):
                break
            words = words[1:]
        if not words:
            self.vars.update(local)
            return
        name, args = os.path.basename(words[0]), words[1:]
        if name in ("export", "declare", "local", "readonly"):
            self.vars.update(m.groups() for m in map(ASSIGNMENT.fullmatch, args) if m)
        elif name in ("cd", "pushd"):
            target = next((a for a in args if not a.startswith("-") or a == "-"), os.path.expanduser("~"))
            unknown = self.dir is None or RUNTIME_ONLY in target or target == "-"
            self.dir = None if unknown else os.path.join(self.dir, os.path.expanduser(target))
        elif name == "eval":
            self.walk(" ".join(args))
        elif name in SHELLS:
            at = next((n for n, a in enumerate(args) if re.fullmatch(r"-[a-z]*c[a-z]*", a)), None)
            if at is not None and at + 1 < len(args):
                saved = self.dir, dict(self.vars)
                self.vars.update(local)
                self.walk(args[at + 1])
                self.dir, self.vars = saved
        elif name == "gh":
            self.gh(args, {**os.environ, **self.vars, **local})

    def gh(self, args, env):
        repo, positional, i = env.get("GH_REPO", ""), [], 0
        while i < len(args):
            a = args[i]
            if a in ("-R", "--repo"):
                i += 1
                repo = args[i] if i < len(args) else ""
            elif a.startswith(("--repo=", "-R")):
                repo = a.split("=", 1)[1] if "=" in a else a[2:]
            elif a in ("--help", "-h", "--dry-run"):
                return
            elif not a.startswith("-"):
                positional.append(a)
            i += 1
        if positional[:2] in (["pr", "create"], ["pr", "new"]) and env.get(ESCAPE) != "1" and self.dir:
            self.opens.append((self.dir, "" if RUNTIME_ONLY in repo else repo))


def git(directory, *args):
    p = subprocess.run(["git", "-C", directory, *args], capture_output=True, text=True, timeout=2)
    return p.stdout.strip() if p.returncode == 0 else ""


def uses_gbase(directory, repo):
    top = git(directory, "rev-parse", "--show-toplevel")
    if not top:
        return False
    if repo:
        slug = "/".join(re.sub(r"\.git$", "", repo.rstrip("/")).replace(":", "/").split("/")[-2:]).lower()
        if not re.search(rf"[:/]{re.escape(slug)}(\.git)?/?(\s|$)", git(directory, "remote", "-v").lower()):
            return False
    if git(directory, "config", "--get", "gbase.conventions"):
        return True
    for name in ("CLAUDE.md", "AGENTS.md"):
        file = Path(top) / name
        if file.is_file() and "<!-- gbase:verify:start -->" in file.read_text(encoding="utf-8", errors="ignore"):
            return True
    return False


def main():
    call = json.load(sys.stdin)
    shell = Shell(call["cwd"])
    try:
        shell.walk(call["tool_input"]["command"])
    except Unreadable:
        return
    if any(uses_gbase(*place) for place in dict.fromkeys(shell.opens)):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": REASON}}))


if __name__ == "__main__":
    main()
