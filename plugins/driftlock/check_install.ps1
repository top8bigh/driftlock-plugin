# Checks that an installed copy of the DriftLock add-on is complete and unchanged.
# The same check as check_install.sh, for PowerShell.
#
# Give it the add-on's install folder (the one holding this file). Every file named in
# INSTALL_MANIFEST.txt must be there and must have the content the release was built with.
# Only CRLF is normalized to LF. It ends one of three ways: a line starting
# "DRIFTLOCK INSTALL CHECK: PASS" (exit 0); "DRIFTLOCK INSTALL CHECK: FAIL" and the reasons
# (exit 1, the copy is damaged); or "DRIFTLOCK INSTALL CHECK: NOT VERIFIED" (exit 2, a file is
# there but may not be read, which is not damage). It reads only; it changes nothing, and
# running it this way needs no change to any PowerShell setting:
#
#   powershell -NoProfile -Command "& ([scriptblock]::Create((Get-Content -Raw -LiteralPath '<folder>\check_install.ps1'))) '<folder>'"
param([Parameter(Mandatory = $true)][string]$Root)

# Windows PowerShell can inherit a module search path from a different shell.
# Hash the normalized bytes directly, without module discovery or a settings change.
function Get-DriftLockDigest([byte[]]$Bytes) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        return [BitConverter]::ToString($sha.ComputeHash($Bytes)).Replace('-', '').ToLowerInvariant()
    } finally {
        $sha.Dispose()
    }
}

$bad = New-Object System.Collections.Generic.List[string]
$unsure = New-Object System.Collections.Generic.List[string]
$names = New-Object System.Collections.Generic.HashSet[string]
$lines = $null
$manifest = Join-Path $Root 'INSTALL_MANIFEST.txt'
$expected = $null
$seen = 0
# The release builder inserts the complete allowlist, independently of the local list.
$inventory = '.claude-plugin/plugin.json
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
skills/start-project/template/START_WITH_AI.md' -split '\r?\n'
$remaining = [System.Collections.Generic.HashSet[string]]::new([string[]]$inventory)
$allowed = @($inventory) + 'INSTALL_MANIFEST.txt'
function Test-DriftLockDirectory([string]$dir, [string]$prefix) {
    foreach ($entry in Get-ChildItem -Force -LiteralPath $dir -ErrorAction Stop) {
        $path = $prefix + $entry.Name
        if (($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $entry.LinkType) {
            throw 'Linked item'
        }
        if ($path -ceq '.in_use' -and $entry.PSIsContainer) {
            foreach ($marker in Get-ChildItem -Force -LiteralPath $entry.FullName -ErrorAction Stop) {
                if (($marker.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $marker.LinkType) {
                    throw 'Linked process marker'
                }
                if ($marker.PSIsContainer -or $marker.Name -cnotmatch '\A[0-9]{1,10}\z' -or $marker.Length -gt 1024) {
                    $bad.Add('Unexpected cache entry')
                }
            }
            continue
        }
        if ($entry.PSIsContainer) {
            if (-not ($inventory | Where-Object { $_.StartsWith($path + '/', [StringComparison]::Ordinal) })) {
                $bad.Add('Unlisted directory')
            } else {
                Test-DriftLockDirectory $entry.FullName ($path + '/')
            }
        } elseif ($allowed -cnotcontains $path) {
            $bad.Add('Unlisted file')
        }
    }
}
try {
    $base = Get-Item -Force -LiteralPath $Root -ErrorAction Stop
    if ($base.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Linked root' }
    Test-DriftLockDirectory $base.FullName ''
} catch {
    'DRIFTLOCK INSTALL CHECK: NOT VERIFIED'
    exit 2
}
if (-not (Test-Path -LiteralPath $manifest -PathType Leaf)) {
    $bad.Add('INSTALL_MANIFEST.txt is missing')
} else {
    try {
        $raw = [IO.File]::ReadAllText($manifest).Replace("`r`n", "`n")
        if ($raw.Contains("`r")) { $bad.Add('Stray carriage return in manifest') }
        if ($raw.EndsWith("`n")) { $raw = $raw.Substring(0, $raw.Length - 1) }
        $lines = $raw.Split([char]10)
    }
    catch { $unsure.Add('INSTALL_MANIFEST.txt is there but may not be read') }
}
if ($null -ne $lines) {
    $first = $true
    foreach ($line in $lines) {
        if ($first) {
            $first = $false
            if ($line -cmatch '^files (\d+)$') { $expected = [int]$Matches[1]; continue }
        }
        if ($line -cnotmatch '^([0-9a-f]{64})  (\S.*)$') { $bad.Add('a line of the list cannot be read'); continue }
        $want = $Matches[1]
        $name = $Matches[2]
        if ($name.StartsWith('/') -or $name.Contains('..') -or $name.Contains('\')) {
            $bad.Add("a name in the list is not a plain path: $name"); continue
        }
        if (-not $remaining.Remove($name)) { $bad.Add('Unexpected or duplicate file'); continue }
        if (-not $names.Add($name)) { $bad.Add("named twice in the list: $name"); continue }
        $seen++
        $path = Join-Path $Root $name
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { $bad.Add("missing: $name"); continue }
        try {
            # Latin-1 maps bytes one-to-one, including non-UTF8 input.
            $encoding = [Text.Encoding]::GetEncoding(28591)
            $text = $encoding.GetString([IO.File]::ReadAllBytes($path)).Replace("`r`n", "`n")
            if ($text.Contains("`r")) { $bad.Add("stray carriage return: $name"); continue }
            $bytes = $encoding.GetBytes($text)
        } catch {
            $unsure.Add("there but may not be read: $name"); continue
        }
        # Hashing that fails, or gives back something that is not a digest, is a check that
        # could not be done, never a damaged file.
        $got = $null
        try {
            $got = [string](Get-DriftLockDigest $bytes)
        } catch {
            $got = $null
        }
        if ($got -cnotmatch '^[0-9a-f]{64}$') { $unsure.Add("could not be hashed: $name"); continue }
        if ($got -cne $want) { $bad.Add("not the released content: $name") }
    }
    if ($remaining.Count -ne 0) { $bad.Add("Incomplete release inventory") }
    if ($null -eq $expected -or $expected -ne $seen -or $seen -lt 1) {
        $bad.Add("the list names $seen files but says it should name '$expected'")
    }
}
if ($bad.Count -gt 0) {
    'DRIFTLOCK INSTALL CHECK: FAIL'
    @($bad) + @($unsure) | ForEach-Object { "  $_" }
    exit 1
}
if ($unsure.Count -gt 0) {
    'DRIFTLOCK INSTALL CHECK: NOT VERIFIED'
    $unsure | ForEach-Object { "  $_" }
    exit 2
}
"DRIFTLOCK INSTALL CHECK: PASS ($seen files)"
exit 0
