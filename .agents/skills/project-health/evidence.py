"""Read-only check of saved proof. No network, installation, file writes or project code.

Run with an installed Python 3.10+ in isolated mode: python -I -B -S evidence.py [folder]
It answers one narrow question about a DriftLock project: for each proof the work log points
at, is the saved file still there, is it the same file, and does it state the result the log
says it states. It runs nothing. A file that matches shows what was saved. It never shows that
the check was sound, that it still fits the work as it is now, or that the product works.

What it reads. BATCH_LOG.md in the folder, and whether each folder above it is an ordinary
folder. In the evidence folder beside the project, whose name is the project's name followed by
-evidence, it counts the ordinary files and opens only the files a proof line names. Nothing
else beside the folder is listed or opened.

The one shape it recognises in the work log is a proof line:

    - Proof: <file in the evidence folder> | PASS | sha256:<64 characters>

The middle word is PASS, FAIL or NOT VERIFIED. In the saved file it looks for a line that reads
exactly Result: PASS, Result: FAIL or Result: NOT VERIFIED. Proof written any other way is not
looked for and is never counted as no proof. To get a proof line for a saved file, run
python -I -B -S evidence.py [folder] --line <file in the evidence folder>. It prints the line and
writes nothing.

Text from the project is never repeated here, only the line it sits on. Nothing it prints is
permission. Add --json for the same findings as data.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).absolute().parent
RESULTS = ("PASS", "FAIL", "NOT VERIFIED")
START = re.compile(r"^[ \t]*(?:[-*][ \t]+)?Proof:(.*)$")
SHAPE = re.compile(r"[ \t]*(\S(?:.*\S)?)[ \t]+\|[ \t]+(PASS|FAIL|NOT VERIFIED)[ \t]+\|[ \t]+sha256:([0-9a-f]{64})[ \t]*")
STATED = re.compile(r"^Result: (PASS|FAIL|NOT VERIFIED)[ \t]*$", re.M)
PART = re.compile(r"[\w. -]{1,100}")
FENCE = re.compile(r"^[ \t]*(?:```|~~~)")
MOST = 500
KINDS = {"SAVED PROOF MATCHES THE LOG": 0, "SAVED PROOF DOES NOT MATCH THE LOG": 3, "SAVED PROOF NOT SETTLED": 4,
         "NO PROOF LINES": 4, "NO WORK LOG": 4}
HEALTH = ("UNSAFE", "Unreadable", "kind", "names", "plain", "text_of")
LIMITS = ("This tool ran nothing. A file that matches shows what was saved. It does not show that the check "
          "was sound, that it fits the work as it is now, or that the product works. The proof procedure "
          "answers that. Nothing on this page is permission.")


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


def tools():
    """The health check, whose way of reading a folder safely this tool uses and cannot work without."""
    module = load("health", HERE / "health.py")
    return module if module is not None and all(hasattr(module, name) for name in HEALTH) else None


def parts(name):
    """The pieces of a name inside the evidence folder, or None when it could point anywhere else."""
    pieces = name.split("/")
    if len(pieces) > 6 or any(not PART.fullmatch(p) or p in (".", "..") or p != p.strip() or p.endswith(".")
                              for p in pieces):
        return None
    return pieces


def saved(h, store, name):
    """What one named file is: unsafe, missing, other, or its bytes."""
    pieces = parts(name)
    if pieces is None:
        return "unsafe", None
    there = h.kind(store)
    if there != "folder":
        # Not there is one thing. There, and not an ordinary folder, was not opened: nothing is known.
        return ("missing" if there == "missing" else "shut"), None
    place = store
    for piece in pieces[:-1]:
        place = place / piece
        found = h.kind(place)
        if found != "folder":
            return ("missing" if found == "missing" else "other"), None
    place = place / pieces[-1]
    found = h.kind(place)
    if found != "file":
        return ("missing" if found == "missing" else "other"), None
    try:
        return "file", place.read_bytes()
    except OSError as error:
        raise h.Unreadable() from error


def prints(data):
    """A file's fingerprint as it is and, for plain text only, with the other kind of line ending.
    A copy fetched on another device often differs in nothing else."""
    out = {hashlib.sha256(data).hexdigest()}
    try:
        text = data.decode("utf-8")
    except UnicodeError:
        return out
    unix = data.replace(b"\r\n", b"\n")
    if b"\r" not in unix and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text):
        out.update(hashlib.sha256(each).hexdigest() for each in (unix, unix.replace(b"\n", b"\r\n")))
    return out


def stated(data):
    """Every result line a saved file holds, in the one recognised shape. Two alike are still two."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeError:
        return []
    return STATED.findall(text.replace("\r\n", "\n"))


def count(h, store):
    """How many ordinary files the evidence folder holds, by name only. Stops after 2,000 entries."""
    total, room, stopped = [], [2000], [False]

    def visit(folder, lead, depth):
        for name in h.names(folder):
            if room[0] <= 0:
                stopped[0] = True
                return
            room[0] -= 1
            found = h.kind(folder / name)
            if found == "file":
                total.append(lead + name)
            elif found == "folder" and depth < 5:
                visit(folder / name, lead + name + "/", depth + 1)

    visit(store, "", 0)
    return total, stopped[0]


