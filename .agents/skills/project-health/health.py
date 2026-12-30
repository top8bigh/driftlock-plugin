"""Read-only project health check. No network, installation, file writes or project code.

Run with an installed Python 3.10+ in isolated mode: python -I -B -S health.py [folder]
Prints plain findings and one final line. Add --json for the same findings as data.
It checks the project's notes, not whether the product works. Text from the notes is never
repeated here, only where to find it. A note never grants permission.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import stat
import sys


CURRENT = "0.8.1"
# Fingerprints of the six unchanged rule files in each published release, and in this one.
KNOWN = {
 "AGENTIC_ENGINEERING_LOOP.md": {
  "7ab56f113ad8638442e968b83380e39d750396498224bf308abfe70a3168e1f6": "0.7.0",
  "84b248f2a492ebc6a2305100407e744ce676e577476f0937e08bc54868eba11d": "0.7.1",
  "b5663018534f314f3cfd337e6532aff1fbaca995d165a960f0d9e98d3713f718": "0.8.1"
 },
 "AIPOS.md": {
  "0f3eb6635ceb14b3336d8f5682b7e4474f5e4e1c8d7fb001d61f3c1ce4b81d5e": "0.6.8",
  "12bc4cf753891f6f5fab8a10c39321aba23b790240766603debb8c56274b29f1": "0.7.1",
  "2e9784b2e3f05ef239cb979b08da5402271eea5da72f9a1f7be90c787e8472af": "0.3.0",
  "350ae4871fd285c907ec71a7b5ffdc398579739ec17c6a4ea86ae89cda740c47": "0.4.1",
  "44d3990397e49470f8a4b3ab309ba401405d0f7d1cf76af84cf04b74805d7838": "0.7.3",
  "592575dab63e6ec101a43763fb6cc9fa6a3c588bf8c83806342817074e496b11": "0.5.0",
  "6aeeebdf10fb1b918b77b1e92496a5e6b71691ee2bee38775ccda435c1738050": "0.2.0",
  "71b75b06767bb95577f3406106a5bde07f00a8fb09adbb32f8ed45e30c4f9446": "0.5.1",
  "76b2d0221877bb47985dca99e95555fdea328948e8cbe459bad2f6153aa8d2cd": "0.4.0",
  "8d88f1493dd4411a3a959c1fb88c5962b50b6e8240fb9be0cbed751901fae3a7": "0.8.1",
  "952e40394e2c3d9d7d327a5591164b3b5b1375059b0af3ec9b8c23b199e4569a": "0.7.0",
  "9f70bbb7f66e5ed7c8529701cf40ca8c37bb46ab7b67646ef11f084102d37bca": "0.6.0",
  "9fbba4b2a670ad2ad81a448f78d99d9cc3fd1b7d3a0f1c32fc1f20b1f851b561": "0.1.0",
  "b687befa6781781f4e0e5b39629f8fa833eab308623fd30be32e61fe81ab5a38": "0.3.1",
  "bbd5c3cff252a9c05b411df61bd253202c43131280de49f8c45a594ffbe25ec8": "0.6.2",
  "be3c4850a4a99b410e4b7e0c6ea1ae4fb4dddd4d8a369650da08e5c5dfbce49e": "0.1.6",
  "c9e404b44212ebb81f68d4f84c9581ed19ae3fb21a074a2369f57b2381a0d282": "0.4.6",
  "cbc2e9b0888c0169523886de3f3d8afcba94050c64302856f97d6192607923d5": "0.6.1",
  "d9745ae0b0faa328ce29b0643c4e9db8d1b1a6629aeccdb87c633d67c849d91e": "0.1.1"
 },
 "PROJECT_OPERATING_FRAMEWORK.md": {
  "839e2dee8e55319246169f5b4262b895a80f6b64dfe15249f7757ee86f2b0a72": "0.8.1",
  "de9667bf561bf1b85ec75aa2bafac66a7e8d927a2853723aa5985db6c3fa41c3": "0.1.1",
  "feefaf86950e446e9e680f0ee347067b76810471ef45c507e77e6d91f89c4773": "0.1.0"
 },
 "REPO_SPINE_STARTER.md": {
  "30dad5055c21821ae8dc6e83647c001654b3f7559fcd1987409b6da03b9876b4": "0.8.1"
 },
 "REVIEWER_BRIEF.md": {
  "7441ea307eecb6e30da2a881a520647c2100995cb8c3f7be08beab4d4e17e89b": "0.1.0",
  "7678dae9dfea499008bbc7a2f0b1f460fe2d77423ca488f1daa035a04409f05f": "0.8.1"
 },
 "START_WITH_AI.md": {
  "079022519e4130171484dbdcc102d43f845a8ddbea89a7c950cb2f0b7ce264f1": "0.1.0",
  "09817860ea131a2e4622fd5ad56088d4f61a96581aef603b0bd09ff7013270f9": "0.3.0",
  "173a163d9e0582d9bdd7551c008a110cd15b77885f77ac81abf6e078b39551d1": "0.3.0",
  "439ee3f011f2a24fcb86da42613873734a209272f38e440deadffbeaedef7086": "0.8.1",
  "53af680a7e47028b38fbe977b0d533e5a325c0674e0d73a94cd59492998dde6c": "0.1.1",
  "655d4d0ac6a9a6a7b2542f0fd979f224f738a2c6d445ff9ba5b920e71805f0af": "0.2.0",
  "846fdf7e455d791c2dbc9e11aab61229d9075b512e1df8c8cdb368d0f569bbca": "0.1.1",
  "888f5763f5a9b3f3bb8460844c99be547b5489847539956a619733ed7da4b4ce": "0.2.0",
  "8ce87fd45de9ccf6e62e8095bc9fe1b4fc3077c40b84f78d527ad428d71bf0ff": "0.1.5",
  "a4953e3597abece5957bd0b17e8a7a009b0f9ecfaf1fb8dcd51f3cde5a4f0cc2": "0.5.1",
  "a79db3ad6e598092e4b1055a5578c6e364bb9936b2d0aee6c80d9a6921f1372a": "0.1.3",
  "ab6d26d2c3e6db71a7ebd59e3da508f80713e11138778cb9774b1b718ed37167": "0.1.2",
  "c1ad0359298ea283a3ecd15036360bd35d81952c57e32d5426f37dad07cd6740": "0.4.6",
  "c4aa4f03e3171d5aafa8a020e80f9778acb8eb1ce95de9ec28e943c48d294a8b": "0.8.0",
  "d7fa7adc3fec90330cf3d2eb24800ca328b76c2cfe866335d6617844c674d819": "0.4.6",
  "e3b86697e8de40203181e8ab9db5e27acc0aab96c75e3cbc38312c68ec2e75dc": "0.1.4",
  "fa2680b3736fb22962cf6959286b8610ccac02d613fce2619b837c3a41d34a4c": "0.5.1"
 }
}
CORE = ("AGENTS.md", "CLAUDE.md", "SOUL.md", "ROADMAP.md", "DECISIONS.md",
        "OPEN_QUESTIONS.md", "BATCH_LOG.md", "REVIEW_NOTES.md")
FIXED = ("AIPOS.md", "PROJECT_OPERATING_FRAMEWORK.md", "AGENTIC_ENGINEERING_LOOP.md",
         "REVIEWER_BRIEF.md", "REPO_SPINE_STARTER.md", "START_WITH_AI.md")
LIMIT = 2_000_000
# Any space within a line: the ordinary ones, a tab, and the non-breaking, thin and wide ones.
SPACE = "[ \\t\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]"
WORDS = "(?:FAILED|FAIL|NOT" + SPACE + "+VERIFIED|HOLD|BLOCKED)"
# A status word stands alone when no plain letter, digit or underscore touches it.
RIGHT = r"(?![A-Za-z0-9_])"
LEFT = r"(?<![A-Za-z0-9_])"
SIGNAL = re.compile(LEFT + WORDS + RIGHT)
# Emphasis and code marks become a space, so they can never join a status to the next word.
# Underscores count as a mark only when the whole run sits at the edge of a word, never inside a name.
MARKS = re.compile(r"[*`~]+|(?<![A-Za-z0-9_])_+|_+(?![A-Za-z0-9_])")
# After a result label the word counts in any letter case. Without one, only capitals count. NOT
# may end one line with VERIFIED starting the next. No wording ever sets a result word aside: the
# tool points at the line and whoever reads it decides what it means.
LABEL = r"(?i)(?<![A-Za-z])(?:result|verdict|status)" + SPACE + "*[:\uff1a]" + SPACE + "*"
LABELLED = re.compile(LABEL + "(failed|fail|not" + SPACE + "+verified|hold|blocked)" + RIGHT)
SPLIT = re.compile(LABEL + "not" + SPACE + "*$")
VERIFIED = re.compile("(?i)^" + SPACE + "*verified" + RIGHT)
CUT = re.compile(LEFT + "NOT" + SPACE + "*$")
NEXT = re.compile("^" + SPACE + "*VERIFIED" + RIGHT)
LABELS = ("Goal", "Owner decisions", "Completed earlier", "Latest step", "In progress", "What changed",
          "Checks and results", "Evidence", "Failed or unresolved", "Holds and refusals",
          "Not verified", "Next step", "Next step approved")
# Left out of a fingerprint list: dependencies, build output and anything that looks private.
SKIP = {"node_modules", "__pycache__", "venv", "env", "dist", "build", "target", "vendor"}
PRIVATE = re.compile(r"(?i)secret|passw|credential|token|^id_[rd]sa|\.(?:pem|key|p12|pfx|db|sqlite\d?|"
                     r"log|bak|tmp)$")
CROWDED = ("The folder holds more than 1,500 ordinary files, which is more than this check compares. "
           "Nothing was changed.")
# Set by --no-names: file names are counted, never shown.
SHOW = [True]
UNSAFE = ("The folder could not be read safely. It is missing, or it or a folder above it is a link, "
          "a synced placeholder or a network location. Nothing was changed.")


class Unreadable(Exception):
    pass


class TooMany(Unreadable):
    pass


def kind(path):
    """missing, file, folder or other. Links, reparse points and multiply linked files are other."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return "missing"
    except OSError as error:
        raise Unreadable() from error
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        return "other"
    if stat.S_ISREG(info.st_mode):
        return "file" if info.st_size <= LIMIT and info.st_nlink == 1 else "other"
    return "folder" if stat.S_ISDIR(info.st_mode) else "other"


