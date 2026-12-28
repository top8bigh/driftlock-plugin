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


CURRENT = "0.4.5"
# Fingerprints of the six unchanged rule files in each published release, and in this one.
KNOWN = {
 "AGENTIC_ENGINEERING_LOOP.md": {
  "7ab56f113ad8638442e968b83380e39d750396498224bf308abfe70a3168e1f6": "0.4.5"
 },
 "AIPOS.md": {
  "2e9784b2e3f05ef239cb979b08da5402271eea5da72f9a1f7be90c787e8472af": "0.3.0",
  "350ae4871fd285c907ec71a7b5ffdc398579739ec17c6a4ea86ae89cda740c47": "0.4.1",
  "6aeeebdf10fb1b918b77b1e92496a5e6b71691ee2bee38775ccda435c1738050": "0.2.0",
  "76b2d0221877bb47985dca99e95555fdea328948e8cbe459bad2f6153aa8d2cd": "0.4.0",
  "9fbba4b2a670ad2ad81a448f78d99d9cc3fd1b7d3a0f1c32fc1f20b1f851b561": "0.1.0",
  "b687befa6781781f4e0e5b39629f8fa833eab308623fd30be32e61fe81ab5a38": "0.3.1",
  "be3c4850a4a99b410e4b7e0c6ea1ae4fb4dddd4d8a369650da08e5c5dfbce49e": "0.1.6",
  "c9e404b44212ebb81f68d4f84c9581ed19ae3fb21a074a2369f57b2381a0d282": "0.4.5",
  "d9745ae0b0faa328ce29b0643c4e9db8d1b1a6629aeccdb87c633d67c849d91e": "0.1.1"
 },
 "PROJECT_OPERATING_FRAMEWORK.md": {
  "839e2dee8e55319246169f5b4262b895a80f6b64dfe15249f7757ee86f2b0a72": "0.4.5",
  "de9667bf561bf1b85ec75aa2bafac66a7e8d927a2853723aa5985db6c3fa41c3": "0.1.1",
  "feefaf86950e446e9e680f0ee347067b76810471ef45c507e77e6d91f89c4773": "0.1.0"
 },
 "REPO_SPINE_STARTER.md": {
  "30dad5055c21821ae8dc6e83647c001654b3f7559fcd1987409b6da03b9876b4": "0.4.5"
 },
 "REVIEWER_BRIEF.md": {
  "7441ea307eecb6e30da2a881a520647c2100995cb8c3f7be08beab4d4e17e89b": "0.1.0",
  "7678dae9dfea499008bbc7a2f0b1f460fe2d77423ca488f1daa035a04409f05f": "0.4.5"
 },
 "START_WITH_AI.md": {
  "079022519e4130171484dbdcc102d43f845a8ddbea89a7c950cb2f0b7ce264f1": "0.1.0",
  "09817860ea131a2e4622fd5ad56088d4f61a96581aef603b0bd09ff7013270f9": "0.3.0",
  "173a163d9e0582d9bdd7551c008a110cd15b77885f77ac81abf6e078b39551d1": "0.3.0",
  "53af680a7e47028b38fbe977b0d533e5a325c0674e0d73a94cd59492998dde6c": "0.1.1",
  "655d4d0ac6a9a6a7b2542f0fd979f224f738a2c6d445ff9ba5b920e71805f0af": "0.2.0",
  "846fdf7e455d791c2dbc9e11aab61229d9075b512e1df8c8cdb368d0f569bbca": "0.1.1",
  "888f5763f5a9b3f3bb8460844c99be547b5489847539956a619733ed7da4b4ce": "0.2.0",
  "8ce87fd45de9ccf6e62e8095bc9fe1b4fc3077c40b84f78d527ad428d71bf0ff": "0.1.5",
  "a79db3ad6e598092e4b1055a5578c6e364bb9936b2d0aee6c80d9a6921f1372a": "0.1.3",
  "ab6d26d2c3e6db71a7ebd59e3da508f80713e11138778cb9774b1b718ed37167": "0.1.2",
  "c1ad0359298ea283a3ecd15036360bd35d81952c57e32d5426f37dad07cd6740": "0.4.5",
  "d7fa7adc3fec90330cf3d2eb24800ca328b76c2cfe866335d6617844c674d819": "0.4.2",
  "e3b86697e8de40203181e8ab9db5e27acc0aab96c75e3cbc38312c68ec2e75dc": "0.1.4"
 }
}
CORE = ("AGENTS.md", "CLAUDE.md", "SOUL.md", "ROADMAP.md", "DECISIONS.md",
        "OPEN_QUESTIONS.md", "BATCH_LOG.md", "REVIEW_NOTES.md")