def grade(h, store, name, result, digest):
    """One proof line against the file it names: a grade, a state and a sentence."""
    what, data = saved(h, store, name)
    if what == "unsafe":
        return "UNKNOWN", "NOT OPENED", ("the name it gives is not a plain name inside the evidence folder, so "
                                         "no file was opened for it.")
    if what == "shut":
        return "UNKNOWN", "NOT OPENED", ("what sits where the evidence folder should be is a link or not an "
                                         "ordinary folder, so nothing in it was opened. Whether the file is "
                                         "there is not known.")
    if what == "missing":
        return "SEEN", "MISSING", ("no file of that name is in the evidence folder beside the project. The log "
                                   "points at proof that is not there.")
    if what == "other":
        return "UNKNOWN", "NOT OPENED", ("what has that name is a link, too large or not an ordinary file, and "
                                         "it was not opened.")
    if digest not in prints(data):
        return "SEEN", "CHANGED", ("the file is there, but its fingerprint is not the one the log recorded. It "
                                   "is not the file the log points at, or it was edited afterwards.")
    said = stated(data)
    if len(said) > 1:
        return "SEEN", "DISAGREES", ("the file is the one recorded, and it holds more than one line that states a "
                                     "result. Read it before repeating any of them.")
    if not said:
        return "UNKNOWN", "NO RESULT", ("the file is the one recorded, and no line in it reads exactly 'Result: ' "
                                        "and then PASS, FAIL or NOT VERIFIED. A result written another way was "
                                        "not looked for. Read it.")
    if said[0] != result:
        return "SEEN", "DISAGREES", ("the file is the one recorded, and it states %s where the log says %s."
                                     % (said[0], result))
    return "SEEN", "UNCHANGED", ("the file is in the evidence folder, its fingerprint is the one recorded, and "
                                 "it states the same result, %s." % result)


def inspect(h, root):
    rows, attention, notes, info = [], [], [LIMITS], {}

    def done(verdict):
        return {"verdict": verdict, "attention": attention, "rows": rows, "notes": notes, "info": info}

    def add(grade_, item, state, text):
        rows.append({"grade": grade_, "item": item, "state": state, "text": text[:1].upper() + text[1:]})

    log = h.text_of(root / "BATCH_LOG.md")
    if log is None:
        add("UNKNOWN", "Work log", "NOT READ", "BATCH_LOG.md " + (
            "is not in this folder" if h.kind(root / "BATCH_LOG.md") == "missing" else
            "is a link, too large, not a file or not plain text, and was not read")
            + ", so no proof line was looked for. This says nothing about whether proof was saved.")
        return done("NO WORK LOG")
    store = root.with_name(root.name + "-evidence")
    there = h.kind(store)
    lines, fenced, found, odd = log.split("\n"), 0, [], []
    for number, line in enumerate(lines, 1):
        if FENCE.match(line):
            fenced = 0 if fenced else number
            continue
        start = None if fenced else START.match(line)
        if start is None:
            continue
        shape = SHAPE.fullmatch(start.group(1))
        (found if shape else odd).append((number,) + (shape.groups() if shape else ()))
    entries = [n for n, line in enumerate(lines, 1) if line.startswith("## ")]
    holding = {max([e for e in entries if e <= item[0]], default=0) for item in found + odd}
    info.update(entries=len(entries), proof_lines=len(found), unrecognised=len(odd),
                evidence_folder=there == "folder")
    left = max(0, len(found) - MOST)
    named = set()
    for number, name, result, digest in found[:MOST]:
        level, state, text = grade(h, store, name, result, digest)
        if state in ("UNCHANGED", "NO RESULT", "DISAGREES", "CHANGED"):
            named.add(name)
        add(level, "Proof at BATCH_LOG.md line %d, recorded as %s" % (number, result), state, text)
        if state in ("MISSING", "CHANGED", "DISAGREES"):
            attention.append("The proof line at BATCH_LOG.md line %d does not hold up: %s. Show the owner "
                             "before relying on that step. Nothing was changed." % (number, state))
    for item in odd[:MOST]:
        add("UNKNOWN", "Line %d of BATCH_LOG.md" % item[0], "NOT RECOGNISED",
            "it starts with Proof: and is not in the shape this tool reads, so nothing was checked for it. "
            "Read it.")
    if left:
        add("UNKNOWN", "More proof lines", "NOT LOOKED AT", "%d proof line(s) after the first %d were not "
            "looked at." % (left, MOST))
    if fenced:
        add("UNKNOWN", "Lines after line %d of BATCH_LOG.md" % fenced, "NOT LOOKED AT", "a block of quoted "
            "text opens there and never closes, so no proof line was looked for after it. Read them.")
    without = len(entries) - len(holding - {0})
    if entries and without:
        add("UNKNOWN", "Entries with no proof line", "NOT LOOKED FOR", "%d of the %d entr%s in BATCH_LOG.md, "
            "each a line that starts with '## '. Proof written another way was not looked for. Read an entry "
            "before saying it has none." % (without, len(entries), "y" if len(entries) == 1 else "ies"))
    elif not entries:
        add("UNKNOWN", "Entries", "NOT RECOGNISED", "no line in BATCH_LOG.md starts with '## ', which is how "
            "an entry is recognised. Work described another way was not counted.")
    if there == "folder":
        files, stopped = count(h, store)
        extra = len([name for name in files if name not in named])
        add("SEEN", "Evidence folder", "COUNTED", "%d ordinary file(s), %d of them named by no proof line that "
            "was matched here.%s No file was opened unless a proof line named it."
            % (len(files), extra, " Counting stopped early." if stopped else ""))
        info.update(files=len(files), unnamed=extra)
    else:
        add("SEEN" if there == "missing" else "UNKNOWN", "Evidence folder", "MISSING" if there == "missing"
            else "NOT OPENED", "there is no folder beside the project named as the project and then -evidence."
            if there == "missing" else "what has that name beside the project is not an ordinary folder, and "
            "it was not opened.")
    if not found and not odd and not fenced:
        notes.append("No proof line was found. That is how every project made before this tool reads, and it "
                     "is not a fault. Earlier proof is described in the entries themselves.")
        return done("NO PROOF LINES")
    states = [row["state"] for row in rows if row["item"].startswith(("Proof at", "Line", "More proof"))]
    settled = bool(found) and all(state == "UNCHANGED" for state in states)
    tally = {word: len([1 for row in rows if row["state"] == "UNCHANGED" and row["item"].endswith(" " + word)])
             for word in ("PASS", "FAIL", "NOT VERIFIED")}
    info["matched"] = tally
    if sum(tally.values()):
        add("RECORDED", "Results on the matched proof lines", "COUNTED", "%d PASS, %d FAIL and %d NOT VERIFIED. "
            "A recorded FAIL or NOT VERIFIED is still that, and a recorded PASS is what the saved file says, "
            "not something this tool checked." % (tally["PASS"], tally["FAIL"], tally["NOT VERIFIED"]))
    return done("SAVED PROOF DOES NOT MATCH THE LOG" if attention else
                "SAVED PROOF MATCHES THE LOG" if settled else "SAVED PROOF NOT SETTLED")


