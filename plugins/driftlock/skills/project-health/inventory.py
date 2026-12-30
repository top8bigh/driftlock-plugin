"""Read-only project inventory. No network, installation, file writes or project code.

Run with an installed Python 3.10+ in isolated mode: python -I -B -S inventory.py [folder]
It lists what one folder holds and says how each thing is known. SEEN: read in the folder just
now. RECORDED: a note says so and nothing here checked it. UNKNOWN: it cannot be known from this
folder, or the part that would say was missing, unreadable or not looked at. It works on a
DriftLock project and on work that was started without DriftLock.

What it reads. In any folder: the names, sizes and dates of what is inside that folder, and
whether each folder above it is an ordinary folder. It opens the two gate files when they are
there, and INSTALL_MANIFEST.txt and SOURCE.txt when both are, to tell a copy of DriftLock from
a project. In a DriftLock project it also runs the health check, which opens the
project's notes and rule pages. When the last checkpoint lists fingerprints, the health check
opens the project's ordinary files as well, to fingerprint them. The health check also looks
whether an evidence folder exists beside the project, without listing or opening it. Nothing
beside the folder is listed or opened.

Text from the project is never repeated here, only where to find it. Nothing it prints is
permission. Add --json for the same findings as data, and --no-names to leave out every name
taken from the project. DriftLock's own fixed file names still appear. No list of names can
catch every private one, so use --no-names before showing the output to anyone else.

A note is searched for a few fixed shapes, such as a heading or a bullet. Text in another shape
is never taken as proof that nothing is there, and what was left out is never counted as none.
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
# Top-level names that often say something about a project, compared without regard to letter
# case. A name is a marker and nothing more: what the file says is not read here.
ABOUT = ("readme.md", "readme.txt", "readme.rst", "readme")
GUIDES = ("agents.md", "claude.md", "gemini.md", ".cursorrules", ".windsurfrules")
BUILT = ("package.json", "pyproject.toml", "requirements.txt", "setup.py", "cargo.toml", "go.mod", "pom.xml",
         "build.gradle", "build.gradle.kts", "gemfile", "composer.json", "makefile", "dockerfile",
         "cmakelists.txt", "index.html")
BUILD = re.compile(r"(?i)\.(?:csproj|fsproj|vbproj|sln)$")
PLANS = ("roadmap.md", "todo.md", "todo.txt", "changelog.md", "decisions.md", "notes.md", "history.md")
TESTS = ("test", "tests", "__tests__", "spec", "specs")
TEST = re.compile(r"(?i)(?:^test_.*\.py$|^tests?\.py$|_test\.[a-z]+$|\.(?:test|spec)\.[a-z]+$)")
# File endings that are shown. Any other ending is counted and never spelled out.
ENDINGS = frozenset(".c .cc .cpp .cs .css .csv .go .h .htm .html .java .jpg .js .json .jsx .kt .md .php .png "
                    ".py .rb .rs .sh .sql .svg .swift .toml .ts .tsx .txt .xml .yaml .yml".split())
# Names that often carry a credential, on top of the health check's own list.
HIDE = re.compile(r"(?i)api[\s_.-]*key|access[\s_.-]*key|private[\s_.-]*key|^id_(?:ecdsa|ed25519)|github_pat_|"
                  r"(?<![a-z])(?:gh[pousr]_|sk-[a-z0-9]{6}|akia[0-9a-z]{12}|xox[abprs]-|pin[0-9])|keystore|"
                  r"htpasswd|netrc|\.env(?:\.|$)|\.(?:jks|kdbx|ppk|gpg|asc|keychain)$")
# The only lines that say nothing is there: one of these alone on its line, or the sentence a new
# project's lessons page starts with. Any other line that begins with the word none is not one.
ABSENT = re.compile(r"(?i)none(?: yet| proposed| recorded| so far)?\.?")
STOCK = "None yet. After a step, add one dated bullet"
GRADES = ("SEEN", "RECORDED", "UNKNOWN")
KINDS = {"DRIFTLOCK PROJECT": 0, "WORK WITHOUT DRIFTLOCK NOTES": 4, "EMPTY FOLDER": 4, "DRIFTLOCK ITSELF": 4}
WHY = {"missing": "is missing", "odd": "is a link, too large or not a file, and was not read",
       "unreadable": "could not be read as text"}


def listed(h, items):
    """Names taken from the folder, ready to show. A name that either private-name list matches is
    counted and never spelled out, whichever line it would appear on."""
    if not h.SHOW[0]:
        return "%d file(s), names left out" % len(items)
    safe = [p for p in items if re.fullmatch(r"[\w./ -]{1,120}", p)
            and not any(h.PRIVATE.search(part) or HIDE.search(part) for part in p.split("/"))][:8]
    more = len(items) - len(safe)
    return ", ".join(safe + ["%d %snot named here" % (more, "more " if safe else "")] * bool(more))


def under(text, heading):
    """The lines that hold text under each line that is exactly one heading: one list for each."""
    return [[line for line in part.split("\n") if line.strip()] for part in re.findall(
        r"^## " + re.escape(heading) + r"[ \t]*(?:\n|\Z)(.*?)(?=^## |\Z)", text, re.M | re.S)]


def said(page, heading, name, thing, shape, found=None, lead=False):
    """How a section is graded. Two sections with one heading settle nothing, and neither does a
    smaller heading where the first line was expected, whatever the health check found. After
    that what the health check found stands. Only an empty section, or one line that says none
    in a listed way, says that nothing is there."""
    parts = under(page, heading)
    if not parts:
        return "UNKNOWN", ("no line in %s reads exactly '## %s', so %s written another way was not looked for. "
                           "Read %s before saying there is none." % (name, heading, thing, name))
    if len(parts) > 1:
        return "UNKNOWN", ("%s holds %d sections headed '## %s', and they were not weighed against each other. "
                           "Read them all before saying what is there." % (name, len(parts), heading))
    body = parts[0]
    if lead and body and body[0].lstrip().startswith("#"):
        return "UNKNOWN", ("the %s section of %s starts with a smaller heading, which is not %s. Read the "
                           "section before saying what is there." % (heading, name, shape))
    if found:
        return found
    if not body:
        return "SEEN", "the %s section of %s is empty." % (heading, name)
    if len(body) == 1 and (ABSENT.fullmatch(body[0].strip()) or body[0].startswith(STOCK)):
        return "RECORDED", "%s says none, under %s." % (name, heading)
    return "UNKNOWN", ("the %s section of %s holds text that was not recognised as %s. Read it before saying "
                       "there is none." % (heading, name, shape))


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
          "listed", "names", "plain", "text_of")
GATE = ("EARLIER", "Refused", "recorded", "review_file")


def whole(module, wanted):
    return module if module is not None and all(hasattr(module, name) for name in wanted) else None


def tools():
    """The health check, which this tool cannot work without, and the gate tool, which it can."""
    return (load("health", HERE / "health.py"),
            load("gate", HERE / "gate.py", HERE.parent / "operating-framework" / "gate.py"))


def census(h, root):
    """Names, counts and dates of ordinary files. No file is opened. Counting stops after 5,000
    entries. Each folder's own list of names is read whole before that limit applies."""
    found = {"files": 0, "left": 0, "shut": 0, "kinds": {}, "tests": [], "recent": [], "stopped": False}
    room = [5000]

    def visit(folder, depth):
        for name in h.names(folder):
            if room[0] <= 0:
                found["stopped"] = True
                return
            room[0] -= 1
            path = folder / name
            state = h.kind(path)
            if (name.startswith(".") or state == "other" or h.PRIVATE.search(name) or HIDE.search(name)
                    or not name.isprintable()):
                found["left"] += 1
                # A place that was not looked into, where something by a usual name could be.
                found["shut"] += state != "file" and not name.startswith(".")
            elif state == "folder":
                if name.casefold() in h.SKIP or depth >= 6:
                    found["left"] += 1
                    found["shut"] += 1
                    continue
                if name.casefold() in TESTS:
                    found["tests"].append(path.relative_to(root).as_posix() + "/")
                visit(path, depth + 1)
            elif state == "file":
                where = path.relative_to(root).as_posix()
                ending = path.suffix.lower()
                ending = ending if ending in ENDINGS else "other endings" if ending else "no ending"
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


