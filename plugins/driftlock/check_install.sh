#!/bin/sh
# Checks that an installed copy of the DriftLock add-on is complete and unchanged.
#
#   sh check_install.sh [folder]
#
# The folder is the add-on's install folder (the one holding this file); it is the default.
# Every file named in INSTALL_MANIFEST.txt must be there and must have the content the release
# was built with. Only CRLF pairs are normalized to LF.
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
# Git Bash can inherit a Windows PATH with System32 before its own tools.
# Windows FIND searches text. Use the shell's own file walker on these hosts.
case "$(uname -s 2>/dev/null)" in
    MSYS*|MINGW*|CYGWIN*)
        if [ -x /usr/bin/find.exe ]; then
            find() { /usr/bin/find.exe "$@"; }
        fi ;;
esac
for tool in find od awk; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"
        exit 2
    fi
done
# This sorted list comes from the release builder, independently of the local list.
inventory='.claude-plugin/plugin.json
FRIENDS_AND_FAMILY_SETUP.md
GUIDE.md
LICENSE
README.md
check_install.ps1
check_install.sh
skills/engineering-loop/AGENTIC_ENGINEERING_LOOP.md
skills/engineering-loop/PROJECT_OPERATING_FRAMEWORK.md
skills/engineering-loop/REVIEWER_BRIEF.md
skills/engineering-loop/SKILL.md
skills/engineering-loop/spine/README.md
skills/engineering-loop/spine/REQUEST_TEMPLATE.md
skills/engineering-loop/spine/REVIEWER_BRIEF.md
skills/engineering-loop/spine/REVIEW_STANDARDS.md
skills/engineering-loop/spine/ask_reviewer.py
skills/new-verify-skill/SKILL.md
skills/operating-framework/PROJECT_OPERATING_FRAMEWORK.md
skills/operating-framework/SKILL.md
skills/operating-framework/gate.py
skills/owner-update/SKILL.md
skills/project-health/SKILL.md
skills/project-health/evidence.py
skills/project-health/health.py
skills/project-health/inventory.py
skills/prove-it/SKILL.md
skills/recovery-copy/SKILL.md
skills/recovery-copy/recover.py
skills/reviewer-brief/REVIEWER_BRIEF.md
skills/reviewer-brief/REVIEW_STANDARDS.md
skills/reviewer-brief/SKILL.md
skills/start-project/SETUP.md
skills/start-project/SKILL.md
skills/start-project/create_project.py
skills/start-project/template/AGENTIC_ENGINEERING_LOOP.md
skills/start-project/template/AGENTS.md
skills/start-project/template/AGENT_SESSION_PROMPTS.md
skills/start-project/template/AIPOS.md
skills/start-project/template/BATCH_LOG.md
skills/start-project/template/CLAUDE.md
skills/start-project/template/DECISIONS.md
skills/start-project/template/OPEN_QUESTIONS.md
skills/start-project/template/PROJECT_OPERATING_FRAMEWORK.md
skills/start-project/template/REPO_SPINE_STARTER.md
skills/start-project/template/REVIEWER_BRIEF.md
skills/start-project/template/REVIEW_NOTES.md
skills/start-project/template/ROADMAP.md
skills/start-project/template/SOUL.md
skills/start-project/template/START_WITH_AI.md'
export LC_ALL=C
if [ -L "$root" ] || [ -L "$manifest" ]; then
    echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"
    exit 2
fi
# Reject links before descending and reject every unlisted file or directory.
unsafe=$(cd "$root" && find . ! -type d ! \( -type f -links 1 \) -print) || {
    echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"; exit 2
}
if [ -n "$unsafe" ]; then echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"; exit 2; fi
bad_marker() { echo "DRIFTLOCK INSTALL CHECK: FAIL"; echo "  Unexpected cache entry"; exit 1; }
if [ -e "$root/.in_use" ]; then
    if [ ! -d "$root/.in_use" ]; then bad_marker; fi
    for marker in "$root"/.in_use/* "$root"/.in_use/.[!.]* "$root"/.in_use/..?*; do
        [ -e "$marker" ] || continue
        pid=${marker##*/}
        case "$pid" in
            *[!0-9]*|???????????*) bad_marker ;;
        esac
        if [ ! -f "$marker" ]; then bad_marker; fi
        large=$(find "$marker" -size +1024c -print) || {
            echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"; exit 2
        }
        if [ -n "$large" ]; then bad_marker; fi
    done
fi
entries=$(cd "$root" && find . -path './.in_use' -prune -o -print) || {
    echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"; exit 2
}
if printf '%s\n' "$entries" | awk -v list="$inventory" '
    BEGIN {
        count = split(list, a, "\n")
        allow["."] = allow["./INSTALL_MANIFEST.txt"] = 1
        for (i=1; i<=count; i++) {
            p = "./" a[i]
            do { allow[p] = 1 } while (sub(/\/[^/]+$/, "", p))
        }
    }
    !($0 in allow) || seen[$0]++ { exit 7 }
'; then
    :
elif [ "$?" -eq 7 ]; then
    echo "DRIFTLOCK INSTALL CHECK: FAIL"
    echo "  unexpected inventory"; exit 1
else
    echo "DRIFTLOCK INSTALL CHECK: NOT VERIFIED"
    exit 2
fi
# Work byte by byte. A successful od supplies the final sentinel.
normalize() {
    { od -An -tu1 -v < "$1" && printf 'end\n'; } | awk -v list="${2:-0}" '
        $0 == "end" { done=1; next }
        { for (i=1; i<=NF; i++) {
            # A shell variable cannot hold a NUL. Never silently drop one
            # from the list. Payloads are streamed directly to the hasher.
            if (list && $i == 0) { bad=1; continue }
            if (cr && $i != 10) bad=1
            cr=($i == 13)
            if (!cr) printf "%c", $i
        }}
        END { if (!done) exit 1; if (cr || bad) exit 9 }
    '
}
# A plain sh pipeline only reports the last program's status. File descriptor 3
# goes to the capture, bypassing the hash input. Write the marker only after normalization
# succeeded, before its pipe closes and the hasher emits the digest. This also
# preserves trailing newlines and NUL bytes without writing a temporary file.
digest() {
    report=$(
        {
            { normalize "$1"; case $? in
                0) printf 'read-ok ' >&3 ;;
                9) printf 'bad-cr ' >&3 ;;
            esac; } | hasher
        } 3>&1 2>/dev/null
    ) || return 1
    case "$report" in
        'bad-cr '*) got=invalid; return 0 ;;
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
# Opening a file proves nothing about the subsequent read. Read the list
# once and require the same end-of-input signal used for file contents.
# The last dot keeps command substitution from stripping blank lines.
if listing=$(normalize "$manifest" 1 2>/dev/null && printf .); then
    listing=${listing%.}
elif [ "$?" -eq 9 ]; then
    echo "DRIFTLOCK INSTALL CHECK: FAIL"
    echo "  invalid bytes in INSTALL_MANIFEST.txt"
    exit 1
else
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
nl='
'
# The here-document supplies the last newline. Strip at most one.
while IFS= read -r line; do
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
    case "${nl}${inventory}${nl}" in
        *"${nl}${name}${nl}"*) ;;
        *) bad="$bad  unlisted file${nl}"; continue ;;
    esac
    case "${nl}$names" in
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
done <<DRIFTLOCK_LIST
${listing%"$nl"}
DRIFTLOCK_LIST

if [ "$names" != "$inventory$nl" ]; then bad="$bad  incomplete release inventory$nl"; fi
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