def plain(root):
    """True when the folder and every folder above it is an ordinary local folder."""
    if str(root).startswith(("\\\\", "//")) or ".." in root.parts:
        return False
    # From the top down, so nothing is looked at through a linked folder above it.
    return all(kind(part) == "folder" for part in (*reversed(root.parents), root))


def text_of(path):
    if kind(path) != "file":
        return None
    try:
        data = path.read_bytes()
    except OSError as error:
        raise Unreadable() from error
    try:
        # Only plain UTF-8 is read. A note in a two-byte encoding, marked or not, and anything
        # holding a zero byte or another control character, is not text this check can vouch for.
        text = data.decode("utf-8-sig")
    except UnicodeError:
        return None
    if re.search(r"[\x00-\x08\x0b\x0e-\x1f]", text):
        return None
    return text.replace("\r\n", "\n")


def names(folder):
    try:
        return sorted(item.name for item in folder.iterdir())
    except OSError as error:
        raise Unreadable() from error


def line_of(text, position):
    return text.count("\n", 0, position) + 1


def listed(items):
    """Names read from the folder itself, never from the notes, limited to ordinary-looking ones."""
    if not SHOW[0]:
        return "%d file(s), names left out" % len(items)
    safe = [p for p in items if re.fullmatch(r"[\w./ -]{1,120}", p) and not PRIVATE.search(p)][:8]
    more = len(items) - len(safe)
    return ", ".join(safe + (["%d more" % more] if more else []))


