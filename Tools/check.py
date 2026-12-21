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
    data = node.read_bytes().replace(b"\r\n", b"\n")
    if b"\r" in data:
        raise Damaged()
    return data


def verify(root):
    manifest = read_file(root, "INSTALL_MANIFEST.txt").decode("utf-8").splitlines()
    if not manifest or manifest[0] != "files " + str(len(manifest) - 1) or len(manifest) < 2:
        raise Damaged()
    seen = set()
    released = []
    names = set()
    for line in manifest[1:]:
        match = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
        if not match:
            raise Damaged()
        digest, name = match.groups()
        if name.casefold() in seen:
            raise Damaged()
        seen.add(name.casefold())
        names.add(name)
        if name not in ("SOURCE.txt", "Tools/check.py"):
            released.append(line)
        data = read_file(root, name)
        if not data.strip() or hashlib.sha256(data).hexdigest() != digest:
            raise Damaged()
    # The compiler fixes the inventory and hashes independently of the local list.
    # The verifier itself and the source receipt are covered by the trusted host.
    anchored = ("\n".join(sorted(released)) + "\n").encode()
    if (not {"SOURCE.txt", "Tools/check.py"} <= names or
            hashlib.sha256(anchored).hexdigest() != "0e733577ed34de04317a051572514e7e32b7a64698098672d7213bb936767dc7"):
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
                if rel not in names | {"INSTALL_MANIFEST.txt"}:
                    raise Damaged()
    inventory(root)
    if actual != seen | {"install_manifest.txt"}:
        raise Damaged()


def main():
    try:
        # Verify exactly the selected root. Resolving a linked checker first
        # would silently switch to the release at the other end of the link.
        root = Path.cwd()
        if Path(__file__).absolute() != root / "Tools/check.py":
            raise Damaged()
        for folder in (root, *root.parents):
            info = folder.lstat()
            if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise Damaged()
        read_file(root, "Tools/check.py")
        verify(root)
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