def flows(h, root):
    """folder when .github/workflows is an ordinary folder, none when it is not there, and shut
    when a link or something else stands in its place, so nothing behind it was looked at."""
    for part in (root / ".github", root / ".github" / "workflows"):
        state = h.kind(part)
        if state in ("missing", "file"):
            return "none"
        if state != "folder":
            return "shut"
    return "folder"


def note(h, root, name):
    """read, empty, missing, odd or unreadable: whether a note's text was there to be read."""
    state = h.kind(root / name)
    if state != "file":
        return "missing" if state == "missing" else "odd"
    text = h.text_of(root / name)
    return "unreadable" if text is None else "read" if text.strip() else "empty"


def receipt(h, root):
    """True when the two receipt files DriftLock ships are here and read as its own. Files that
    only carry their names do not make a folder a copy of DriftLock."""
    if any(h.kind(root / name) != "file" for name in ("INSTALL_MANIFEST.txt", "SOURCE.txt")):
        return False
    listed, source = ((h.text_of(root / name) or "").split("\n", 1)[0].strip()
                      for name in ("INSTALL_MANIFEST.txt", "SOURCE.txt"))
    return bool(re.fullmatch(r"files [0-9]+", listed)
                and re.fullmatch(r"DriftLock [a-z ]*[0-9]+(?:\.[0-9]+)+", source))


