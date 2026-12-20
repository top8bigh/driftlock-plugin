# Checks that an installed copy of the DriftLock add-on is complete and unchanged.
# The same check as check_install.sh, for PowerShell.
#
# Give it the add-on's install folder (the one holding this file). Every file named in
# INSTALL_MANIFEST.txt must be there and must have the content the release was built with.
# Line endings are ignored. It ends one of three ways: a line starting
# "DRIFTLOCK INSTALL CHECK: PASS" (exit 0); "DRIFTLOCK INSTALL CHECK: FAIL" and the reasons
# (exit 1, the copy is damaged); or "DRIFTLOCK INSTALL CHECK: NOT VERIFIED" (exit 2, a file is
# there but may not be read, which is not damage). It reads only; it changes nothing, and
# running it this way needs no change to any PowerShell setting:
#
#   powershell -NoProfile -Command "& ([scriptblock]::Create((Get-Content -Raw -LiteralPath '<folder>\check_install.ps1'))) '<folder>'"
param([Parameter(Mandatory = $true)][string]$Root)

$bad = New-Object System.Collections.Generic.List[string]
$unsure = New-Object System.Collections.Generic.List[string]
$names = New-Object System.Collections.Generic.HashSet[string]
$lines = $null
$manifest = Join-Path $Root 'INSTALL_MANIFEST.txt'
$expected = $null
$seen = 0
if (-not (Test-Path -LiteralPath $manifest -PathType Leaf)) {
    $bad.Add('INSTALL_MANIFEST.txt is missing')
} else {
    try { $lines = [System.IO.File]::ReadAllLines($manifest) }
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
        if (-not $names.Add($name)) { $bad.Add("named twice in the list: $name"); continue }
        $seen++
        $path = Join-Path $Root $name
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { $bad.Add("missing: $name"); continue }
        try {
            $bytes = [byte[]]@([System.IO.File]::ReadAllBytes($path) -ne 13)
        } catch {
            $unsure.Add("there but may not be read: $name"); continue
        }
        # Hashing that fails, or gives back something that is not a digest, is a check that
        # could not be done, never a damaged file.
        $got = $null
        try {
            $stream = New-Object System.IO.MemoryStream(, $bytes)
            $got = ([string](Get-FileHash -InputStream $stream -Algorithm SHA256 -ErrorAction Stop).Hash).ToLowerInvariant()
        } catch {
            $got = $null
        }
        if ($got -cnotmatch '^[0-9a-f]{64}$') { $unsure.Add("could not be hashed: $name"); continue }
        if ($got -cne $want) { $bad.Add("not the released content: $name") }
    }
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