FIXED = ("AIPOS.md", "PROJECT_OPERATING_FRAMEWORK.md", "AGENTIC_ENGINEERING_LOOP.md",
         "REVIEWER_BRIEF.md", "REPO_SPINE_STARTER.md", "START_WITH_AI.md")
LIMIT = 2_000_000
WORDS = r"(?:FAILED|FAIL|NOT[ \t\u00a0]+VERIFIED|HOLD|BLOCKED)"
# A status word stands alone when no plain letter, digit or underscore touches it.
RIGHT = r"(?![A-Za-z0-9_])"
SIGNAL = re.compile(r"(?<![A-Za-z0-9_])" + WORDS + RIGHT)
# Emphasis and code marks become a space, so they can never join a status to the next word. An
# underscore counts as a mark only at the edge of a word, never between two letters of a name.
MARKS = re.compile(r"[*`~]+|(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])")
# A lesson is a bullet or a dated line.
LESSON = re.compile(r"^[ \t]*(?:[-*][ \t]+\S|\d{4}-\d\d-\d\d\b)")
DATED = r"(?:\d{4}-\d\d-\d\d[ \t]*[:,\-\u2013\u2014]?[ \t]*)?"
# A recorded status: the word leads the entry, or follows a result label. After a label the word
# counts in any letter case, and NOT may end one line with VERIFIED starting the next.
LEADING = re.compile(r"^[ \t]*" + DATED + "(" + WORDS + ")" + RIGHT)
LABEL = r"(?i)(?<![A-Za-z])(?:result|verdict|status)[ \t]*[:\uff1a][ \t]*"
LABELLED = re.compile(LABEL + r"(failed|fail|not[ \t\u00a0]+verified|hold|blocked)" + RIGHT)
SPLIT = re.compile(LABEL + r"not[ \t]*$")
VERIFIED = re.compile(r"(?i)^[ \t]*verified" + RIGHT)
# The only lessons read as advice. The whole entry must be one of these two short sentences:
# "Explain FAIL to beginners." or "Use HOLD as an example." Everything else is a record.
SOME = WORDS + RIGHT + "(?: (?i:or|and) " + WORDS + RIGHT + ")*"
TEACH = re.compile(r"^(?:(?i:from now on|next time|in future|always|please),? )*(?:"
                   r"(?i:explain|describe) " + SOME + r" (?:(?i:to (?:beginners|a beginner|newcomers|new people|someone new))"
                   r"|(?i:before|when|whenever|if)(?P<rest>(?: [A-Za-z']+){1,5}))"
                   r"|(?i:use) " + SOME + r" (?i:as an example|as examples))[.!]?$")
OUTSTANDING = re.compile(r"(?i)\b(?:still|until|yet|currently|not|never|pending|because|since|now|today|tonight"
                         r"|again|remains?|lifted|revoked|prohibited|force)\b")
LABELS = ("Goal", "Owner decisions", "Completed earlier", "Latest step", "In progress", "What changed",
          "Checks and results", "Evidence", "Failed or unresolved", "Holds and refusals",
          "Not verified", "Next step", "Next step approved")
# Left out of a fingerprint list: dependencies, build output and anything that looks private.
SKIP = {"node_modules", "__pycache__", "venv", "env", "dist", "build", "target", "vendor"}
PRIVATE = re.compile(r"(?i)secret|passw|credential|token|^id_[rd]sa|\.(?:pem|key|p12|pfx|db|sqlite\d?|"
                     r"log|bak|tmp)$")
UNSAFE = ("The folder could not be read safely. It is missing, or it or a folder above it is a link, "
          "a synced placeholder or a network location. Nothing was changed.")


class Unreadable(Exception):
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
    safe = [p for p in items if re.fullmatch(r"[\w./ -]{1,120}", p) and not PRIVATE.search(p)][:8]
    more = len(items) - len(safe)
    return ", ".join(safe + (["%d more" % more] if more else []))


def walk(root):
    """Fingerprints of ordinary project files, and how many entries were left out."""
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
                    raise Unreadable()
                try:
                    data = path.read_bytes()
                except OSError as error:
                    raise Unreadable() from error
                found[path.relative_to(root).as_posix()] = hashlib.sha256(data).hexdigest()[:12]
    visit(root, 0)
    return found, left


def unmarked(line):
    """The line as read for classifying. Line numbers and what is printed come from the original."""
    return MARKS.sub(" ", line)


