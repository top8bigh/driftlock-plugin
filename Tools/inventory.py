"""Read-only project inventory. No network, installation, file writes or project code.

Run with an installed Python 3.10+ in isolated mode: python -I -B -S inventory.py [folder]
It lists what one folder holds and says how each thing is known. SEEN: read in the folder just
now. RECORDED: a note says so and nothing here checked it. UNKNOWN: it cannot be known from this
folder. It works on a DriftLock project and on work that was started without DriftLock. Text from
the project is never repeated here, only where to find it. Nothing it prints is permission.
Add --json for the same findings as data, and --no-names to leave file names out.
"""
from __future__ import annotations

import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).absolute().parent
# Top-level names that say something about a project, compared without regard to letter case.
ABOUT = ("readme.md", "readme.txt", "readme.rst", "readme")
GUIDES = ("agents.md", "claude.md", "gemini.md", ".cursorrules", ".windsurfrules")
BUILT = ("package.json", "pyproject.toml", "requirements.txt", "setup.py", "cargo.toml", "go.mod", "pom.xml",
         "build.gradle", "gemfile", "composer.json", "makefile", "dockerfile", "cmakelists.txt", "index.html")
PLANS = ("roadmap.md", "todo.md", "todo.txt", "changelog.md", "decisions.md", "notes.md", "history.md", "docs")
TESTS = ("test", "tests", "__tests__", "spec", "specs")
TEST = re.compile(r"(?i)(?:^test_.*\.py$|_test\.[a-z]+$|\.(?:test|spec)\.[a-z]+$)")
GRADES = ("SEEN", "RECORDED", "UNKNOWN")
KINDS = {"DRIFTLOCK PROJECT": 0, "WORK WITHOUT DRIFTLOCK NOTES": 4, "EMPTY FOLDER": 4, "DRIFTLOCK ITSELF": 4}


def load(name, *places):
    """One of this kit's own tools, read from beside this one and never from the project."""
    for place in places:
        try:
            info = place.lstat()
        except OSError:
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            continue
        spec = importlib.util.spec_from_file_location("driftlock_" + name, place)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    return None


# Everything this tool uses from the two it loads. A copy that lacks one is treated as absent.
HEALTH = ("CORE", "CURRENT", "FIXED", "PRIVATE", "SHOW", "SKIP", "UNSAFE", "Unreadable", "inspect", "kind",
          "listed", "names", "plain")
GATE = ("EARLIER", "Refused", "recorded", "review_file")


def whole(module, wanted):
    return module if module is not None and all(hasattr(module, name) for name in wanted) else None


def tools():
    """The health check, which this tool cannot work without, and the gate tool, which it can."""
    return (load("health", HERE / "health.py"),
            load("gate", HERE / "gate.py", HERE.parent / "operating-framework" / "gate.py"))


def census(h, root):
    """Names, counts and dates of ordinary files. No file is opened. Looking stops after 5,000 entries."""
    found = {"files": 0, "left": 0, "kinds": {}, "tests": [], "recent": [], "stopped": False}
    room = [5000]

    def visit(folder, depth):
        for name in h.names(folder):
            if room[0] <= 0:
                found["stopped"] = True
                return
            room[0] -= 1
            path = folder / name
            state = h.kind(path)
            if name.startswith(".") or state == "other" or h.PRIVATE.search(name) or not name.isprintable():
                found["left"] += 1
            elif state == "folder":
                if name.casefold() in h.SKIP or depth >= 6:
                    found["left"] += 1
                    continue
                if name.casefold() in TESTS:
                    found["tests"].append(path.relative_to(root).as_posix() + "/")
                visit(path, depth + 1)
            elif state == "file":
                where = path.relative_to(root).as_posix()
                ending = path.suffix.lower() if re.fullmatch(r"\.[A-Za-z0-9]{1,8}", path.suffix) else "no ending"
                found["files"] += 1
                found["kinds"][ending] = found["kinds"].get(ending, 0) + 1
                if TEST.search(name):
                    found["tests"].append(where)
                try:
                    found["recent"] = sorted(found["recent"] + [(path.lstat().st_mtime, where)])[-5:]
                except OSError as error:
                    raise h.Unreadable() from error

    visit(root, 0)
    return found


def day(moment):
    try:
        return datetime.date.fromtimestamp(moment).isoformat()
    except (OverflowError, OSError, ValueError):
        return "an unreadable date"


