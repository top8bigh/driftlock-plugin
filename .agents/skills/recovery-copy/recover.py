"""Local recovery copies for a project. No network code, installation, upload or project code.

Run with an installed Python 3.10+ in isolated mode, only after the owner agreed:
  python -I -B -S recover.py keep <folder> [file ...]          copy ordinary files beside the project
  python -I -B -S recover.py verify <folder> [point]           check that a copy is intact
  python -I -B -S recover.py verify <folder> restored-NNN <point>  check a recovered folder against the point chosen
  python -I -B -S recover.py covers <folder> <point> <file>... check it holds the current version of each
  python -I -B -S recover.py preview <folder> [point]          show how a copy differs, and print a code
  python -I -B -S recover.py restore <folder> <point> <code>   put the previewed copy in a new folder
  python -I -B -S recover.py adopt <folder>                    record an existing recovery folder as this project's

This tool is written never to write, replace or delete anything inside the project. Copies and
recovered versions go in a sibling folder ending in -recovery, each in a new folder of its own.
It refuses a project path it cannot place safely and a recovery folder that is not recorded as
this project's. It takes no options. A file name that starts with a hyphen goes after a lone --.
Git is never run or touched.

Before it writes, it opens the project folder and keeps it open. Whose project it is, which files
it holds and what goes into a copy are taken from that open folder, not from whatever its path
leads to later. It then opens the recovery folder, keeps it open, and only then checks whose it
is. Every folder and file is then created from that open folder, never by following a path
again and never through a link. Each folder it writes into is one it made itself in this run
and has kept open since. A folder put in the place of any of them meanwhile is not written to.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import stat
import sys


LIMIT = 20_000_000
TOTAL = 200_000_000
MOST = 1500
SKIP = {"node_modules", "__pycache__", "venv", "env", "dist", "build", "target", "vendor"}
PRIVATE = re.compile(r"(?i)secret|passw|credential|token|^id_[rd]sa|\.(?:pem|key|p12|pfx|db|sqlite\d?|"
                     r"log|bak|tmp)$")
SAFE = re.compile(r"[^\\/:*?\"<>|\x00-\x1f]+")
# A name that suggests a password, key or sign-in value, followed by : or =. What follows decides.
# This errs towards leaving a file out. It cannot find every secret, and it cannot tell a real
# one from an example.
LABEL = re.compile(
    rb"(?i)(?:passw(?:or)?d|pwd|passphrase|secret|token|credential|api[ _-]?key|access[ _-]?key|"
    rb"private[ _-]?key|authori[sz]ation)[a-z0-9_-]*[\"']?[ \t]*([:=])")
SHAPED = re.compile(
    rb"(?i)\bbearer\s+[a-z0-9._~+/=-]{8,}"
    rb"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    rb"|\b(?:gh[pousr]_[a-z0-9]{20,}|sk-[a-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[a-z0-9-]{10,})")
# Program code where the colon ends a statement, as in "if token:", with nothing after it.
STATEMENT = re.compile(rb"\s*(?:if|elif|else|while|for|with|try|except|assert|return|case|match|switch)\b")
# Program code where the colon names a type or begins a body, as in "def check(token: str)".
SIGNATURE = re.compile(rb"\s*(?:async\s+)?(?:def|class|lambda|func|function)\b")
# A value that plainly is not a secret: nothing, or yes and no.
NOTHING = re.compile(rb"(?i)(?:none|null|nil|true|false|\"\"|'')\s*(?:[,;)\]}:].*|(?:#|//).*)?")
VERBS = ("keep", "verify", "covers", "preview", "restore", "adopt")
MARK, ADOPTED = "DRIFTLOCK-RECOVERY.txt", "ADOPTED-%s.txt"
POINT, DONE = "driftlock recovery point", "driftlock recovered copy of point "
OURS = r"(?:restored-)?\d{3}"
LINKED = ("A folder in the recovery location is a link, or was turned into one. This tool does not write "
          "through a link.")
SWAPPED = ("A folder this tool had just made in the recovery location was replaced by another. Nothing "
           "was written into the replacement.")
MOVED = ("The project folder was moved, renamed or replaced while this ran, so the result cannot be tied "
         "to the project now at that path.")
UNREADABLE = ("An ignore list in this project uses a rule this tool cannot read, so what to leave out is "
              "unknown. Nothing was copied.")
WINDOWS = os.name == "nt"
# Where the system can open a folder without following a link and work relative to it, every
# look and every write goes through the open folder. Windows has its own way to do the same.
GUARDED = all(hasattr(os, n) for n in ("O_NOFOLLOW", "O_DIRECTORY")) and \
    {os.open, os.mkdir, os.stat} <= set(getattr(os, "supports_dir_fd", ())) and \
    os.listdir in getattr(os, "supports_fd", ())
WAY = (os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW) if GUARDED else 0
API = NT = SHAPES = None


class Stop(Exception):
    pass


def sort(info):
    """What one entry is, from the facts about it: an ordinary file, a folder, or something else."""
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        return "other"
    if stat.S_ISREG(info.st_mode):
        return "file" if info.st_size <= LIMIT and info.st_nlink == 1 else "other"
    return "folder" if stat.S_ISDIR(info.st_mode) else "other"


def kind(path):
    try:
        return sort(path.lstat())
    except FileNotFoundError:
        return "missing"
    except OSError as error:
        raise Stop("A location could not be read.") from error


def names(folder):
    try:
        return sorted(item.name for item in folder.iterdir())
    except OSError as error:
        raise Stop("A folder could not be read.") from error


def read(path):
    try:
        return path.read_bytes()
    except OSError as error:
        raise Stop("A file could not be read.") from error


def sha(body):
    return hashlib.sha256(body).hexdigest()


def left_out(name):
    return name.startswith(".") or bool(PRIVATE.search(name)) or not SAFE.fullmatch(name)


def private_looking(text):
    """True when this text holds something shaped like a password, key or sign-in value."""
    if SHAPED.search(text):
        return True
    for found in LABEL.finditer(text):
        start = text.rfind(b"\n", 0, found.start()) + 1
        stop = text.find(b"\n", found.end())
        stop = len(text) if stop < 0 else stop
        lead, rest, sign = text[start:found.start()], text[found.end():stop].strip(), found.group(1)
        if sign == b"=" and rest.startswith(b"="):
            continue                        # a comparison, as in: count == 3
        if sign == b":" and (SIGNATURE.match(lead) or STATEMENT.match(lead)
                             and (not rest or rest.startswith((b"#", b"//")))):
            continue                        # program code, as in: if token:
        if rest:
            if not NOTHING.fullmatch(rest):
                return True                 # a value on the same line
        elif re.fullmatch(rb"[\s\"'-]*[\w.-]*", lead) and text[stop:].strip():
            return True                     # the name, plain or prefixed as in api_token, stands
                                            # alone on its line and the value follows below
    return False


def sensitive(body):
    """True when the contents look like they hold a password or key, or cannot be screened."""
    views = [body]
    if body[:3] == b"\xef\xbb\xbf":
        # The marker some editors put before plain text. It is left off the view that is screened,
        # so a name on the first line is seen as a name. The file itself is copied unchanged.
        views = [body[3:]]
    elif body[:2] in (b"\xff\xfe", b"\xfe\xff"):
        try:
            views = [body.decode("utf-16").encode("utf-8")]
        except UnicodeError:
            return True
    elif b"\x00" in body:
        # Possibly two-byte text without its marker: screen it read both ways, as well as raw.
        views += [body.decode(way, "ignore").encode("utf-8", "ignore") for way in ("utf-16-le", "utf-16-be")]
    return any(private_looking(view) for view in views)


def rule(row):
    """One ignore rule as folder-by-folder pieces, or None for a blank, comment or re-include line.

    Read the way Git reads it: a backslash makes the next character literal, [!a] and [^a] both
    mean "not a". A rule this tool cannot read stops the copy: guessing could let a private
    file through.
    """
    while row.endswith((" ", "\t")) and not row.endswith("\\ "):
        row = row[:-1]
    if not row or row[0] in "#!":
        return None
    if "[:" in row:
        raise Stop(UNREADABLE)
    row = row.casefold()
    parts, plain, shape, at = [], "", "", 0
    while at <= len(row):
        char = row[at:at + 1]
        if char in ("", "/"):
            if plain:
                try:
                    parts.append("**" if plain == "**" else re.compile(shape, re.S))
                except re.error:
                    raise Stop(UNREADABLE)
            plain = shape = ""
        elif char == "\\":
            at += 1
            if at == len(row):
                raise Stop(UNREADABLE)
            plain, shape = plain + "c", shape + re.escape(row[at])
        elif char == "*":
            plain, shape = plain + "*", shape + ".*"
        elif char == "?":
            plain, shape = plain + "?", shape + "."
        elif char == "[":
            first = at + 2 if row[at + 1:at + 2] in ("!", "^") else at + 1
            end = row.find("]", first + 1)
            if end < 0:
                plain, shape = plain + "c", shape + re.escape(char)
            else:
                inner = row[first:end]
                if "\\" in inner or "/" in inner or "[" in inner:
                    raise Stop(UNREADABLE)
                inner = inner.replace("^", "\\^")
                inner = "\\]" + inner[1:] if inner.startswith("]") else inner
                plain, shape = plain + "c", shape + "[" + ("^" if first == at + 2 else "") + inner + "]"
                at = end
        else:
            plain, shape = plain + "c", shape + re.escape(char)
        at += 1
    return parts or None


def ignore_list(root):
    """Patterns from every .gitignore in the project, read as text. Git is never run.

    A pattern from any of them applies everywhere, and a line that re-includes a file is not
    honoured: when unsure, a file stays out. A list that cannot be read safely stops the copy.
    """
    patterns = []
    def visit(view, depth):
        state = view.kind(".gitignore")
        if state not in ("file", "missing"):
            raise Stop("An ignore list in this project is a link, has a second name elsewhere or is too "
                       "large, so what to leave out is unknown. Nothing was copied.")
        if state == "file":
            try:
                rows = view.read(".gitignore").decode("utf-8-sig").splitlines()
            except UnicodeError:
                raise Stop("An ignore list in this project could not be read. Nothing was copied.")
            patterns.extend(p for p in map(rule, rows) if p)
        if depth < 6:
            for name in view.names():
                if not name.startswith(".") and name.casefold() not in SKIP and view.kind(name) == "folder":
                    below = enter(view, name)
                    try:
                        visit(below, depth + 1)
                    finally:
                        below.close()
    visit(seen(root), 0)
    return patterns


def hit(parts, pattern):
    """True when the pattern matches the start of these path parts. ** spans any number of folders."""
    if not pattern:
        return True
    if pattern[0] == "**":
        return any(hit(parts[i:], pattern[1:]) for i in range(len(parts) + 1))
    return bool(parts) and bool(pattern[0].fullmatch(parts[0])) and hit(parts[1:], pattern[1:])


def ignored(rel, patterns):
    parts = [p.casefold() for p in rel.strip("/").split("/")]
    return any(hit(parts[i:], pattern) for pattern in patterns for i in range(len(parts)))


def pieces(rel):
    parts = rel.replace("\\", "/").split("/")
    if not rel or len(parts) > 7 or any(p in ("", ".", "..") or not SAFE.fullmatch(p) for p in parts):
        raise Stop("Use plain file names inside the project.")
    return parts


def inside(root, rel):
    """A relative path whose every folder is an ordinary folder inside the given folder."""
    parts = pieces(rel)
    node = root
    for part in parts[:-1]:
        node = node / part
        if kind(node) not in ("folder", "missing"):
            raise Stop("A linked or unusual folder is in the way: " + "/".join(parts))
    return node / parts[-1], "/".join(parts)


def ordinary(root, patterns=()):
    """Ordinary files, everything left out, and every folder that was entered."""
    found, left, folders = [], [], []
    def visit(view, depth, prefix):
        for name in view.names():
            rel = prefix + name
            state = view.kind(name)
            if left_out(name) or state == "other" or ignored(rel, patterns):
                left.append(rel)
            elif state == "folder":
                if name.casefold() in SKIP or depth >= 6:
                    left.append(rel + "/")
                else:
                    folders.append(rel)
                    below = enter(view, name)
                    try:
                        visit(below, depth + 1, rel + "/")
                    finally:
                        below.close()
            elif state == "file":
                found.append(rel)
    visit(seen(root), 0, "")
    return found, left, folders


def place(given):
    """The project folder, only when a copy beside it cannot land inside this or another project."""
    raw = Path(given)
    if ".." in raw.parts:
        raise Stop("Give the project folder by its plain path, without '..'. Nothing was written.")
    root = raw.absolute()
    if str(root).startswith(("\\\\", "//")):
        raise Stop("A network location is not used.")
    name = root.name
    if ".." in root.parts or not name or not SAFE.fullmatch(name) or name != name.strip(" ."):
        raise Stop("That folder's name or path cannot be used safely. Nothing was written.")
    # From the top down, so nothing is looked at through a linked folder above it.
    for folder in (*reversed(root.parents), root):
        if kind(folder) != "folder":
            raise Stop("That is not an ordinary folder, or a linked folder is in the way.")
    if any(re.fullmatch(r"DRIFTLOCK-RECOVERY\.txt|ADOPTED-[0-9a-f]+\.txt", n) for n in names(root)):
        raise Stop("That is a recovery folder, not a project.")
    for folder in root.parents:
        if any(kind(folder / sign) != "missing" for sign in (".git", "AGENTS.md", "AIPOS.md", MARK)):
            raise Stop("This folder is inside another project or repository, so a copy beside it would "
                       "land inside that one. Nothing was written. Your work is unchanged.")
    return root


def generation(root, held=None):
    """Linux: a second number the file system gives a folder, new each time a folder number is reused.

    Linux offers Python no creation time, and the number of a deleted folder can be given to
    the next folder made. Where the file system keeps this second number, a new folder that got
    an old number is still told apart. Asking for it writes nothing. Where it is not kept the
    answer is 0, and there a deleted folder's successor cannot be told apart. Given an open
    folder, the open folder is asked, not the path.
    """
    try:
        import fcntl                        # Linux only: no other system needs or loads it
        key = os.open(str(root), WAY) if held is None else held.key
        try:
            ask = 0x80087601 if sys.maxsize > 1 << 32 else 0x80047601
            return int.from_bytes(fcntl.ioctl(key, ask, bytes(8))[:4], sys.byteorder)
        finally:
            if held is None:
                os.close(key)
    except (ImportError, OSError):
        return 0


def label(root, held=None):
    """What a recovery folder says about whose it is: the project's location, and the folder itself.

    The second fingerprint is of the project folder as the file system knows it, not of its
    name or contents. It stays the same while the project is edited, and differs when another
    folder takes the same place, so a new project where an old one stood does not inherit the
    old one's copies. Reading it writes nothing. Neither line is a secret or a lock.

    Given the project's open folder, the facts are those of the open folder. On Linux and macOS
    they are read from it directly. Windows keeps an open folder where it is, so there the
    path leads to the open folder for as long as it is open.
    """
    where = str(root).casefold() if WINDOWS else str(root)
    try:
        info = os.fstat(held.key) if held is not None and GUARDED else root.lstat()
    except OSError as error:
        raise Stop("A location could not be read.") from error
    if WINDOWS:
        born = getattr(info, "st_birthtime_ns", None) or info.st_ctime_ns
    elif sys.platform.startswith("linux"):
        born = generation(root, held) if GUARDED else 0
    else:
        born = int(getattr(info, "st_birthtime", 0))
    return ("driftlock recovery folder\nproject %s\nfolder %s\n" % (
        sha(("driftlock project\n" + where).encode("utf-8"))[:16],
        sha(("driftlock folder\n%d\n%d" % (info.st_ino, born)).encode("utf-8"))[:16])).encode("utf-8")


class Plain:
    """A folder looked at by its path. For reading only."""

    def __init__(self, path):
        self.path = path

    def names(self):
        return names(self.path)

    def kind(self, name):
        return kind(self.path / name)

    def read(self, name):
        return read(self.path / name)

    def down(self, name, new=False):
        return Plain(self.path / name)

    def close(self):
        pass


def windows():
    """Load, once and on Windows only, the system calls this tool makes there."""
    global API, NT, SHAPES, ctypes
    if API is not None:
        return
    import ctypes                           # Windows only: no other system needs or loads it

    class Text(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ushort), ("room", ctypes.c_ushort), ("text", ctypes.c_wchar_p)]

    class Named(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ulong), ("above", ctypes.c_void_p), ("name", ctypes.POINTER(Text)),
                    ("flags", ctypes.c_ulong), ("guard", ctypes.c_void_p), ("quality", ctypes.c_void_p)]

    class Outcome(ctypes.Structure):
        _fields_ = [("status", ctypes.c_void_p), ("detail", ctypes.c_void_p)]

    SHAPES = (Text, Named, Outcome)
    NT = ctypes.WinDLL("ntdll")
    NT.NtCreateFile.restype = ctypes.c_ulong
    NT.NtCreateFile.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.c_ulong, ctypes.POINTER(Named),
                                ctypes.POINTER(Outcome), ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong,
                                ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong]
    API = ctypes.WinDLL("kernel32", use_last_error=True)
    API.GetFileInformationByHandle.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    API.WriteFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_void_p]
    API.CloseHandle.argtypes = [ctypes.c_void_p]


def reach(above, name, folder=True, how=1):
    """Windows: open (1) or create (2) one name directly below an open folder.

    The name is looked up from the open folder itself, not from a path, and a link is opened as
    itself, never followed. Windows refuses to create anything below a folder that has become
    a link. With no folder given, the name is a whole path: that is done once, for the top.
    """
    windows()
    Text, Named, Outcome = SHAPES
    size = len(name.encode("utf-16-le"))
    text = Text(size, size, name)
    named = Named(ctypes.sizeof(Named), above, ctypes.pointer(text), 0x40, None, None)
    handle, outcome = ctypes.c_void_p(), Outcome()
    # A folder is opened for listing and shared for reading and writing, but not for renaming or
    # deleting, so it stays where it is while it is open. A file is created for writing only.
    status = NT.NtCreateFile(ctypes.byref(handle), 0x100000 | (0xA1 if folder else 0x40000000),
                             ctypes.byref(named), ctypes.byref(outcome), None, 0x80, 0x3 if folder else 0x1,
                             how, 0x200020 | (0x1 if folder else 0x40), None, 0)
    if status == 0xC0000035:
        raise FileExistsError(name)
    if status in (0xC0000034, 0xC000003A):
        raise FileNotFoundError(name)
    if status == 0xC0000280:
        raise Stop(LINKED)
    if status:
        raise OSError("The system refused: %08x" % status)
    return handle.value


def linked(handle):
    """Windows: true unless the open folder is, at this moment, an ordinary folder and not a link."""
    facts = (ctypes.c_uint32 * 13)()
    if not API.GetFileInformationByHandle(handle, facts):
        return True
    return bool(facts[0] & 0x400) or not facts[0] & 0x10


class Held(Plain):
    """An open folder. What is below it is reached from the open folder, not by its path again.

    On Linux and macOS every look and every creation is made relative to the open folder. On
    Windows creation is, and an open folder cannot be renamed or removed, so looking by path
    sees the same folder; each look also confirms it has not become a link.
    """

    def __init__(self, path, key):
        self.path, self.key, self.chain = path, key, []

    @classmethod
    def top(cls, path):
        """Open a folder by its path. This is the only time a path is followed."""
        if GUARDED:
            return cls(path, os.open(str(path), WAY))
        if not WINDOWS:
            raise Stop("This system offers no safe way to write a recovery copy, so nothing was written.")
        return cls(path, reach(None, "\\??\\" + str(path))).steady()

    def down(self, name, new=False):
        """The folder of this name directly below. A new one is made by this call, or the call fails."""
        if not GUARDED:
            # Windows makes and opens the folder in one step, so what is open is what was made.
            return Held(self.path / name, reach(self.key, name, True, 2 if new else 1)).steady()
        if new:
            os.mkdir(name, dir_fd=self.key)
        found = Held(self.path / name, os.open(name, WAY, dir_fd=self.key))
        # Here making and opening are two steps. A folder that already holds something is not
        # the one just made, so it is refused. An empty stand-in cannot be told apart.
        if new and found.names():
            found.close()
            raise Stop(SWAPPED)
        return found

    def write(self, name, body):
        """One new file directly below. An existing name is never replaced, and no link is followed."""
        if GUARDED:
            way = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
            with os.fdopen(os.open(name, way, 0o666, dir_fd=self.key), "wb") as out:
                out.write(body)
            return
        handle = reach(self.key, name, False, 2)
        try:
            sent = ctypes.c_uint32()
            while body:
                if not API.WriteFile(handle, body, min(len(body), 1 << 30), ctypes.byref(sent), None) or not sent.value:
                    raise OSError("A file could not be written.")
                body = body[sent.value:]
        finally:
            API.CloseHandle(handle)

    def steady(self, value=None):
        """Windows: stop unless the open folder is still an ordinary folder. Returns what it was given."""
        if not GUARDED and linked(self.key):
            self.close()
            raise Stop(LINKED)
        return self if value is None else value

    def names(self):
        return sorted(os.listdir(self.key)) if GUARDED else self.steady(Plain.names(self))

    def kind(self, name):
        if not GUARDED:
            return self.steady(Plain.kind(self, name))
        try:
            return sort(os.stat(name, dir_fd=self.key, follow_symlinks=False))
        except FileNotFoundError:
            return "missing"

    def read(self, name):
        if not GUARDED:
            return self.steady(Plain.read(self, name))
        with os.fdopen(os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=self.key), "rb") as page:
            return page.read(LIMIT + 1)

    def same(self):
        """True while this folder's path still leads to the open folder."""
        if not GUARDED:
            return not linked(self.key)
        try:
            here, there = os.fstat(self.key), os.stat(str(self.path), follow_symlinks=False)
        except OSError:
            return False
        return (here.st_dev, here.st_ino) == (there.st_dev, there.st_ino)

    def close(self):
        while self.chain:
            self.chain.pop()[1].close()
        if self.key is not None:
            if GUARDED:
                os.close(self.key)
            else:
                API.CloseHandle(self.key)
            self.key = None