def status(line, lesson, tail=(), after=""):
    """The status words a line records, or none with True when a lesson only teaches a word."""
    text = unmarked(re.sub(r"^[ \t]*[-*][ \t]+", "", line))
    labelled = [" ".join(word.upper().split()) for word in LABELLED.findall(text)]
    if SPLIT.search(text) and VERIFIED.match(unmarked(after)):
        labelled.append("NOT VERIFIED")
    if labelled:
        return sorted(set(labelled), key=labelled.index), False
    # Both readings are tried, so setting marks aside can add a status and never remove one.
    found = SIGNAL.findall(text) or SIGNAL.findall(line)
    if not found:
        return [], False
    leading = LEADING.match(text)
    if leading:
        return [" ".join(leading.group(1).split())], False
    if lesson and LESSON.match(line):
        # The whole entry is read, with the lines that continue it. Unsure means a record: a hold
        # that goes unnoticed costs more than a warning that is checked.
        entry = " ".join((re.sub(r"^[ \t]*" + DATED, "", text) + " " + " ".join(unmarked(more) for more in tail)).split())
        taught = TEACH.match(entry)
        if taught and not OUTSTANDING.search(taught.group("rest") or ""):
            return [], True
    return [" ".join(found[0].split())], False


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
            now, _ = walk(root)
        except Unreadable:
            now = None
    if recorded and now is None:
        notes.append("The project has too many files, or one could not be read, so changes since the "
                     "last checkpoint were not compared. Compare the notes with the files yourself.")
    elif recorded:
        changed = sorted(p for p in recorded if p in now and now[p] != recorded[p])
        gone = sorted(p for p in recorded if p not in now)
        new = sorted(p for p in now if p not in recorded)
        point.update(changed=len(changed), gone=len(gone), new=len(new))
        if not (changed or gone or new):
            notes.append("No fingerprinted file has changed since the last checkpoint. Hidden, "
                         "private-looking, oversized and dependency files are not compared.")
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
        notes.append("Out of date: " + ", ".join(older) + " come from an earlier DriftLock release ("
                     + ", ".join(v for v in versions if v != CURRENT) + "). The notes can still be used "
                     "as they are. Show the owner what would change before updating anything.")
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

    # Failures and stops. Only the word and its line number are reported, never the text.
    signals = {}
    mentions = 0
    for name in ("BATCH_LOG.md", "REVIEW_NOTES.md", "DECISIONS.md", "OPEN_QUESTIONS.md"):
        hits = []
        lesson = False
        lines = (text_of(root / name) or "").splitlines()
        for index, line in enumerate(lines):
            if line.startswith("## "):
                lesson = name == "REVIEW_NOTES.md" and line.rstrip() == "## Lessons"
            tail = []
            if lesson and LESSON.match(line):
                for more in lines[index + 1:]:
                    if not more.strip() or more.startswith("#") or LESSON.match(more):
                        break
                    tail.append(more)
            words, advice = status(line, lesson, tail, lines[index + 1] if index + 1 < len(lines) else "")
            if advice:
                mentions += 1
            hits.extend([index + 1, word] for word in words)
        if hits:
            signals[name] = hits[-3:]
    info["signals"] = signals
    info["lesson_mentions"] = mentions
    if mentions:
        notes.append("%d lesson(s) in REVIEW_NOTES.md only say to explain a result word or to use it as "
                     "an example. Those are counted as advice and raise no alarm. Any other use of such "
                     "a word is reported as a record. Read the lessons before the next step." % mentions)
    for name, hits in signals.items():
        attention.append("Recorded in " + name + ": "
                         + ", ".join("%s on line %d" % (word, number) for number, word in hits)
                         + ". Read those lines in the file before continuing. They may be old and "
                         "resolved. Their text is not repeated here.")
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
    args = [a for a in argv if a not in ("--json", "--snapshot")]
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print("Give one project folder, or none for the current folder.")
        return 1
    try:
        root = Path(args[0]) if args else Path.cwd()
        root = root.absolute()
        if not plain(root):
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
        report = inspect(root)
    except (Unreadable, OSError, RecursionError):
        report = {"verdict": "NOT VERIFIED", "attention": [], "info": {}, "notes": [UNSAFE]}
    if "--json" in argv:
        print(json.dumps(report, ensure_ascii=True, indent=2))
    else:
        for line in report["attention"]:
            print("ATTENTION: " + line)
        for line in report["notes"]:
            print("- " + line)
        print("DRIFTLOCK HEALTH: " + report["verdict"])
    return {"NOTES IN ORDER": 0, "NEEDS ATTENTION": 3, "NOT A DRIFTLOCK PROJECT": 4}.get(report["verdict"], 2)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
