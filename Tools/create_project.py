"""Optional local setup. Use an installed Python 3.10+ in isolated mode after consent.

Read a single JSON object on stdin. Create notes in a new directory, never build,
install, fetch, execute project code or change an existing project.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata


CORE = {"AGENTS.md", "CLAUDE.md", "SOUL.md", "ROADMAP.md", "DECISIONS.md",
        "OPEN_QUESTIONS.md", "BATCH_LOG.md", "REVIEW_NOTES.md"}
FIXED = {"AIPOS.md", "PROJECT_OPERATING_FRAMEWORK.md", "AGENTIC_ENGINEERING_LOOP.md",
         "REVIEWER_BRIEF.md", "REPO_SPINE_STARTER.md", "START_WITH_AI.md"}
PROMPTS = "AGENT_SESSION_PROMPTS.md"
ALL = CORE | FIXED | {PROMPTS}
FENCE = re.compile(r"^### `([A-Z_]+\.md)`\n\n~~~~markdown\n(.*?)^~~~~$", re.MULTILINE | re.DOTALL)
SLOT = re.compile(r"\{\{([A-Z_]+)}}")
REQUIRED = {"consent", "name", "goal", "step", "check", "tool", "provider"}
OPTIONAL = {"model", "preference", "decisions", "questions", "date", "later"}
TEMPLATE_DIGEST = "022c9bd1f4163362efef8e9e780e778b915b1433ae9f59d30dea1ecb89e4bdca"
PRIVATE = re.compile(r"(?i)(?:(?<![a-z0-9_])[a-z]:[\\/]|https?://[^/\s?#]*@|/(?:Users|home)/|~[/\\]|[\w.+-]+@[\w.-]+\.[a-z]{2,}"
                     r"|(?:password|token|api[_ -]?key|secret)\s*[:=]\s*\S+|(?:sk-|ghp_)\S{8,})")
RESERVED = re.compile(r"^(CON|AUX|NUL|PRN|COM[1-9]|LPT[1-9])$", re.I)


def real(path: Path, directory=False):
    info = path.lstat()
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("A linked location cannot be used.")
    if not (stat.S_ISDIR if directory else stat.S_ISREG)(info.st_mode):
        raise ValueError("Expected an ordinary directory or file.")
    if not directory and info.st_nlink != 1:
        raise ValueError("Expected an unlinked file.")
    return path


def drafts(source: str) -> dict[str, str]:
    pairs = FENCE.findall(source)
    if len(pairs) != len(CORE) or {name for name, _ in pairs} != CORE:
        raise ValueError("The eight project templates are incomplete.")
    return dict(pairs)


def settings(data):
    if type(data) is not dict or not REQUIRED <= data.keys() <= REQUIRED | OPTIONAL:
        raise ValueError("Supply all required setup details and no extra fields.")
    if data["consent"] != "setup":
        raise ValueError("Setup requires the owner's agreement.")
    # Later steps are a short ordered list. Every other detail is one line of text.
    listed = data.get("later", ["none"])
    if type(listed) is not list or not 1 <= len(listed) <= 5 or any(len(str(item)) > 300 for item in listed):
        raise ValueError("List one to five short later steps.")
    for value in [item for key, item in data.items() if key != "later"] + listed:
        if (not isinstance(value, str) or not value.strip() or len(value) > 1600
                or any(unicodedata.category(c) in ("Cc", "Zl", "Zp") for c in value)
                or any(part in value for part in ("{{", "}}", "<!--", "```", "~~~~"))
                or PRIVATE.search(value)):
            raise ValueError("Use short, plain, non-sensitive project details.")
        value.encode("utf-8")
    for field in ("name", "provider", "tool", "model"):
        if field in data and (len(data[field]) > 88 or re.search(r"[<>/\\`|]", data[field])):
            raise ValueError("Use a short descriptive name without path characters.")
    if "date" in data:
        from datetime import date
        if date.fromisoformat(data["date"]).isoformat() != data["date"]:
            raise ValueError("Use a calendar date.")
    slug = re.sub(r"[\W_]+", "-", data["name"].strip(), flags=re.UNICODE)[:48].strip("-")
    if not slug or RESERVED.fullmatch(slug):
        raise ValueError("Pick a different project name.")
    return slug


def template_digest(src):
    h = hashlib.sha256()
    for name in sorted(ALL):
        content = src[name].replace(b"\r\n", b"\n")
        if b"\r" in content or not content.strip():
            raise ValueError("Invalid starter.")
        h.update(name.encode("ascii") + b"\0" + hashlib.sha256(content).digest())
    return h.hexdigest()


def render(template: Path, data: dict, folder: str) -> dict[str, bytes]:
    settings(data)
    real(template, True)
    if {f.name for f in template.iterdir()} != ALL:
        raise ValueError("The starter must have exactly 15 files.")
    src = {name: real(template / name).read_bytes() for name in ALL}
    if template_digest(src) != TEMPLATE_DIGEST:
        raise ValueError("The starter differs from this release.")
    core = drafts(src["START_WITH_AI.md"].decode().replace("\r\n", "\n"))
    for name, body in core.items():
        if body != src[name].decode().replace("\r\n", "\n"):
            raise ValueError("A generated starter file is out of date.")
    roles = {"builder": {"provider": data["provider"], "model": data.get("model", "unknown"),
                         "tool": data["tool"]},
             "reviewer": None, "verifier": "builder", "sharing": "off",
             "status": "proposed", "date": data.get("date", "Not dated")}
    values = dict(PROJECT_NAME=data["name"], GOAL=data["goal"], STEP=data["step"],
                  FOLDER_NAME=folder, CHECK=data["check"], DATE=roles["date"],
                  ROLE_JSON=json.dumps(roles, indent=2, ensure_ascii=False),
                  PREFERENCE=data.get("preference", "None stated"),
                  DECISIONS=("Source: Owner. " + data["decisions"] if "decisions" in data else "None stated"),
                  QUESTIONS=data.get("questions", "None stated"),
                  LATER=("\n".join("%d. %s" % (number, item.strip())
                                   for number, item in enumerate(data["later"], 1))
                         if "later" in data else "None listed."))
    files = {name: src[name] for name in FIXED}
    for name, body in {**core, PROMPTS: src[PROMPTS].decode()}.items():
        text = SLOT.sub(lambda m: values[m[1]], body)
        if any(item in text for item in ("{{", "}}", "<!--")) or PRIVATE.search(text):
            raise ValueError("Unfinished or private project notes.")
        files[name] = text.encode()
    return files


def prepare(template: Path, parent: Path, data: dict) -> Path:
    slug = settings(data)
    # Check the final location, including an automatically selected Projects folder.
    # Inspect markers only. Never walk an owner's project or initialize a repository.
    for folder in (parent, *parent.parents):
        real(folder, True)
        for marker in (".git", ".hg", ".svn", "AGENTS.md", "CLAUDE.md", "AIPOS.md", "INSTALL_MANIFEST.txt"):
            try:
                (folder / marker).lstat()
            except FileNotFoundError:
                continue
            raise ValueError("Choose a parent outside existing projects.")
    for number in range(1, 1001):
        suffix = "" if number == 1 else "-" + str(number)
        dest = parent / (slug + suffix)
        if os.path.lexists(dest) or os.path.lexists(dest.with_name(dest.name + "-evidence")):
            continue
        content = render(template, data, dest.name)
        try:
            dest.mkdir(mode=0o700)
        except FileExistsError:
            continue
        for name, body in sorted(content.items()):
            real(dest, True)
            with (dest / name).open("xb") as handle:
                handle.write(body)
        if {f.name for f in dest.iterdir()} != ALL or any(
                real(dest / name).read_bytes() != body for name, body in content.items()):
            raise ValueError("Could not verify the written notes.")
        return dest
    raise ValueError("No free project name. Nothing was overwritten.")


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Ambiguous request.")
    return result


def main():
    if len(sys.argv) != 1:
        print("Read the start instructions. Provide setup data on stdin only.")
        return 1
    try:
        raw = sys.stdin.buffer.read(16385)
        if len(raw) > 16384:
            raise ValueError("Setup input is too large.")
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
        settings(data)
        entry = Path(__file__).absolute()
        real(entry)
        for folder in entry.parents:
            real(folder, True)
        here = entry.parent
        template = here.parent / "Portable" if here.name == "Tools" else here / "template"
        parent = Path.cwd()
        if parent.resolve().is_relative_to(here.parent):
            raise ValueError("Use an approved working folder outside the source.")
        try:
            (parent / "Projects").lstat()
        except FileNotFoundError:
            pass
        else:
            parent = parent / "Projects"
        dest = prepare(template, parent, data)
        print(json.dumps({"folder": dest.name, "files": len(ALL), "state": "awaiting build consent"}))
        return 0
    except (KeyError, OSError, ValueError, RecursionError, TypeError):
        print("SETUP STOPPED. Check the request, starter and destination. Inspect any partial folder before retrying.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