def seen(place_):
    return place_ if isinstance(place_, Plain) else Plain(place_)


def enter(view, name):
    """The folder of this name below a view, for looking only."""
    try:
        return view.down(name)
    except (OSError, Stop) as error:
        raise Stop("A folder changed or could not be opened while it was being read. Nothing was "
                   "written.") from error


def fetch(view, rel):
    """What one file is, and its contents when it is an ordinary file, reached folder by folder.

    From an open project folder this reads from that folder, whatever its path leads to by then.
    """
    parts, opened = rel.split("/"), []
    try:
        for part in parts[:-1]:
            state = view.kind(part)
            if state == "missing":
                return "missing", None
            if state != "folder":
                raise Stop("A linked or unusual folder is in the way: " + rel)
            view = enter(view, part)
            opened.append(view)
        state = view.kind(parts[-1])
        body = view.read(parts[-1]) if state == "file" else None
    finally:
        for folder in reversed(opened):
            folder.close()
    if body is not None and len(body) > LIMIT:
        return "other", None
    return state, body


class Project:
    """The working project for one writing operation: opened once, and known by that open folder.

    Whose project it is, what it holds and what goes into a copy are all taken from the folder
    opened here. Windows keeps an open folder where it is, so the project cannot be moved,
    renamed, removed or replaced until this ends. Linux and macOS cannot hold a folder in
    place: there a move is noticed, the operation stops, and nothing it wrote is recorded as
    belonging to whatever took the project's place.
    """

    def __init__(self, root):
        self.root = root
        try:
            self.held = Held.top(root)
        except OSError as error:
            raise Stop("The project folder could not be opened as an ordinary folder. Nothing was "
                       "written.") from error
        try:
            self.mark = label(root, self.held)
            self.still("Nothing was written.")
        except Stop:
            self.held.close()
            raise

    def still(self, then):
        """Stop unless the project's path still leads to the folder that was opened."""
        if not self.held.same():
            raise Stop(MOVED + " " + then)

    def __enter__(self):
        return self

    def __exit__(self, *problem):
        self.held.close()


