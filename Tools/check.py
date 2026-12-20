"""Offline content check. No installation, network, file writes or project scan."""
import hashlib
import re
from pathlib import Path
import stat
import sys


class Damaged(Exception):
    pass


def read_file(root, name):
    if not re.fullmatch(r"[a-zA-Z0-9_. -]+(?:/[a-zA-Z0-9_. -]+)*", name):
        raise Damaged()
    node = root
    steps = name.split("/")
    for index, part in enumerate(steps):
        if part in (".", "..") or part != part.strip() or part.endswith("."):
            raise Damaged()
        node = node / part
        s = node.lstat()
        if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & 0x400:
            raise Damaged()
        if index == len(steps) - 1:
            if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or s.st_size > 4_000_000:
                raise Damaged()
        elif not stat.S_ISDIR(s.st_mode):
            raise Damaged()
    return node.read_bytes().replace(b"\r", b"")


def verify(root):
    manifest = read_file(root, "INSTALL_MANIFEST.txt").decode("utf-8").splitlines()
    if not manifest or manifest[0] != "files " + str(len(manifest) - 1) or len(manifest) < 2:
        raise Damaged()
    seen = set()
    for line in manifest[1:]:
        match = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
        if not match:
            raise Damaged()
        digest, name = match.groups()
        if name.casefold() in seen:
            raise Damaged()
        seen.add(name.casefold())
        data = read_file(root, name)
        if not data.strip() or hashlib.sha256(data).hexdigest() != digest:
            raise Damaged()
    required = {"readme.md", "tools/check.py", "tools/create_project.py", "portable/agents.md",
                "portable/start_with_ai.md", "portable/aipos.md", "chat.txt"}
    for prefix in (".agents/skills/", "plugins/driftlock/skills/"):
        for skill in ("start-project", "prove-it", "owner-update", "new-verify-skill",
                      "engineering-loop", "operating-framework", "reviewer-brief"):
            required.add(prefix + skill + "/skill.md")
    required.update({"plugins/driftlock/.claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
                     ".codex-plugin/plugin.json", "tools/review/ask_reviewer.py",
                     "tools/review/review_standards.md", "tools/review/reviewer_brief.md", "guide.md"})
    for name in ("agents", "claude", "soul", "roadmap", "decisions", "open_questions", "batch_log",
                 "review_notes", "agent_session_prompts", "start_with_ai", "aipos", "reviewer_brief",
                 "agentic_engineering_loop", "project_operating_framework", "repo_spine_starter"):
        for folder in ("portable/", ".agents/skills/start-project/template/",
                       "plugins/driftlock/skills/start-project/template/"):
            required.add(folder + name + ".md")
    if not required <= seen:
        raise Damaged()
    # Work only in a fresh copy. Never descend into unlisted directories or linked objects.
    dirs = {str(parent).replace("\\", "/") for name in seen for parent in Path(name).parents}
    actual = set()
    def inventory(folder):
        for item in folder.iterdir():
            rel = item.relative_to(root).as_posix()
            info = item.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise Damaged()
            if stat.S_ISDIR(info.st_mode):
                if rel == ".git":
                    continue
                if rel.casefold() not in dirs:
                    raise Damaged()
                inventory(item)
            else:
                key = rel.casefold()
                if key in actual:
                    raise Damaged()
                actual.add(key)
    inventory(root)
    if actual != seen | {"install_manifest.txt"}:
        raise Damaged()


def main():
    try:
        verify(Path(__file__).resolve().parents[1])
    except (Damaged, FileNotFoundError, NotADirectoryError, UnicodeError):
        print("DRIFTLOCK CHECK: FAIL")
        return 1
    except (OSError, ValueError, RuntimeError):
        print("DRIFTLOCK CHECK: NOT VERIFIED")
        return 2
    print("DRIFTLOCK CHECK: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
