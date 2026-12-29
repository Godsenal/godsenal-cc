import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def parse(version):
    return tuple(map(int, version.split(".")))


def running_version():
    return json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]


def oldest_install(project):
    record = json.loads((ROOT.parents[3] / "installed_plugins.json").read_text(encoding="utf-8"))
    versions = [entry["version"] for entries in record["plugins"].values() for entry in entries
                if Path(entry["installPath"]).resolve().parent == ROOT.parent
                and entry.get("projectPath") in (None, project)]
    return min(versions, key=parse, default=None)


def first_notice(session, installed):
    marker = Path(tempfile.gettempdir()) / f"gbase-stale-{re.sub(r'[^A-Za-z0-9-]', '', session)}-{installed}"
    try:
        os.close(os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    except OSError:
        return False
    return True


def main():
    call = json.load(sys.stdin.buffer)
    if os.environ.get("AGENT_HEADLESS") == "1":
        return
    own, installed = running_version(), oldest_install(os.environ.get("CLAUDE_PROJECT_DIR") or call["cwd"])
    if not installed or parse(own) >= parse(installed) or not first_notice(call["session_id"], installed):
        return
    print(json.dumps({
        "systemMessage": f"이 세션은 옛 gbase({own})로 돌고 있어요 (설치된 버전 {installed}). 이 세션에 /reload-plugins 를 입력하거나 새 세션에서 이어 가세요.",
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": (
                f"gbase: this session still runs gbase {own}, but {installed} is installed, so its skills and hooks are the old ones and newer rules "
                "and guards don't reach it. Say so once in your reply: the user can type `/reload-plugins` in this session, or carry on in a new one. "
                "You can't run that command yourself. This is only a notice: do the task as asked, and don't stop or close the session over it.")}}))


if __name__ == "__main__":
    main()