def claimed(root, view, mark=None):
    """The names of this project's own label files in the folder, as this view sees it."""
    mark = mark or label(root)
    mine = (MARK, ADOPTED % sha(mark)[:16])
    return [n for n in mine if view.kind(n) == "file" and view.read(n) == mark]


def tidy(view):
    """True when the folder holds nothing but label files and numbered folders."""
    return all(view.kind(n) == ("folder" if re.fullmatch(OURS, n) else "file")
               and re.fullmatch(OURS + r"|DRIFTLOCK-RECOVERY\.txt|ADOPTED-[0-9a-f]{16}\.txt", n)
               for n in view.names())


def owned(root, view, mark=None):
    """Stop unless the folder, as this view sees it, is a recovery folder recorded as this project's."""
    name = root.name + "-recovery"
    if not tidy(view):
        raise Stop("Something named " + name + " is already beside the project and is not a recovery "
                   "folder. It was left alone. Nothing was written.")
    if not claimed(root, view, mark):
        raise Stop(name + " is beside the project but is not recorded as this project's recovery "
                   "folder. It may belong to a project that was renamed, moved, copied or restored, or to "
                   "an earlier project that stood in this place. It was left alone. Nothing was written. "
                   "Ask the owner whether its earlier copies are this project's. Only after their yes, "
                   "run adopt.")