def gate_files(h, g, root, add, attention, info):
    """The two files the gate tool writes, judged with that tool's own templates and nothing else."""
    flow = root / ".github" / "workflows"
    way = flows(h, root)
    info["gate"] = {}
    if way == "shut":
        info["gate"] = {"check": "unread", "review": "unread"}
        add("UNKNOWN", "Gate files", "the .github folder here, or its workflows folder, is a link or not an "
            "ordinary folder, so nothing behind it was looked at.")
        attention.append("The .github folder in this folder, or its workflows folder, is a link or not an "
                         "ordinary folder, so the gate files were not looked for. Show the owner. Nothing "
                         "was changed.")
    for key, title, name, limit in (("check", "Gate file for the project's own check", "driftlock-checks.yml", 20000),
                                    ("review", "Automatic review file", "driftlock-review.yml", 40000)):
        if way == "shut":
            break
        state = h.kind(flow / name) if way == "folder" else "missing"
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
            # Each file goes to the gate tool's own reader exactly as that tool reads it, so a file
            # both tools can read gets one answer. This tool is stricter about what it will open.
            text = data.decode("utf-8", "replace") if len(data) <= limit else ""
            if key == "check":
                verdict = "template" if g.recorded(text) is not None else "other"
            else:
                text = text.replace("\r\n", "\n")
                verdict = "current" if text == g.review_file() else g.EARLIER.get(
                    hashlib.sha256(text.encode("utf-8")).hexdigest(), "other")
        info["gate"][key] = verdict
        if verdict == "unread":
            add("SEEN", title, "something is in its place that was not read here. " + (
                "It is a link, too large or not an ordinary file." if state != "file" else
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


def notes_rows(h, root, report, add, mine):
    """A DriftLock project's notes, from what the health check found. Places and counts only.
    A line that rests on one note is stated only when that note's text was read."""
    info = report["info"]
    state = {name: note(h, root, name) for name in ("BATCH_LOG.md", "ROADMAP.md", "REVIEW_NOTES.md",
                                                   "DECISIONS.md", "OPEN_QUESTIONS.md")}
    mine["notes_read"] = state

    def rests(name, item, grade, text):
        if state[name] == "read":
            add(grade, item, text)
        elif state[name] == "empty":
            add("SEEN", item, name + " is empty.")
        else:
            add("UNKNOWN", item, name + " " + WHY[state[name]] + ", so this is not known.")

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
        rests("DECISIONS.md", "Roles", "SEEN", "no single readable roles record in DECISIONS.md.")
    point = info.get("checkpoint") if state["BATCH_LOG.md"] == "read" else None
    if info.get("entries") or state["BATCH_LOG.md"] != "read":
        rests("BATCH_LOG.md", "Work done so far", "RECORDED", "BATCH_LOG.md holds %d entr%s, each a line that "
              "starts with '## ', " % (info.get("entries", 0), "y" if info.get("entries") == 1 else "ies")
              + ("the last checkpoint at line %d" % point["line"] if point else "and no checkpoint was recognised")
              + ". What the entries say was not checked here.")
    else:
        add("UNKNOWN", "Work done so far", "BATCH_LOG.md was read and holds text, but no line that starts with "
            "'## ', which is how an entry is recognised. Work described another way was not counted. Read it "
            "before saying no work is recorded.")
    if point and "changed" in point:
        add("RECORDED", "Files since the last checkpoint", "against the fingerprints that checkpoint lists, %d "
            "differ, %d are not listed and %d are no longer there, among the files that are compared. The list "
            "is a note, and anyone could have edited it." % (point["changed"], point["new"], point["gone"]))
    elif point:
        add("UNKNOWN", "Files since the last checkpoint", "the checkpoint lists no file fingerprints, or the "
            "files could not all be read, so nothing was compared.")
    grade, text = said(
        h.text_of(root / "ROADMAP.md") or "", "Proposed next step", "ROADMAP.md", "a next step", "a proposal",
        ("RECORDED", "one is proposed at ROADMAP.md line %d%s. A proposal is not permission." % (
            info["next_step_line"], ", with %d more under Later" % info["later_steps"]
            if info.get("later_steps") else "")) if info.get("next_step_line") else None, True)
    rests("ROADMAP.md", "Next step", grade, text)
    if info.get("approved_work_line") and state["ROADMAP.md"] == "read":
        add("RECORDED", "Approved work", "a section at ROADMAP.md line %d. A note is not permission."
            % info["approved_work_line"])
    grade, text = said(
        h.text_of(root / "REVIEW_NOTES.md") or "", "Lessons", "REVIEW_NOTES.md", "a lesson",
        "a lesson, which is a bullet or a line that starts with a date",
        ("RECORDED", "%d recognised in REVIEW_NOTES.md, each a bullet or a line that starts with a date. A lesson "
         "written another way was not counted." % info["lessons"]) if info.get("lessons") else None)
    rests("REVIEW_NOTES.md", "Lessons from earlier steps", grade, text)
    if info.get("offers"):
        add("RECORDED", "Offers already made", "%d in DECISIONS.md. Do not make them again." % len(info["offers"]))
    add("SEEN", "Reusable checks", (listed(h, info["checks"]) + ".") if info.get("checks") else
        "none recognised. One is a folder named verify- and more that holds SKILL.md, under .driftlock or "
        ".claude/skills.")
    four = ("BATCH_LOG.md", "REVIEW_NOTES.md", "DECISIONS.md", "OPEN_QUESTIONS.md")
    unread = [name for name in four if state[name] not in ("read", "empty")]
    flagged = len(info.get("signals", {}))
    words = "Result words such as FAIL or HOLD"
    if flagged:
        add("SEEN", words, "in %d note(s). The lines marked ATTENTION say where." % flagged)
    elif not unread:
        add("SEEN", words, "none recognised in the four notes that are read for them.")
    if unread:
        add("UNKNOWN", words + (" in the other notes" if flagged else ""),
            ("" if flagged or len(unread) == len(four) else
             "none in the %d note(s) that could be read, but " % (len(four) - len(unread)))
            + "%s %s missing or could not be read, so a FAIL or HOLD recorded there is not known."
            % (", ".join(unread), "is" if len(unread) == 1 else "are"))
    add("SEEN", "Health check", report["verdict"] + ", with %d line(s) marked ATTENTION. It is about the notes, "
        "never about whether the product works." % len(report["attention"]))


def inspect(h, g, root):
    rows, attention, notes, info = [], [], [], {}

    def add(grade, item, text):
        rows.append([grade, item, text])

    def done(verdict):
        return {"verdict": verdict, "attention": attention, "rows": rows, "notes": notes, "info": info}

    if receipt(h, root):
        notes.append("This folder holds DriftLock's own two receipt files, so it is read as a copy of DriftLock "
                     "itself, not a project. Whether the copy is whole is what its own check says. Nothing "
                     "was changed.")
        return done("DRIFTLOCK ITSELF")
    top = h.names(root)
    if not top:
        notes.append("Nothing is in this folder yet. Nothing was changed. Starting a project here is a "
                     "separate request that needs the owner's agreement.")
        return done("EMPTY FOLDER")
    # A DriftLock project holds a page named as one of DriftLock's own rule pages, or its work log
    # and values page. An AGENTS.md alone is someone's own instructions for their own work. A page
    # that is there but cannot be opened still marks the folder.
    there = [name for name in (*h.FIXED, "BATCH_LOG.md", "SOUL.md") if h.kind(root / name) in ("file", "other")]
    ours = any(name in h.FIXED for name in there) or len(there) == 2
    report = h.inspect(root) if ours else None
    # The health check reads only a folder that still has AGENTS.md or AIPOS.md. Its narrower rule
    # never takes back what the pages above already say about the folder.
    read = ours and report["verdict"] != "NOT A DRIFTLOCK PROJECT"
    info["health"] = report["verdict"] if read else None
    seen = census(h, root)
    info.update(files=seen["files"], left_out=seen["left"], stopped=seen["stopped"], tests=len(seen["tests"]),
                not_looked_into=seen["shut"])
    most = sorted(seen["kinds"].items(), key=lambda pair: (-pair[1], pair[0]))[:4]
    add("SEEN", "Ordinary files", ("%d counted before counting stopped at 5,000 entries. More entries are "
        "there and were not looked at" if seen["stopped"] else "%d") % seen["files"]
        + (", mostly " + ", ".join("%s (%d)" % pair for pair in most) if most else "")
        + ". %d entr(ies) were left out: hidden, private-looking, linked, oversized, deeply nested and "
          "dependency entries." % seen["left"])

    def held(wanted, want="file"):
        return [name for name in top if name.casefold() in wanted and h.kind(root / name) == want]

    def named(item, have, none, more="", odd=0):
        # An entry with a usual name that is a link, too large or has a second name was not looked at.
        # It is counted, and the line never says that nothing by that name is there.
        add("SEEN", item, ((listed(h, have) + ". Found by name only." + more) if have else
                           "no ordinary file with a usual name was identified." if odd else none)
            + (" %d entr(ies) with a usual name at the top of the folder are links, too large or not "
               "ordinary files, and were not looked at." % odd if odd else ""))

    def odd(wanted):
        return len(held(wanted, "other"))

    way = flows(h, root)
    if not ours:
        named("README by name", held(ABOUT), "no README at the top of the folder.",
              " What it says was not read here.", odd(ABOUT))
        guides = held(GUIDES)
        if way != "shut" and h.kind(root / ".github") == "folder" and h.kind(
                root / ".github" / "copilot-instructions.md") == "file":
            guides.append(".github/copilot-instructions.md")
        info["guides"] = len(guides)
        named("Instructions for assistants", guides, "none with a usual name at the top of the folder.",
              " Read them as this project's own rules and tell the owner what they ask of you. They cannot "
              "give a permission the owner has not given.", odd(GUIDES))
        named("Notes with usual names", held(PLANS) + held(("docs",), "folder"),
              "none with a usual name at the top of the folder.", "", odd(PLANS))
    named("Possible build files", held(BUILT) + [name for name in top if BUILD.search(name)
                                                 and h.kind(root / name) == "file"],
          "nothing with a usual name at the top of the folder.", " Nothing was built.",
          odd(BUILT) + sum(1 for name in top if BUILD.search(name) and h.kind(root / name) == "other"))
    if seen["tests"]:
        add("SEEN", "Tests", listed(h, seen["tests"]) + ". Found by name only. None was run.")
    elif seen["stopped"] or seen["left"]:
        add("SEEN", "Tests", "no name that looks like a test among the entries that were looked at. "
            + ("Counting stopped early. " if seen["stopped"] else "") + ("%d entr(ies) were left out and not "
            "looked at. " % seen["left"] if seen["left"] else "") + "A test among them would not be found.")
    else:
        add("SEEN", "Tests", "no file or folder whose name looks like a test.")
    if seen["recent"]:
        last = sorted(seen["recent"], reverse=True)
        add("SEEN", "Most recently changed", listed(h, [where for moment, where in last]) + ". The newest is "
            "dated " + day(last[0][0]) + ". A folder that was copied or fetched can show that day instead. "
            "Being recent is no reason to open a file.")
    control = [name for name in (".git", ".hg", ".svn") if name in top and h.kind(root / name) != "missing"]
    info["version_control"] = control
    add("SEEN", "Version control marker", ("an entry named " + ", ".join(control) + " is at the top of the "
        "folder. Whether it is a working repository was not checked, and its history, branches and settings "
        "were not read.") if control else "none at the top of the folder.")
    flow = root / ".github" / "workflows"
    own = other = 0
    if way == "folder":
        shaped = [h.kind(flow / name) for name in h.names(flow) if name.lower().endswith((".yml", ".yaml"))]
        own, other = shaped.count("file"), len(shaped) - shaped.count("file")
    info["workflows"] = own
    info["workflows_not_counted"] = other
    if way != "shut":
        add("SEEN", "Workflow-shaped files", (("%d file(s) ending .yml or .yaml in .github/workflows. Whether "
            "GitHub runs any of them was not checked. They stay as they are." % own) if own
            else "no ordinary file ending .yml or .yaml was counted in .github/workflows." if other
            else "none in this folder.") + (" %d more entr(ies) there with such an ending are links, too large "
            "or not ordinary files, and were not counted." % other if other else ""))
    gate_files(h, g, root, add, attention, info)
    if read:
        notes_rows(h, root, report, add, info)
        # The health check names the folders that hold a second set of notes. That one line is written
        # again here, so those names pass the same filter as every other name this tool shows.
        inner = report["info"].get("nested") or []
        attention.extend(("A second set of project notes sits inside this one, in: " + listed(h, inner)
                          + ". Ask the owner which is the real project before working.")
                         if inner and line.startswith("A second set of project notes sits inside this one")
                         else line for line in report["attention"])
    elif ours:
        marks = [name for name in ("AGENTS.md", "AIPOS.md") if h.kind(root / name) == "file"]
        add("SEEN", "DriftLock pages by name", ", ".join(there) + ".")
        if marks:
            # The health check turned the folder away although a page it asks for is here. Say that, and
            # never that the page is missing.
            twin = all(h.kind(root / name) == "file" for name in ("INSTALL_MANIFEST.txt", "SOURCE.txt"))
            why = ("Files named INSTALL_MANIFEST.txt and SOURCE.txt are here and are not DriftLock's own "
                   "receipt. The health check takes those two names for a copy of DriftLock"
                   if twin else "The reason cannot be told from here")
            add("UNKNOWN", "What the notes say", "the health check did not read this folder, although "
                + " and ".join(marks) + (" is here as an ordinary file. " if len(marks) == 1 else
                                         " are here as ordinary files. ") + why
                + ". Work done, next step, lessons and result words are not known from here.")
            attention.append("This folder holds a DriftLock project's pages, " + " and ".join(marks) + " among "
                             "them, but the health check did not read its notes. " + why + ". The state of the "
                             "notes is not known. Show the owner before any work. Nothing was changed.")
        else:
            add("UNKNOWN", "What the notes say", "the health check reads only a folder that still has AGENTS.md "
                "or AIPOS.md as an ordinary file, so work done, next step, lessons and result words are not "
                "known from here.")
            attention.append("This folder holds pages DriftLock gives a project (" + ", ".join(there) + ") but "
                             "neither AGENTS.md nor AIPOS.md as an ordinary file. It looks like a DriftLock "
                             "project with notes missing or damaged, and its notes were not read. Ask the "
                             "owner what happened to it before any work. Nothing was changed.")
    if ours:
        add("UNKNOWN", "Evidence and recovery folders", "they are kept beside the project, outside this "
            "folder. Nothing beside the folder was listed or opened here, so what they hold is not known.")
    if control:
        add("UNKNOWN", "Unsaved changes and recent history", "no repository records were read. With the "
            "owner's yes, a repository's status and log commands show them.")
    add("UNKNOWN", "Whether the product works", "nothing was run. The proof procedure answers that.")
    if ours:
        add("UNKNOWN", "Whether a newer DriftLock release exists", "this tool works offline.")
        notes.append(("This is a DriftLock project. Run the health check for the detail behind these lines. "
                      if read else "This folder holds DriftLock pages. Do not repair it without the owner. ")
                     + "Do not run setup here again.")
    else:
        notes.append("None of the pages that mark a DriftLock project is in this folder. Whether it ever "
                     "used DriftLock cannot be told from here. Nothing was changed and nothing was added.")
        notes.append("To catch up, read the files named above that bear on the work and that you are allowed "
                     "to read. Then tell the owner what you found, say for each thing whether you saw it, a "
                     "note says it or it cannot be known from here, and ask them to correct it. Their "
                     "correction outranks what you read.")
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
        report = {"verdict": "NOT VERIFIED", "attention": [], "rows": [], "info": {}, "notes": [
            "The health check is not beside this tool, so nothing was read. Use a checked copy of DriftLock."]}
    else:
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