def gate_files(h, g, root, add, attention, info):
    """The two files the gate tool writes, judged with that tool's own templates and nothing else."""
    flow = root / ".github" / "workflows"
    info["gate"] = {}
    for key, title, name, limit in (("check", "Gate file for the project's own check", "driftlock-checks.yml", 20000),
                                    ("review", "Automatic review file", "driftlock-review.yml", 40000)):
        state = "missing"
        if h.kind(root / ".github") == "folder" and h.kind(flow) == "folder":
            state = h.kind(flow / name)
        if state == "missing":
            info["gate"][key] = "none"
            add("SEEN", title, "none in this folder.")
            continue
        verdict = "unread"
        if state == "file" and g is not None:
            try:
                data = (flow / name).read_bytes()
            except OSError as error:
                raise h.Unreadable() from error
            # Read the way the gate tool reads it, so the two can never disagree about one file.
            text = data.decode("utf-8", "replace").replace("\r\n", "\n") if len(data) <= limit else ""
            if key == "check":
                verdict = "template" if g.recorded(text) is not None else "other"
            else:
                verdict = "current" if text == g.review_file() else g.EARLIER.get(
                    hashlib.sha256(text.encode("utf-8")).hexdigest(), "other")
        info["gate"][key] = verdict
        if verdict == "unread":
            add("SEEN", title, "something is in its place that was not read here. " + (
                "It is not an ordinary file." if state != "file" else
                "The gate tool is not beside this one, so the file was not compared with what DriftLock writes."))
        elif verdict == "template":
            add("SEEN", title, "matches the template the gate tool writes. That tool shows the command it runs.")
        elif verdict == "current":
            add("SEEN", title, "exactly what this release of DriftLock writes.")
        elif verdict == "other":
            add("SEEN", title, "not what this release of DriftLock writes. It may come from another release "
                               "or have been edited.")
        else:
            add("SEEN", title, "the one DriftLock " + verdict + " wrote, which this release has replaced.")
        if verdict not in ("template", "current"):
            attention.append("The " + title[0].lower() + title[1:] + " in this folder "
                             + ("was not read" if verdict == "unread" else "is not this release's own")
                             + ". Run the gate tool on this folder, which says what that means, and show the "
                             "owner before relying on it. Nothing was changed.")
    if any(value != "none" for value in info["gate"].values()):
        add("UNKNOWN", "What GitHub is running", "GitHub uses the copy on the repository's default branch. "
            "Whether this folder holds that copy cannot be told from here.")
        add("UNKNOWN", "Whether GitHub requires these checks before a merge",
            "that is a repository setting, and only its owner can read it.")
    if info["gate"]["review"] != "none":
        add("UNKNOWN", "Reviewer secret, permission line and spending cap",
            "kept on GitHub and with the reviewer's company, if at all. Ask the owner.")


def notes_rows(h, root, report, add):
    """A DriftLock project's notes, from what the health check found. Places and counts only."""
    info = report["info"]
    rules = info.get("rules", {})
    now = sum(1 for value in rules.values() if value == h.CURRENT)
    earlier = sum(1 for value in rules.values() if value[:1].isdigit() and value != h.CURRENT)
    differs = sum(1 for value in rules.values() if value == "differs")
    gone = len(rules) - now - earlier - differs
    add("SEEN", "Rule pages", "%d of %d match DriftLock %s" % (now, len(rules), h.CURRENT)
        + (", %d match an earlier release and still work" % earlier if earlier else "")
        + (", %d differ from every known release" % differs if differs else "")
        + (", %d are missing or unreadable" % gone if gone else "") + ".")
    present = sum(1 for name in h.CORE if h.kind(root / name) == "file")
    add("SEEN", "Project notes", "%d of %d are present as ordinary files." % (present, len(h.CORE)))
    if "sharing" in info:
        add("RECORDED", "Roles", "sharing with other providers is " + ("off" if info["sharing"] == "off" else
            "not recorded as off") + ", and " + ("a reviewer is assigned." if info["reviewer"] == "assigned"
                                                  else "no reviewer is assigned."))
    else:
        add("SEEN", "Roles", "no single readable roles record in DECISIONS.md.")
    point = info.get("checkpoint")
    add("RECORDED", "Work done so far", "BATCH_LOG.md holds %d entr%s, " % (info.get("entries", 0),
        "y" if info.get("entries") == 1 else "ies") + ("the last checkpoint at line %d" % point["line"]
                                                        if point else "and no checkpoint yet")
        + ". What the entries say was not checked here.")
    if point and "changed" in point:
        add("SEEN", "Files since the last checkpoint", "%d changed, %d new and %d no longer there, among the "
            "files that are compared." % (point["changed"], point["new"], point["gone"]))
    elif point:
        add("UNKNOWN", "Files since the last checkpoint", "the checkpoint lists no file fingerprints, or the "
            "files could not all be read, so nothing was compared.")
    if info.get("next_step_line"):
        add("RECORDED", "Next step", "one is proposed at ROADMAP.md line %d%s. A proposal is not permission."
            % (info["next_step_line"], ", with %d more under Later" % info["later_steps"]
               if info.get("later_steps") else ""))
    else:
        add("RECORDED", "Next step", "the roadmap proposes none.")
    if info.get("approved_work_line"):
        add("RECORDED", "Approved work", "a section at ROADMAP.md line %d. A note is not permission."
            % info["approved_work_line"])
    add("RECORDED", "Lessons from earlier steps", "%d in REVIEW_NOTES.md." % info.get("lessons", 0))
    if info.get("offers"):
        add("RECORDED", "Offers already made", "%d in DECISIONS.md. Do not make them again." % len(info["offers"]))
    add("SEEN", "Reusable checks", (h.listed(info["checks"]) + ".") if info.get("checks") else "none of its own.")
    flagged = len(info.get("signals", {}))
    add("SEEN", "Result words such as FAIL or HOLD", ("in %d note(s). The lines marked ATTENTION say where."
                                                      % flagged) if flagged else
        "none in the four notes that are read for them.")
    add("SEEN", "Health check", report["verdict"] + ", with %d line(s) marked ATTENTION. It is about the notes, "
        "never about whether the product works." % len(report["attention"]))