def store(root):
    """Where this project's recovery folder is, for reading only. Nothing is written through this."""
    home = root.parent / (root.name + "-recovery")
    state = kind(home)
    if state == "missing":
        return home
    if state != "folder":
        raise Stop("Something named " + home.name + " is already beside the project and is not a recovery "
                   "folder. It was left alone. Nothing was written.")
    owned(root, Plain(home))
    return home


class Secured:
    """This project's recovery folder for one writing operation: opened first, checked second.

    The folder that is checked is the open one, and everything is then created from that open
    folder, which stays open until the operation ends. A different folder put at the same path
    afterwards is never written to.
    """

    def __init__(self, root, new=False, adopting=False, mark=None):
        self.held, self.path = [], root.parent / (root.name + "-recovery")
        name, made = self.path.name, False
        try:
            above = self.keep(Held.top(root.parent))
            if new:
                try:
                    self.home, made = self.keep(above.down(name, True)), True
                except FileExistsError:
                    pass
            if made:
                try:
                    self.home.write(MARK, mark or label(root))
                except OSError as error:
                    raise Stop("A new folder named " + name + " was made beside the project but could not be "
                               "labelled. Do not use it.") from error
            else:
                self.home = self.keep(above.down(name))
                if not adopting:
                    owned(root, self.home, mark)
        except Stop:
            self.close()
            raise
        except OSError as error:
            self.close()
            raise Stop("Something named " + name + " beside the project could not be opened as an ordinary "
                       "folder. It was left alone. Nothing was written.") from error

    def keep(self, folder):
        self.held.append(folder)
        return folder

    def close(self):
        for folder in reversed(self.held):
            folder.close()
        self.held = []

    def __enter__(self):
        return self

    def __exit__(self, *problem):
        self.close()