def forms(data):
    """A file's fingerprint as it is and, for plain text only, as it would be with the other kind
    of line ending. A copy fetched on another device often differs in nothing else. Anything
    that is not plainly text is compared byte for byte."""
    out = {hashlib.sha256(data).hexdigest()[:12]}
    try:
        text = data.decode("utf-8")
    except UnicodeError:
        return out
    unix = data.replace(b"\r\n", b"\n")
    # A carriage return on its own, or beside a line ending, is not a line ending and is kept.
    if b"\r" not in unix and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text):
        out.update(hashlib.sha256(each).hexdigest()[:12] for each in (unix, unix.replace(b"\n", b"\r\n")))
    return out


def walk(root, every=False):
    """Fingerprints of ordinary project files, and how many entries were left out. With every,
    each file gives all the fingerprints that count as the same text."""
    found, left = {}, 0
    def visit(folder, depth):
        nonlocal left
        for name in names(folder):
            path = folder / name
            state = kind(path)
            if (name.startswith(".") or state == "other" or PRIVATE.search(name)
                    or not name.isprintable() or (depth == 0 and name == "BATCH_LOG.md")):
                left += 1
            elif state == "folder":
                if name.casefold() in SKIP or depth >= 6:
                    left += 1
                else:
                    visit(path, depth + 1)
            elif state == "file":
                if len(found) >= 1500:
                    raise TooMany()
                try:
                    data = path.read_bytes()
                except OSError as error:
                    raise Unreadable() from error
                found[path.relative_to(root).as_posix()] = (forms(data) if every
                                                            else hashlib.sha256(data).hexdigest()[:12])
    visit(root, 0)
    return found, left


def unmarked(line):
    """The line as read for classifying. Line numbers and what is printed come from the original."""
    return MARKS.sub(" ", line)


def status(line, after=""):
    """The result words on a line, each once, in order. A labelled word is the one reported."""
    text = unmarked(re.sub(r"^[ \t]*[-*][ \t]+", "", line))
    follows = unmarked(after)
    found = [" ".join(word.upper().split()) for word in LABELLED.findall(text)]
    if SPLIT.search(text) and VERIFIED.match(follows):
        found.append("NOT VERIFIED")
    if not found:
        # Both readings are tried, so setting marks aside can add a word and never remove one.
        found = [" ".join(word.split()) for word in SIGNAL.findall(text) or SIGNAL.findall(line)]
        if CUT.search(text) and NEXT.match(follows):
            found.append("NOT VERIFIED")
    return sorted(set(found), key=found.index)