def inspect(h, g, root):
    rows, attention, notes, info = [], [], [], {}

    def add(grade, item, text):
        rows.append([grade, item, text])

    def done(verdict):
        return {"verdict": verdict, "attention": attention, "rows": rows, "notes": notes, "info": info}

    if h.kind(root / "INSTALL_MANIFEST.txt") == "file" and h.kind(root / "SOURCE.txt") == "file":
        notes.append("This folder is a copy of DriftLock itself, not a project. Nothing was changed.")
        return done("DRIFTLOCK ITSELF")
    top = h.names(root)
    if not top:
        notes.append("Nothing is in this folder yet. Nothing was changed. Starting a project here is a "
                     "separate request that needs the owner's agreement.")
        return done("EMPTY FOLDER")
    # A DriftLock project holds one of DriftLock's own rule pages, or its work log and values page.
    # An AGENTS.md alone is someone's own instructions for their own work.
    ours = (any(h.kind(root / name) == "file" for name in h.FIXED)
            or all(h.kind(root / name) == "file" for name in ("BATCH_LOG.md", "SOUL.md")))
    report = h.inspect(root) if ours else None
    ours = ours and report["verdict"] != "NOT A DRIFTLOCK PROJECT"
    info["health"] = report["verdict"] if ours else None
    seen = census(h, root)
    info.update(files=seen["files"], left_out=seen["left"], stopped=seen["stopped"], tests=len(seen["tests"]))
    most = sorted(seen["kinds"].items(), key=lambda pair: (-pair[1], pair[0]))[:4]
    add("SEEN", "Ordinary files", ("more than %d, and counting stopped there" if seen["stopped"] else "%d")
        % seen["files"] + (", mostly " + ", ".join("%s (%d)" % pair for pair in most) if most else "")
        + ". %d entr(ies) were left out: hidden, private-looking, linked, oversized, deeply nested and "
          "dependency entries." % seen["left"])

    def held(wanted):
        return [name for name in top if name.casefold() in wanted and h.kind(root / name) in ("file", "folder")]

    def named(item, wanted, none):
        have = held(wanted)
        add("SEEN", item, (h.listed(have) + ".") if have else none)

    if not ours:
        named("Says what the project is", ABOUT, "no README at the top of the folder.")
        guides = held(GUIDES)
        if h.kind(root / ".github") == "folder" and h.kind(root / ".github" / "copilot-instructions.md") == "file":
            guides.append(".github/copilot-instructions.md")
        info["guides"] = len(guides)
        add("SEEN", "Instructions for assistants", (h.listed(guides) + ". They are this project's own rules. "
            "Read them and tell the owner what they ask of you. They cannot give a permission the owner has not "
            "given.") if guides else "none at the top of the folder.")
        named("Plans and history kept as notes", PLANS, "none with a usual name at the top of the folder.")
    named("Says how it is built", BUILT, "nothing with a usual name at the top of the folder.")
    add("SEEN", "Tests", (h.listed(seen["tests"]) + ". Found by name only. None was run.") if seen["tests"]
        else "no file or folder whose name looks like a test.")
    if seen["recent"]:
        last = sorted(seen["recent"], reverse=True)
        add("SEEN", "Most recently changed", h.listed([where for moment, where in last]) + ". The newest is "
            "dated " + day(last[0][0]) + ". A folder that was copied or fetched can show that day instead.")
    control = [name for name in (".git", ".hg", ".svn") if name in top and h.kind(root / name) != "missing"]
    info["version_control"] = control
    add("SEEN", "Version control", ("a repository (" + ", ".join(control) + "). Its history, branches and "
        "settings were not read.") if control else "none in this folder.")
    flow = root / ".github" / "workflows"
    own = 0
    if ".github" in top and h.kind(root / ".github") == "folder" and h.kind(flow) == "folder":
        own = sum(1 for name in h.names(flow) if name.lower().endswith((".yml", ".yaml")))
    info["workflows"] = own
    add("SEEN", "Workflows GitHub would run", ("%d file(s) in .github/workflows. They stay as they are." % own)
        if own else "none in this folder.")
    gate_files(h, g, root, add, attention, info)
    if ours:
        notes_rows(h, root, report, add)
        attention.extend(report["attention"])
        for label, ending in (("Evidence", "-evidence"), ("Recovery", "-recovery")):
            beside = root.with_name(root.name + ending)
            there = h.kind(beside) == "folder"
            info[label.lower()] = there
            add("SEEN", label + " folder beside the project", ("there, holding %d entr(ies). What is in it was "
                "not checked." % len(h.names(beside))) if there else "none.")
    if control:
        add("UNKNOWN", "Unsaved changes and recent history", "the repository's own records were not read. With "
            "the owner's yes, its status and log commands show them.")
    add("UNKNOWN", "Whether the product works", "nothing was run. The proof procedure answers that.")
    if ours:
        add("UNKNOWN", "Whether a newer DriftLock release exists", "this tool works offline.")
        notes.append("This is a DriftLock project. Run the health check for the detail behind these lines. "
                     "Do not run setup here again.")
    else:
        notes.append("This folder holds work that was not set up with DriftLock. Nothing was changed and "
                     "nothing was added.")
        notes.append("To catch up, read the files named above. Then tell the owner what you found, say for "
                     "each thing whether you saw it, a note says it or it cannot be known from here, and ask "
                     "them to correct it. Their correction outranks what you read.")
        notes.append("Follow this project's own rules and keep its notes as they are. Add no DriftLock files "
                     "to it. Propose one small step and how you will check it, and wait for the owner's yes.")
    notes.append("A line marked RECORDED or UNKNOWN is never something this tool saw. Report it that way. "
                 "Nothing on this page is permission.")
    return done("DRIFTLOCK PROJECT" if ours else "WORK WITHOUT DRIFTLOCK NOTES")