def fresh(safe, pattern):
    """A new, empty, numbered folder in the held recovery folder. An existing one is never reused."""
    for number in range(1, 1000):
        try:
            return safe.keep(safe.home.down(pattern % number, True))
        except FileExistsError:
            continue
    raise Stop("No free folder is left in the recovery location.")


def put(made, parts, body):
    """One new file below a held folder. Nothing is followed, reused or replaced.

    Files arrive folder by folder. Each folder on the way is made here, by this run alone, and
    stays open until the files below it are written. A folder that is already there was not
    made by this run, so the write stops instead of going into it.
    """
    chain, same = made.chain, 0
    while same < min(len(chain), len(parts) - 1) and chain[same][0] == parts[same]:
        same += 1
    while len(chain) > same:
        chain.pop()[1].close()
    for part in parts[same:-1]:
        chain.append((part, (chain[-1][1] if chain else made).down(part, True)))
    (chain[-1][1] if chain else made).write(parts[-1], body)


def adopt(root):
    """Record an existing recovery folder as this project's. Only after the owner said it is."""
    home = root.parent / (root.name + "-recovery")
    if kind(home) == "missing":
        near = [n for n in names(root.parent) if n.endswith("-recovery") and kind(root.parent / n) == "folder"
                and tidy(Plain(root.parent / n)) and points(root.parent / n)]
        raise Stop("There is no folder named " + home.name + " beside this project, so there is nothing to "
                   "adopt. Nothing was written. Earlier copies stay under the name, and in the place, the "
                   "project had when they were made. This tool never moves or renames them."
                   + (" Beside this project, these look like recovery folders: " + ", ".join(near) + "."
                      if near else "")
                   + " Ask the owner which folder, if any, holds this project's earlier copies, and whether "
                   "to bring it alongside under that name. Only after their yes, and once it is there, run "
                   "adopt.")
    # The project is opened first. The record written below names that open folder, not whatever
    # stands at the project's path by the time it is written.
    with Project(root) as mine, Secured(root, adopting=True) as safe:
        if not tidy(safe.home):
            raise Stop("There is no recovery folder beside this project that could be adopted. Nothing was written.")
        if claimed(root, safe.home, mine.mark):
            return home, points(home), False
        known = points(home)
        # The points are read by path. That is trusted only while the path still leads to the open folder.
        if not known or any(check(home / name) is None for name in known) or not safe.home.same():
            raise Stop("That folder does not hold only sound recovery points, so it was not adopted. "
                       "Nothing was written.")
        mine.still("Nothing was written.")
        try:
            safe.home.write(ADOPTED % sha(mine.mark)[:16], mine.mark)
        except OSError as error:
            raise Stop("The adoption could not be recorded. Nothing else was changed.") from error
        mine.still("The record that was written names the project as it was opened, not the one at "
                   "that path now. Nothing was adopted for the project now at that path.")
    return home, known, True


