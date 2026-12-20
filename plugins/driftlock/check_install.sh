#!/bin/sh
# Checks that an installed copy of the DriftLock add-on is complete and unchanged.
#
#   sh check_install.sh [folder]
#
# The folder is the add-on's install folder (the one holding this file); it is the default.
# Every file named in INSTALL_MANIFEST.txt must be there and must have the content the release
# was built with. Line endings are ignored, so a copy fetched on Windows compares the same.
# It ends one of three ways. It reads only; it changes nothing.
#   "DRIFTLOCK INSTALL CHECK: PASS ..."      exit 0  the copy is complete
#   "DRIFTLOCK INSTALL CHECK: FAIL"          exit 1  the copy is damaged; the reasons follow
#   "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"  exit 2  the check could not be done (no program
#       to hash with, hashing that failed, or a file that is there but may not be read).
#       That is not damage.

root=${1:-$(dirname "$0")}
manifest="$root/INSTALL_MANIFEST.txt"
if command -v sha256sum >/dev/null 2>&1; then
    hasher() { sha256sum; }
elif command -v shasum >/dev/null 2>&1; then
    hasher() { shasum -a 256; }
else
    echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"
    echo "  no sha256sum or shasum program to check with"
    exit 2
fi
# A plain sh pipeline only reports the last program's status. File descriptor 3
# goes to the capture, bypassing the hash input. Write the marker only after tr
# succeeded, before its pipe closes and the hasher emits the digest. This also
# preserves trailing newlines and NUL bytes without writing a temporary file.
digest() {
    report=$(
        {
            { tr -d '\r' < "$1" && printf 'read-ok ' >&3; } | hasher
        } 3>&1 2>/dev/null
    ) || return 1
    case "$report" in
        'read-ok '*) got=${report#'read-ok '} ;;
        *) return 1 ;;
    esac
    # Both tools can mark stdin as text ("  -") or binary (" *-").
    # Remove only that suffix. Never shorten a malformed digest to 64 bytes.
    case "$got" in
        *'  -'|*' *-') got=${got%???} ;;
    esac
    case "$got" in
        *[!0-9a-f]*|"") return 1 ;;
    esac
    [ ${#got} -eq 64 ]
}
if [ ! -f "$manifest" ]; then
    echo "DRIFTLOCK INSTALL CHECK: FAIL"
    echo "  INSTALL_MANIFEST.txt is missing"
    exit 1
fi
if ! ( : < "$manifest" ) 2>/dev/null; then
    echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"
    echo "  INSTALL_MANIFEST.txt is there but may not be read"
    exit 2
fi

bad=""
unsure=""
names=""
first=1
expected=""
seen=0
cr=$(printf '\r')
nl='
'
while IFS= read -r line || [ -n "$line" ]; do
    line=${line%"$cr"}
    if [ "$first" = 1 ]; then
        first=0
        case "$line" in
            "files "*) expected=${line#files }; continue ;;
        esac
    fi
    want=${line%%'  '*}
    name=${line#*'  '}
    case "$want" in
        *[!0-9a-f]*|"") bad="$bad  a line of the list cannot be read$nl"; continue ;;
    esac
    if [ ${#want} -ne 64 ] || [ "$name" = "$line" ]; then
        bad="$bad  a line of the list cannot be read$nl"
        continue
    fi
    case "$name" in
        ''|[[:space:]]*) bad="$bad  a line of the list cannot be read$nl"; continue ;;
        /*|*..*|*\\*) bad="$bad  a name in the list is not a plain path: $name$nl"; continue ;;
    esac
    case "$nl$names" in
        *"$nl$name$nl"*) bad="$bad  named twice in the list: $name$nl"; continue ;;
    esac
    names="$names$name$nl"
    seen=$((seen + 1))
    if [ ! -f "$root/$name" ]; then
        bad="$bad  missing: $name$nl"
        continue
    fi
    if ! ( : < "$root/$name" ) 2>/dev/null; then
        unsure="$unsure  there but may not be read: $name$nl"
        continue
    fi
    if ! digest "$root/$name"; then
        unsure="$unsure  could not be hashed: $name$nl"
        continue
    fi
    if [ "$got" != "$want" ]; then
        bad="$bad  not the released content: $name$nl"
    fi
done < "$manifest"

if [ -z "$expected" ] || [ "$expected" != "$seen" ] || [ "$seen" -lt 1 ]; then
    bad="$bad  the list names $seen files but says it should name '${expected}'$nl"
fi
if [ -n "$bad" ]; then
    echo "DRIFTLOCK INSTALL CHECK: FAIL"
    printf '%s' "$bad$unsure"
    exit 1
fi
if [ -n "$unsure" ]; then
    echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"
    printf '%s' "$unsure"
    exit 2
fi
echo "DRIFTLOCK INSTALL CHECK: PASS ($seen files)"
exit 0