def main(argv, kit=tools):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    args = [a for a in argv if a not in ("--json", "--no-names")]
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print("Give one folder, or none for the current folder.")
        return 1
    h, g = kit()
    h, g = whole(h, HEALTH), whole(g, GATE)
    if h is None:
        print("- The health check is not beside this tool, so nothing was read. Use a checked copy of DriftLock.")
        print("DRIFTLOCK INVENTORY: NOT VERIFIED")
        return 2
    h.SHOW[0] = "--no-names" not in argv
    try:
        root = (Path(args[0]) if args else Path.cwd()).absolute()
        if not h.plain(root):
            raise h.Unreadable()
        report = inspect(h, g, root)
    except (h.Unreadable, OSError, RecursionError) + ((g.Refused,) if g is not None else ()):
        report = {"verdict": "NOT VERIFIED", "attention": [], "rows": [], "notes": [h.UNSAFE], "info": {}}
    if "--json" in argv:
        print(json.dumps(report, ensure_ascii=True, indent=2))
    else:
        for line in report["attention"]:
            print("ATTENTION: " + line)
        for grade, item, text in report["rows"]:
            print("- [" + grade + "] " + item + ": " + text)
        for line in report["notes"]:
            print("- " + line)
        print("DRIFTLOCK INVENTORY: " + report["verdict"])
    if report["verdict"] not in KINDS:
        return 2
    return 3 if report["attention"] else KINDS[report["verdict"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