def points(home):
    if kind(home) != "folder":
        return []
    return sorted(n for n in names(home) if re.fullmatch(r"\d{3}", n) and kind(home / n) == "folder")


def inventory(head, listed):
    return ("\n".join([head] + [listed[r] + "  " + r for r in listed]) + "\n").encode("utf-8")


def manifest(folder, page, head):
    """The copy's own list: {relative path: sha256}. A damaged, empty or cut-off list is no list."""
    if kind(folder / page) != "file":
        raise Stop("DAMAGED")
    body = read(folder / page).decode("utf-8")
    rows = body.replace("\r\n", "\n").splitlines()
    listed = {}
    if not body.endswith("\n") or len(rows) < 2 or rows[0] != head:
        raise Stop("DAMAGED")
    for row in rows[1:]:
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", row)
        if not match or match.group(2) in listed:
            raise Stop("DAMAGED")
        listed[match.group(2)] = match.group(1)
    return listed


def check(folder, page="MANIFEST.txt", head=POINT):
    """The list, when the folder holds exactly the listed files and their folders, all unchanged."""
    try:
        listed = manifest(folder, page, head)
        base = folder / "files"
        if names(folder) != sorted([page, "files"]) or kind(base) != "folder":
            return None
        seen, extra, folders = ordinary(base)
        implied = {"/".join(rel.split("/")[:i]) for rel in listed for i in range(1, rel.count("/") + 1)}
        if extra or sorted(seen) != sorted(listed) or set(folders) != implied:
            return None
        for rel, want in listed.items():
            path, _ = inside(base, rel)
            if kind(path) != "file" or sha(read(path)) != want:
                return None
        return listed
    except (Stop, UnicodeError, OSError):
        return None


def keep(root, wanted):
    """Copy files to a new point. Returns its name, the files and what was left out."""
    # The project is opened before anything is collected, and stays open until the copy is checked.
    with Project(root) as mine:
        return kept(mine, wanted)


def kept(mine, wanted):
    root, view, got = mine.root, mine.held, {}
    patterns = ignore_list(view)
    if wanted:
        chosen, left = [], []
        for item in wanted:
            rel = "/".join(pieces(item))
            if any(left_out(p) or p.casefold() in SKIP for p in rel.split("/")):
                raise Stop("That file looks private or is a dependency, so it is never copied: " + rel)
            if ignored(rel, patterns):
                raise Stop("An ignore list in the project leaves that file out, so it is never copied: " + rel)
            state, got[rel] = fetch(view, rel)
            if state != "file":
                raise Stop("Not an ordinary file in this project: " + rel)
            chosen.append(rel)
    else:
        chosen, left, _ = ordinary(view, patterns)
    chosen = sorted(set(chosen))
    if len(chosen) > MOST:
        raise Stop("Too many files for a simple copy. Name the files that are about to change.")
    data, size = {}, 0
    for rel in chosen:
        body = got[rel] if rel in got else fetch(view, rel)[1]
        if body is None:
            raise Stop("A file changed or could not be read while it was being copied. Nothing was written.")
        if sensitive(body):
            if wanted:
                raise Stop("That file's contents look like they hold a password or key, so it is never "
                           "copied: " + rel + ". This tool cannot tell a real one from an example.")
            left.append(rel + " (contents look like a password or key)")
            continue
        data[rel] = body
        size += len(body)
        if size > TOTAL:
            raise Stop("Too large for a simple copy. Name the files that are about to change.")
    if not data:
        raise Stop("There is nothing that can be copied.")
    listed = {rel: sha(body) for rel, body in data.items()}
    mine.still("Nothing was written.")
    with Secured(root, new=True, mark=mine.mark) as safe:
        point = fresh(safe, "%03d")
        name = point.path.name
        try:
            for rel in sorted(data, key=lambda r: r.split("/")):
                put(point, ["files", *rel.split("/")], data[rel])
            put(point, ["MANIFEST.txt"], inventory(POINT, listed))
        except (OSError, Stop) as error:
            raise Stop("The copy could not be finished. Do not rely on it: " + name + "."
                       + (" " + str(error) if str(error) in (LINKED, SWAPPED) else "")) from error
        # The copy is read back by path. That counts only while the path still leads to the open folder.
        if not safe.home.same() or check(point.path) != listed:
            raise Stop("The copy could not be verified. Do not rely on it: " + name)
        mine.still("Do not rely on the copy it made: " + name + ". It is recorded for the project as it "
                   "was opened, not for the one at that path now.")
    return name, sorted(data), left