def fingerprints(log):
    """The file list under the last checkpoint in a work log, or nothing."""
    marks = list(re.finditer(r"^## .*Checkpoint[ \t]*$", log, re.M))
    if not marks:
        return {}
    rest = log[marks[-1].end():]
    stop = re.search(r"^## ", rest, re.M)
    return {p.strip(): h for h, p in re.findall(r"^- ([0-9a-f]{12}) (.+)$", rest[:stop.start()] if stop else rest, re.M)}


def compare(first, second):
    """Two folders of one project, read only: how their work logs relate, and what differs."""
    here = "Nothing was changed."
    if first == second or first in second.parents or second in first.parents:
        return {"verdict": "NOT VERIFIED", "attention": [], "info": {}, "notes": [
            "Give two separate folders. One of these is the other, or sits inside it. " + here]}
    logs = [text_of(folder / "BATCH_LOG.md") for folder in (first, second)]
    if None in logs or any(kind(folder / "AGENTS.md") != "file" for folder in (first, second)):
        return {"verdict": "NOT A DRIFTLOCK PROJECT", "attention": [], "info": {}, "notes": [
            "One of the folders has no readable DriftLock project notes. " + here]}
    walked = [walk(folder, True) for folder in (first, second)]
    files = [found for found, left in walked]
    same = [p for p in files[0] if p in files[1] and files[0][p] & files[1][p]]
    differ = sorted(p for p in files[0] if p in files[1] and not files[0][p] & files[1][p])
    only = [sorted(p for p in files[one] if p not in files[1 - one]) for one in (0, 1)]
    lines = [[line.rstrip() for line in log.strip().splitlines()] for log in logs]
    alike = not differ and not only[0] and not only[1]
    names = ("first", "second")
    notes, attention = [], []
    older = None
    if lines[0] == lines[1]:
        order = "same" if alike else "unknown"
        if not alike:
            attention.append("The two work logs are the same but the files are not. Something changed in one "
                             "folder with no entry in its log, and which one cannot be told from here. Ask "
                             "the owner before working in either.")
    elif not lines[0] or not lines[1]:
        order = "unknown"
        attention.append("One work log is empty, so the logs cannot show how the two folders relate or "
                         "that they are one project. Ask the owner which folder holds the work.")
    elif lines[1][:len(lines[0])] == lines[0]:
        older, order = 0, "second_later"
    elif lines[0][:len(lines[1])] == lines[1]:
        older, order = 1, "first_later"
    else:
        order = "unknown"
        attention.append("Each work log has entries the other lacks. Both folders have moved on "
                         "separately, or they are not the same project. Stop and show the owner what "
                         "differs. Do not merge them or choose one yourself.")
    if older is not None and not alike and not re.search(r"^## .*Checkpoint[ \t]*$", logs[older], re.M):
        # A new project's log is the same starter text everywhere, so it proves no shared history.
        older, order = None, "unknown"
        attention.append("The shorter work log holds no checkpoint, and the files differ. Text that short "
                         "can be the same in two different projects, so the logs do not show that these "
                         "folders are one project or which came first. Ask the owner.")
    info = {"order": order, "same": len(same), "different": len(differ), "only_first": len(only[0]),
            "only_second": len(only[1]), "left_out_first": walked[0][1], "left_out_second": walked[1][1],
            "unsaved_in_older": None, "missing_in_newer": None}
    notes.append("%d compared file(s) match. A text file that differs only in its line endings counts as "
                 "a match. Not compared: hidden, private-looking, linked, oversized, deeply nested and "
                 "dependency files and the work log itself. %d such entr(ies) were left out in the first "
                 "folder and %d in the second, so a difference there would not show."
                 % (len(same), walked[0][1], walked[1][1]))
    for label, items in (("Different in the two folders", differ), ("Only in the first folder", only[0]),
                         ("Only in the second folder", only[1])):
        if items:
            notes.append(label + ": " + listed(items) + ".")
    if order == "same":
        notes.append("The two work logs are the same and every compared file matches.")
    if older is not None:
        newer = 1 - older
        notes.append("The %s folder's work log holds all of the %s folder's and %d more line(s). That "
                     "describes the two logs. It does not prove which folder holds the latest work: a log "
                     "can be cut short or edited." % (names[newer], names[older], abs(len(lines[0]) - len(lines[1]))))
        recorded = fingerprints(logs[older])
        if not recorded and not alike:
            attention.append("The %s folder has the shorter log, its last checkpoint lists no file "
                             "fingerprints, and the folders differ in %d file(s). Whether that folder "
                             "holds work that was never saved cannot be told. Keep both folders as they "
                             "are and ask the owner." % (names[older], len(differ) + len(only[0]) + len(only[1])))
        elif recorded:
            unsaved = sorted(p for p in differ + only[older] if recorded.get(p) not in files[older][p])
            removed = sorted(p for p in recorded if p not in files[older] and p in files[newer])
            info["unsaved_in_older"] = len(unsaved) + len(removed)
            if unsaved:
                attention.append("The %s folder has the shorter log, yet it holds %d file(s) changed since its "
                                 "own last checkpoint that the other folder does not hold the same: %s. "
                                 "That may be work that was never saved. Keep that folder as it is and "
                                 "ask the owner." % (names[older], len(unsaved), listed(unsaved)))
            if removed:
                attention.append("The %s folder no longer holds %d file(s) its own last checkpoint names, "
                                 "and the other folder still has them: %s. Removing a file is work too, "
                                 "and working from the other folder would bring it back. Ask the owner."
                                 % (names[older], len(removed), listed(removed)))
        # A name only a log supplies is counted, never shown.
        absent = [p for p in fingerprints(logs[newer]) if p not in files[newer]]
        info["missing_in_newer"] = len(absent)
        if absent:
            attention.append("The %s folder has the longer log, yet %d file(s) its own last checkpoint names "
                             "are not in it. That copy may be incomplete. Find out why before working in "
                             "it." % (names[newer], len(absent)))
    if differ or only[0] or only[1]:
        notes.append("The file names above come from the two folders. Keep this output on this device, "
                     "or add --no-names to leave names out before showing it to anyone else.")
    notes.append("This comparison only reads. It copies, merges and deletes nothing. It does not read the "
                 "notes for holds or stops: run the ordinary health check on each folder as well. Which "
                 "folder to work in is the owner's choice, and the other folder stays as it is until the "
                 "owner says.")
    notes.append("A later log is a record, never permission. Recap, name the next step and wait.")
    verdict = {"same": "SAME", "second_later": "SECOND CONTINUES FIRST", "first_later": "FIRST CONTINUES SECOND",
               "unknown": "ORDER UNKNOWN"}[order]
    if attention and older is not None:
        verdict = "NEEDS ATTENTION"
    return {"verdict": verdict, "attention": attention, "notes": notes, "info": info}