def line(h, root, name):
    """The proof line for one saved file, printed for a person to paste. Nothing is written."""
    what, data = saved(h, root.with_name(root.name + "-evidence"), name)
    if what != "file":
        return None, {"unsafe": "Give a plain name inside the evidence folder, with / between folders.",
                      "missing": "No file of that name is in the evidence folder beside the project.",
                      "shut": "What sits where the evidence folder should be is a link or not an ordinary "
                              "folder, so it was not opened. Nothing was written.",
                      "other": "What has that name is a link, too large or not an ordinary file."}[what]
    said = stated(data)
    if len(said) != 1:
        return None, ("The file must hold one line that reads exactly 'Result: ' and then PASS, FAIL or NOT "
                      "VERIFIED. It holds %s. Nothing was written." % ("none" if not said else "more than one"))
    return "- Proof: %s | %s | sha256:%s" % (name, said[0], hashlib.sha256(data).hexdigest()), None


def main(argv, kit=tools):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    args, name = [a for a in argv if a != "--json"], None
    if "--line" in args:
        spot = args.index("--line")
        if spot + 1 >= len(args):
            print("Give the file's name after --line.")
            return 1
        name = args[spot + 1]
        del args[spot:spot + 2]
    if len(args) > 1 or any(a.startswith("-") for a in args) or (name is not None and "--json" in argv):
        print("Give one folder, or none for the current folder. Add --line and a file's name, or --json.")
        return 1
    h = kit()
    if h is None:
        report = {"verdict": "NOT VERIFIED", "attention": [], "rows": [], "info": {}, "notes": [
            "The health check is not beside this tool, so nothing was read. Use a checked copy of DriftLock."]}
    else:
        try:
            root = (Path(args[0]) if args else Path.cwd()).absolute()
            if not h.plain(root):
                raise h.Unreadable()
            if name is not None:
                text, why = line(h, root, name)
                print(text if text else why)
                if text:
                    print("Paste the line above into this step's entry in BATCH_LOG.md. Nothing was written.")
                return 0 if text else 2
            report = inspect(h, root)
        except (h.Unreadable, OSError, RecursionError):
            report = {"verdict": "NOT VERIFIED", "attention": [], "rows": [], "notes": [h.UNSAFE], "info": {}}
            if name is not None:
                print(h.UNSAFE)
                return 2
    if name is not None:
        print(report["notes"][0])
        return 2
    if "--json" in argv:
        print(json.dumps(report, ensure_ascii=True, indent=2))
    else:
        for text in report["attention"]:
            print("ATTENTION: " + text)
        for row in report["rows"]:
            print("- [" + row["grade"] + "] " + row["item"] + ": " + row["state"] + ". " + row["text"])
        for text in report["notes"]:
            print("- " + text)
        print("DRIFTLOCK EVIDENCE: " + report["verdict"])
    if report["verdict"] not in KINDS:
        return 2
    return 3 if report["attention"] else KINDS[report["verdict"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