def choose(root, name):
    home = store(root)
    known = points(home)
    if not known:
        raise Stop("There is no recovery point for this project.")
    if name is None:
        name = known[-1]
    if name not in known:
        raise Stop("No such recovery point. Available: " + ", ".join(known))
    return home / name


def compare(root, listed):
    """How the copy differs from the project as it is now. Reads only."""
    differ, absent, same = [], [], []
    for rel in sorted(listed):
        path, _ = inside(root, rel)
        state = kind(path)
        if state == "missing":
            absent.append(rel)
        elif state != "file":
            raise Stop("Something that is not an ordinary file is in the way: " + rel)
        elif sha(read(path)) == listed[rel]:
            same.append(rel)
        else:
            differ.append(rel)
    current, _, _ = ordinary(root)
    return differ, absent, same, sorted(set(current) - set(listed))


def show(label_, items):
    """Every item, one to a line, so nothing is hidden from the person deciding."""
    if items:
        print(label_ + " (" + str(len(items)) + "):")
        for item in items:
            print("    " + item)


def report(found):
    differ, absent, same, untouched = found
    show("- the project now has a different version of", differ)
    show("- the project no longer has", absent)
    show("- the project still has the same version of", same)
    show("- in the project but not in this copy", untouched)


def reviewed(root, point, listed):
    """A short code for this project's location, this point and its whole list. Never permission."""
    rows = [str(root), point.name] + sorted(listed[rel] + "  " + rel for rel in listed)
    return sha("\n".join(rows).encode("utf-8"))[:12]


def recover(root, point, listed):
    """Write the copy into a new folder beside the project, then prove the new folder is whole."""
    with Project(root) as mine, Secured(root, mark=mine.mark) as safe:
        made = fresh(safe, "restored-%03d")
        name = made.path.name
        try:
            for rel in sorted(listed, key=lambda r: r.split("/")):
                source, _ = inside(point / "files", rel)
                body = read(source) if kind(source) == "file" else None
                # Only the exact contents the point's list names are ever written out.
                if body is None or sha(body) != listed[rel]:
                    raise Stop("changed")
                put(made, ["files", *rel.split("/")], body)
            # The completion record names the point and is the list itself, written last, then checked.
            put(made, ["COMPLETE.txt"], inventory(DONE + point.name, listed))
            if not safe.home.same() or check(made.path, "COMPLETE.txt", DONE + point.name) != listed:
                raise Stop("changed")
        except (OSError, Stop) as error:
            raise Stop("The recovery point changed or could not be read while it was being copied out. The "
                       "folder " + name + " is incomplete: do not use it. No project file was changed."
                       + (" " + str(error) if str(error) in (LINKED, SWAPPED) else "")) from error
        mine.still("Do not use the folder it made: " + name + ". No project file was changed.")
    return name


def recovered(root, name, chosen):
    """Check a recovered folder against its own list and against the point the owner chose.

    The folder's own record says which point it came from, and that record can be edited. So
    the point is named by the caller, and a record naming any other point is not accepted.
    """
    home = store(root)
    made = home / name
    if kind(made) != "folder":
        raise Stop("There is no such recovered folder.")
    try:
        head = read(made / "COMPLETE.txt").decode("utf-8").split("\n")[0] if kind(made / "COMPLETE.txt") == "file" else ""
    except UnicodeError:
        head = ""
    source = re.fullmatch(re.escape(DONE) + r"(\d{3})", head)
    listed = check(made, "COMPLETE.txt", head) if source else None
    if listed is None:
        print("Recovered folder " + name + ": it is incomplete, or files are missing, changed or extra. Do not use it.")
        return "DAMAGED"
    if source.group(1) != chosen:
        print("Recovered folder " + name + ": its record says it came from point " + source.group(1)
              + ", not from point " + chosen + ", the point named. Do not use it.")
        return "DAMAGED"
    first = check(home / chosen) if kind(home / chosen) == "folder" else None
    if first is None:
        print("Recovered folder " + name + ": its " + str(len(listed)) + " file(s) agree with the list beside "
              "them. Point " + chosen + ", which it came from, is missing or damaged, so this shows "
              "only that the folder agrees with its own list. It does not show the files are what was recovered.")
        return "UNCONFIRMED"
    if first != listed:
        print("Recovered folder " + name + ": it does not match point " + chosen + ", which it came "
              "from. Do not use it.")
        return "DAMAGED"
    print("Recovered folder " + name + ": every one of its " + str(len(listed)) + " file(s) is present and "
          "matches point " + chosen + ", the point named, as that point is now. This does not show that "
          + chosen + " is the point the owner chose: only the owner's own choice shows that. A change made "
          "to the folder and the point in the same way would not show.")
    return "INTACT"