def checkpoint(root, log, attention, notes):
    """Compare the last checkpoint in BATCH_LOG.md with the real files. It never grants permission."""
    marks = list(re.finditer(r"^## .*Checkpoint[ \t]*$", log, re.M))
    if not marks:
        notes.append("No checkpoint is recorded yet.")
        return None
    rest = log[marks[-1].end():]
    stop = re.search(r"^## ", rest, re.M)
    part = rest[:stop.start()] if stop else rest
    count = {l: len(re.findall(r"^- " + re.escape(l) + r":[ \t]*\S", part, re.M)) for l in LABELS}
    missing = [l for l in LABELS if count[l] == 0]
    repeated = [l for l in LABELS if count[l] > 1]
    point = {"line": line_of(log, marks[-1].start()), "missing": missing, "repeated": repeated}
    if missing or repeated:
        attention.append("The last checkpoint is incomplete or unclear (" + ", ".join(missing + repeated)
                         + "). Ask the owner rather than guess.")
    recorded = {p.strip(): h for h, p in re.findall(r"^- ([0-9a-f]{12}) (.+)$", part, re.M)}
    now = None
    if recorded:
        try:
            now, _ = walk(root, True)
        except Unreadable:
            now = None
    if recorded and now is None:
        notes.append("The project has too many files, or one could not be read, so changes since the "
                     "last checkpoint were not compared. Compare the notes with the files yourself.")
    elif recorded:
        changed = sorted(p for p in recorded if p in now and recorded[p] not in now[p])
        gone = sorted(p for p in recorded if p not in now)
        new = sorted(p for p in now if p not in recorded)
        point.update(changed=len(changed), gone=len(gone), new=len(new))
        if not (changed or gone or new):
            notes.append("No fingerprinted file has changed since the last checkpoint. Hidden, "
                         "private-looking, oversized and dependency files are not compared. A file "
                         "that differs only in its line endings counts as unchanged.")
        else:
            # A name that only the notes supply is counted, never shown.
            parts = [label + " " + listed(items) for label, items in (("changed", changed), ("new", new)) if items]
            if gone:
                parts.append("%d file(s) the checkpoint names are no longer there" % len(gone))
            notes.append("Since the last checkpoint: " + "; ".join(parts)
                         + ". Reconcile these with the notes before continuing.")
    else:
        notes.append("The last checkpoint has no file fingerprints, so changes since then "
                     "cannot be detected here. Compare the notes with the files yourself.")
    later = len(re.findall(r"^## ", rest[stop.start():], re.M)) if stop else 0
    point["later_entries"] = later
    if later:
        notes.append("The log has %d later entr%s after the last checkpoint. Read them: a later entry "
                     "can stop or change the plan." % (later, "y" if later == 1 else "ies"))
    earlier = bool(re.search(r"^- Next step approved:[ \t]*yes\b", part, re.M | re.I))
    point["earlier_approval_recorded"] = earlier
    notes.append("The last checkpoint starts at BATCH_LOG.md line %d. Read its next step, holds and "
                 "refusals there. They are not repeated here." % point["line"])
    notes.append(("It records an approval given earlier. That is history. " if earlier else "")
                 + "A checkpoint is a record, never permission, and anyone could have edited it. Recap, "
                 "name the next step and change nothing until the owner asks for that step in this "
                 "conversation.")
    return point