def parse(argv):
    """Plain words and options. Everything after a lone -- is a plain word."""
    words, flags, literal = [], [], False
    for item in argv:
        if literal or not item.startswith("-"):
            words.append(item)
        elif item == "--":
            literal = True
        else:
            flags.append(item)
    return words, flags


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    args, flags = parse(argv)
    if len(args) < 2 or args[0] not in VERBS or flags:
        print("Use keep, verify, covers, preview, restore or adopt with one project folder. There are no "
              "options. A file name that starts with a hyphen goes after a lone --.")
        return 1
    verb, extra = args[0], args[2:]
    try:
        root = place(args[1])
        if verb == "adopt":
            if extra:
                raise Stop("Name only the project folder.")
            home, known, wrote = adopt(root)
            print((home.name + " is now recorded as this project's recovery folder." if wrote else
                   home.name + " was already recorded as this project's recovery folder. Nothing was written."))
            show("It holds these recovery points", known)
            print("Nothing inside the project or the earlier copies was changed. DRIFTLOCK RECOVERY: ADOPTED")
            return 0
        if verb == "keep":
            name, chosen, left = keep(root, extra)
            home = root.name + "-recovery/" + name
            print("Kept a copy of " + str(len(chosen)) + " file(s) in " + home + ", beside the project.")
            show("Protected", chosen)
            show("Not protected: hidden, private-looking, ignored, linked, oversized or dependency entries", left)
            if left:
                print("This copy is not the whole project. Say so.")
            print("Screening for passwords and keys is a pattern match. It can miss one. Look before sharing a copy.")
            if kind(root / ".git") != "missing":
                print("This is a Git repository. Its history, branches and uncommitted work were not touched.")
            print("Nothing was uploaded. DRIFTLOCK RECOVERY: KEPT " + name)
            return 0
        if verb == "covers":
            if len(extra) < 2:
                raise Stop("Name one recovery point and the files the next change will touch.")
            point = choose(root, extra[0])
            listed = check(point)
            if listed is None:
                raise Stop("That recovery point is damaged or incomplete.")
            current, older, absent = [], [], []
            for item in extra[1:]:
                path, rel = inside(root, item)
                if rel not in listed:
                    absent.append(rel)
                elif kind(path) == "file" and sha(read(path)) == listed[rel]:
                    current.append(rel)
                else:
                    older.append(rel)
            print("Point " + point.name + ":")
            show("- holds the current version of", current)
            show("- holds only an earlier version of", older)
            show("- does not hold", absent)
            enough = not older and not absent
            print("DRIFTLOCK RECOVERY: " + ("COVERS" if enough else "DOES NOT COVER"))
            return 0 if enough else 3
        if verb == "verify" and extra and re.fullmatch(r"restored-\d{3}", extra[0]):
            if len(extra) != 2 or not re.fullmatch(r"\d{3}", extra[1]):
                raise Stop("Name the recovered folder and then the recovery point the owner chose, as in: "
                           "verify <folder> restored-001 001. Nothing was checked.")
            found = recovered(root, extra[0], extra[1])
            print("DRIFTLOCK RECOVERY: " + found)
            return 0 if found == "INTACT" else 3
        if len(extra) > 2 or (verb != "restore" and len(extra) > 1):
            raise Stop("Name one recovery point.")
        point = choose(root, extra[0] if extra else None)
        listed = check(point)
        if verb == "verify":
            if listed is None:
                print("Point " + point.name + ": files or folders are missing, changed or extra. Do not rely on it.")
                print("DRIFTLOCK RECOVERY: DAMAGED")
                return 3
            print("Point " + point.name + ": every one of its " + str(len(listed)) + " file(s) is present "
                  "and unchanged.")
            show("It holds", sorted(listed))
            print("Intact means the copy itself is sound. It does not mean it holds the files the next "
                  "change will touch, or their current versions. Use covers for that.")
            print("DRIFTLOCK RECOVERY: INTACT")
            return 0
        if listed is None:
            raise Stop("That recovery point is damaged or incomplete. Nothing was changed.")
        code = reviewed(root, point, listed)
        if verb == "preview":
            print("Compared with point " + point.name + ":")
            report(compare(root, listed))
            print("Previewed as " + code + ". The code records this project's location, the point and the "
                  "point's saved contents. It does not record the project's current files, and it is never "
                  "the owner's yes.")
            print("Nothing was changed. DRIFTLOCK RECOVERY: PREVIEW")
            return 0
        if len(extra) != 2:
            raise Stop("Show the preview first, then name the point and the code that preview printed. "
                       "Nothing was written.")
        if extra[1] != code:
            raise Stop("This is not what was previewed: the project's location, the point or the point's "
                       "saved contents differ. Show a fresh preview and ask again. Nothing was written.")
        # The comparison is made before anything is written, so a failure here leaves no folder.
        found = compare(root, listed)
        made = recover(root, point, listed)
        print("Put the " + str(len(listed)) + " file(s) of point " + point.name + " in " + root.name
              + "-recovery/" + made + "/files, beside the project.")
        print("Compared with the project as it was just before:")
        report(found)
        print("No project file was changed, replaced or deleted. Putting a recovered file back into the "
              "project is a separate change that needs the owner's yes for that exact file. Run verify "
              "with " + made + " and " + point.name + " immediately before using anything from it.")
        print("DRIFTLOCK RECOVERY: RECOVERED " + made)
        return 0
    except Stop as stop:
        print(str(stop) if str(stop) != "DAMAGED" else "That recovery point is damaged.")
        print("DRIFTLOCK RECOVERY: STOPPED")
        return 2
    except (OSError, UnicodeError, RecursionError):
        print("Something could not be read or written safely.")
        print("DRIFTLOCK RECOVERY: STOPPED")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