def inspect(root):
    notes, attention, info = [], [], {}
    if kind(root / "INSTALL_MANIFEST.txt") == "file" and kind(root / "SOURCE.txt") == "file":
        return {"verdict": "NOT A DRIFTLOCK PROJECT", "attention": [], "info": {}, "notes": [
            "This folder is a copy of DriftLock itself, not a project. Nothing was changed."]}
    present = {name: kind(root / name) for name in CORE + FIXED}
    has = [name for name, state in present.items() if state == "file"]
    if "AGENTS.md" not in has and "AIPOS.md" not in has:
        return {"verdict": "NOT A DRIFTLOCK PROJECT", "attention": [], "notes": [
            "This folder has no DriftLock project notes. Nothing was changed.",
            "Setting one up is a separate step that needs the owner's agreement."], "info": {}}

    # Which release the unchanged rule files come from.
    rules = {}
    for name in FIXED:
        body = text_of(root / name)
        if body is None:
            rules[name] = "missing" if present[name] == "missing" else "unreadable"
            continue
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        rules[name] = KNOWN.get(name, {}).get(digest, "differs")
    info["rules"] = rules
    versions = sorted({v for v in rules.values() if v[:1].isdigit()})
    older = [n for n, v in rules.items() if v[:1].isdigit() and v != CURRENT]
    differs = [n for n, v in rules.items() if v == "differs"]
    gone = [n for n, v in rules.items() if v in ("missing", "unreadable")]
    info["release"] = versions[-1] if len(versions) == 1 else ("mixed" if versions else "unknown")
    if not older and not differs and not gone:
        notes.append("Its rule pages match DriftLock " + CURRENT + ".")
    if older:
        notes.append("Earlier rules: " + ", ".join(older) + " match the pages DriftLock shipped up to "
                     + ", ".join(v for v in versions if v != CURRENT) + ". They still work and nothing "
                     "needs updating. Which release made the project is not known from this. Show the "
                     "owner what would change before updating anything.")
    if differs:
        notes.append("Different from every known release: " + ", ".join(differs) + ". Whether that is "
                     "deliberate or damage is unknown. Leave it as it is and ask the owner before "
                     "replacing it.")
    if gone:
        attention.append("Missing or unreadable rule pages: " + ", ".join(gone) + ".")

    # The project's own notes.
    lost = [n for n in CORE if present[n] != "file"]
    absent = [n for n in lost if present[n] == "missing"]
    odd = [n for n in CORE + FIXED if present[n] not in ("file", "missing")]
    if absent:
        attention.append("Missing project notes: " + ", ".join(absent) + ".")
    if odd:
        attention.append("Not read, because each is a link, has a second name elsewhere, is too large "
                         "or is not a file: " + ", ".join(odd) + ".")
    # A note that cannot be read is never taken as holding no hold, failure or restriction.
    unread = [n for n in CORE if present[n] == "file" and text_of(root / n) is None]
    blank = [n for n in CORE if present[n] == "file" and n not in unread and not (text_of(root / n) or "").strip()]
    info["unreadable"], info["empty"] = unread, blank
    if unread:
        attention.append("Could not be read as text: " + ", ".join(unread) + ". Any hold, failure or "
                         "restriction recorded there is unknown. A note saved in another encoding "
                         "needs saving as plain UTF-8 text.")
    if blank:
        attention.append("Empty project notes: " + ", ".join(blank) + ".")
    slots = [n for n in CORE if re.search(r"\{\{[A-Z_]+}}", text_of(root / n) or "")]
    if slots:
        attention.append("Unfinished notes with blank slots: " + ", ".join(slots) + ".")
    decisions = text_of(root / "DECISIONS.md") or ""
    blocks = re.findall(r"^```driftlock-roles\n(.*?)^```", decisions, re.M | re.S)
    if "DECISIONS.md" in has:
        try:
            roles = json.loads(blocks[0]) if len(blocks) == 1 else None
        except ValueError:
            roles = None
        if type(roles) is not dict or not {"builder", "reviewer", "sharing"} <= roles.keys():
            attention.append("The roles record in DECISIONS.md is missing, repeated or unreadable, "
                             "so who builds and who reviews is unclear. Ask the owner.")
        else:
            info["sharing"] = "off" if roles.get("sharing") == "off" else "not off"
            info["reviewer"] = "assigned" if roles.get("reviewer") else "none"
            notes.append(("Sharing with other providers is off" if info["sharing"] == "off" else
                          "Sharing with other providers is not recorded as off, so read the roles record "
                          "in DECISIONS.md,") + " and "
                         + ("a reviewer is assigned." if roles.get("reviewer") else "no reviewer is assigned."))
    offers = [number for number, line in enumerate(decisions.splitlines(), 1)
              if re.match(r"\s*(?:[-*]\s*)?`?(?:Save online|Offer):", line)]
    info["offers"] = offers
    if offers:
        notes.append("DECISIONS.md records %d offer(s) already made, on line(s) %s. Read them there. Do "
                     "not make those offers again unless the owner asks."
                     % (len(offers), ", ".join(str(n) for n in offers[-6:])))

    # Rules and checks the project already has. These stay as they are.
    top = names(root)
    own = [n for n in (".git", ".aipos", ".github") if n in top and kind(root / n) in ("folder", "file")]
    info["own_rules"] = own
    if ".aipos" in own or ".github" in own:
        notes.append("This project has its own protected workflow (" + ", ".join(own) + "). Follow it. "
                     "A health check changes none of it and adds nothing.")
    elif ".git" in own:
        notes.append("This is a Git repository. Its history, branches and settings are left alone.")
    checks = []
    for base in (".driftlock", ".claude/skills"):
        folder = root / base
        if kind(root / base.split("/")[0]) == "folder" and kind(folder) == "folder":
            checks += [base + "/" + n for n in names(folder) if n.startswith("verify-")
                       and kind(folder / n) == "folder" and kind(folder / n / "SKILL.md") == "file"]
    info["checks"] = checks
    notes.append("Reusable checks found: " + listed(checks) + "." if checks else
                 "No reusable check of its own. The standard proof procedure applies.")

    # A second setup would duplicate this one.
    nested = [n for n in top if kind(root / n) == "folder" and not n.startswith(".")
              and kind(root / n / "AGENTS.md") == "file" and kind(root / n / "AIPOS.md") == "file"]
    info["nested"] = nested
    if nested:
        attention.append("A second set of project notes sits inside this one, in: " + listed(nested)
                         + ". Ask the owner which is the real project before working.")
    notes.append("This project is already set up. Do not run setup here again: it would create a duplicate.")

    # Result words. Only the word and its line number are reported, never the text. The last three
    # lines that carry one are listed with every word on them, and earlier lines are counted.
    signals = {}
    earlier = {}
    for name in ("BATCH_LOG.md", "REVIEW_NOTES.md", "DECISIONS.md", "OPEN_QUESTIONS.md"):
        hits = []
        lines = (text_of(root / name) or "").splitlines()
        for index, line in enumerate(lines):
            words = status(line, lines[index + 1] if index + 1 < len(lines) else "")
            if words:
                hits.append((index + 1, words))
        if hits:
            signals[name] = [[number, word] for number, words in hits[-3:] for word in words]
            earlier[name] = max(0, len(hits) - 3)
    info["signals"] = signals
    info["signals_earlier"] = earlier
    # Kept for anything that reads the older output. No line is set aside as advice any more.
    info["lesson_mentions"] = 0
    for name, hits in signals.items():
        attention.append("Result words in " + name + ": "
                         + ", ".join("%s on line %d" % (word, number) for number, word in hits) + ". "
                         + ("%d earlier line(s) in that file carry result words too and are not listed. "
                            % earlier[name] if earlier[name] else "")
                         + "They may describe an outstanding problem, an earlier result or an example. "
                         "Read those lines in the file before continuing. Their text is not repeated here.")
    log = text_of(root / "BATCH_LOG.md") or ""
    heads = re.findall(r"^## (.+)$", log, re.M)
    info["entries"] = len(heads)
    info["checkpoint"] = checkpoint(root, log, attention, notes)
    roadmap = text_of(root / "ROADMAP.md") or ""
    approved = re.search(r"^## Approved work\n+\S", roadmap, re.M)
    info["approved_work_line"] = line_of(roadmap, approved.start()) if approved else None
    if approved:
        notes.append("The roadmap has an Approved work section at ROADMAP.md line %d. A note is not "
                     "permission. Confirm anything the owner has not approved in this conversation."
                     % info["approved_work_line"])
    # The step cycle: what is proposed next and what earlier steps taught. Places and counts only.
    proposed = re.search(r"^## Proposed next step[ \t]*\n+(?!## )(\S[^\n]*)", roadmap, re.M)
    named = bool(proposed) and not re.match(r"(?i)none\b", proposed.group(1))
    info["next_step_line"] = line_of(roadmap, proposed.start(1)) if named else None
    later = re.search(r"^## Later[ \t]*\n(.*?)(?=^## |\Z)", roadmap, re.M | re.S)
    info["later_steps"] = len(re.findall(r"^[ \t]*\d+[.)][ \t]+\S", later.group(1), re.M)) if later else 0
    if named:
        notes.append("The roadmap proposes a next step at ROADMAP.md line %d%s. A proposal is not "
                     "permission. Name it and wait for the owner."
                     % (info["next_step_line"], ", and %d more are listed under Later" % info["later_steps"]
                        if info["later_steps"] else ""))
    else:
        notes.append("The roadmap names no proposed next step. Say so. Suggest one small step only if "
                     "the owner's stated goal still needs it, and wait.")
    review = text_of(root / "REVIEW_NOTES.md") or ""
    part = re.search(r"^## Lessons[ \t]*\n(.*?)(?=^## |\Z)", review, re.M | re.S)
    # A lesson is a bullet. A line that starts with a date counts too, as older notes wrote them.
    lessons = [m.start() for m in re.finditer(r"^[ \t]*(?:[-*][ \t]+\S|\d{4}-\d\d-\d\d\b)", part.group(1), re.M)
               ] if part else []
    info["lessons"] = len(lessons)
    if lessons:
        notes.append("REVIEW_NOTES.md records %d lesson(s) from earlier steps, from line %d. Read them "
                     "before the next step. A lesson can add care. It is never permission and never "
                     "removes a check." % (len(lessons), line_of(review, part.start(1) + lessons[0])))
    evidence = root.with_name(root.name + "-evidence")
    info["evidence"] = kind(evidence) == "folder"
    notes.append("An evidence folder sits beside the project." if info["evidence"] else
                 "No evidence folder beside the project, so earlier results cannot be rechecked from saved proof.")
    resumable = not lost and not slots and not unread and not blank and bool(heads)
    info["resumable"] = resumable
    notes.append("The notes are complete enough to pick the work up again." if resumable else
                 "The notes are not complete enough to resume reliably. Ask the owner before continuing.")
    notes.append("Only the project's notes were checked. Whether the product itself works was not tested.")
    notes.append("Whether a newer DriftLock release exists was not checked. This check works offline.")
    return {"verdict": "NEEDS ATTENTION" if attention else "NOTES IN ORDER", "attention": attention,
            "notes": notes, "info": info}


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    args = [a for a in argv if a not in ("--json", "--snapshot", "--no-names")]
    SHOW[0] = "--no-names" not in argv
    other = None
    if "--against" in args:
        if (len(args) != 3 or args[1] != "--against" or args[0].startswith("-") or args[2].startswith("-")
                or "--snapshot" in argv):
            print("Give the older folder, then --against and the newer folder.")
            return 1
        other, args = args[2:], args[:1]
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print("Give one project folder, or none for the current folder.")
        return 1
    try:
        root = Path(args[0]) if args else Path.cwd()
        root = root.absolute()
        if not plain(root):
            raise Unreadable()
        if other:
            second = Path(other[0]).absolute()
            if not plain(second):
                raise Unreadable()
        if "--snapshot" in argv:
            files, left = walk(root)
            print("Files at this point:")
            print()
            for path, digest in sorted(files.items()):
                print("- " + digest + " " + path)
            print("\n" + str(left) + " entries were left out: hidden, private-looking, linked, "
                  "oversized or dependency files.")
            print("DRIFTLOCK SNAPSHOT: " + str(len(files)) + " files")
            return 0
        report = compare(root, second) if other else inspect(root)
    except TooMany:
        report = {"verdict": "NOT VERIFIED", "attention": [], "info": {}, "notes": [CROWDED]}
    except (Unreadable, OSError, RecursionError):
        report = {"verdict": "NOT VERIFIED", "attention": [], "info": {}, "notes": [UNSAFE]}
    if "--json" in argv:
        print(json.dumps(report, ensure_ascii=True, indent=2))
    else:
        for line in report["attention"]:
            print("ATTENTION: " + line)
        for line in report["notes"]:
            print("- " + line)
        print("DRIFTLOCK " + ("COMPARE: " if other else "HEALTH: ") + report["verdict"])
    if other and report["attention"]:
        return 3
    return {"NOTES IN ORDER": 0, "NEEDS ATTENTION": 3, "NOT A DRIFTLOCK PROJECT": 4, "SAME": 0,
            "SECOND CONTINUES FIRST": 0, "FIRST CONTINUES SECOND": 0, "ORDER UNKNOWN": 3}.get(report["verdict"], 2)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
