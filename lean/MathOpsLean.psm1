<#
============================================================
MathOpsLean.psm1 (se-math-ops) - Shared functions for Lean runs
============================================================
Updated: 2026-12-07
FOR: Windows PowerShell 5.1 and PowerShell 7 (Windows, macOS, Linux).

WHAT: Workspace preflight against the tracked pin list, disk-space
      planning, step execution with logs, checksums, timing and memory
      sampling, resumable step state, and JSON evidence writing.

      Used by Invoke-MathlibVerification.ps1 and
      Invoke-MathlibDependencies.ps1. Nothing here installs software,
      clones repositories or runs Git. Executables run only through
      Invoke-MathOpsStep, which the runners call only with -Execute.
============================================================
#>

Set-StrictMode -Version 3.0

$script:Utf8 = New-Object System.Text.UTF8Encoding $false

# === RESOURCE ESTIMATES ===
# WHY: Disk preflight needs numbers before anything runs. These are
#      ESTIMATES (not measured here); replace them with measured values
#      from the first run's evidence (each step records disk use).
$script:EstimatesGB = @{
    Toolchain       = 3.0   # elan toolchain v4.37.0-rc2, unpacked
    CachedArtifacts = 12.0  # Tier A: cache download (~3) + unpacked .lake (~8) + packages
    SourceBuild     = 12.0  # Tier C: packages + full .lake build output
    Export          = 10.0  # Tier D: lean4export text file
    Evidence        = 0.5   # logs, axiom audit, artifact listings
    Dependencies    = 3.0   # dependency extraction output (JSONL)
}

function Get-MathOpsEstimates { return $script:EstimatesGB.Clone() }

# === SMALL HELPERS ===

function Get-UtcStamp {
    return [DateTime]::UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ")
}

function New-MathOpsRunId {
    return [DateTime]::UtcNow.ToString("yyyyMMddTHHmmssZ")
}

function Write-MathOpsText {
    param([Parameter(Mandatory)] [string] $Path, [Parameter(Mandatory)] [AllowEmptyString()] [string] $Text)
    $dir = Split-Path -Parent $Path
    if ($dir -and -not (Test-Path -LiteralPath $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
    [System.IO.File]::WriteAllText($Path, $Text, $script:Utf8)
}

function Write-MathOpsJson {
    param([Parameter(Mandatory)] [string] $Path, [Parameter(Mandatory)] $Value)
    Write-MathOpsText -Path $Path -Text (($Value | ConvertTo-Json -Depth 12) + "`n")
}

function Read-MathOpsJson {
    param([Parameter(Mandatory)] [string] $Path)
    return ([System.IO.File]::ReadAllText($Path, $script:Utf8) | ConvertFrom-Json)
}

function Get-MathOpsSha256 {
    param([Parameter(Mandatory)] [string] $Path)
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function ConvertTo-Hex([byte[]] $Bytes) {
    return ([System.BitConverter]::ToString($Bytes)).Replace("-", "").ToLowerInvariant()
}

function Get-GitBlobSha1 {
    <# Git's object id for a file's bytes, without running Git. #>
    param([Parameter(Mandatory)] [string] $Path)
    $bytes = [System.IO.File]::ReadAllBytes($Path)
    $header = [System.Text.Encoding]::ASCII.GetBytes("blob $($bytes.Length)`0")
    $sha1 = [System.Security.Cryptography.SHA1]::Create()
    try {
        [void] $sha1.TransformBlock($header, 0, $header.Length, $null, 0)
        [void] $sha1.TransformFinalBlock($bytes, 0, $bytes.Length)
        return ConvertTo-Hex $sha1.Hash
    }
    finally { $sha1.Dispose() }
}

function ConvertTo-MathOpsDisplayPath {
    <# Replace the home directory with ~ so evidence does not carry user names. #>
    param([string] $Path)
    if (-not $Path) { return $Path }
    $home_ = [Environment]::GetFolderPath("UserProfile")
    if ($home_ -and $Path.StartsWith($home_, [StringComparison]::OrdinalIgnoreCase)) {
        return "~" + $Path.Substring($home_.Length).Replace("\", "/")
    }
    return $Path.Replace("\", "/")
}

function ConvertTo-ArgumentString {
    <# Quote arguments for Start-Process (5.1 joins ArgumentList without quoting). #>
    param([string[]] $Arguments)
    $quoted = foreach ($a in $Arguments) {
        if ($a -eq "") { '""' }
        elseif ($a -match '[\s"]') { '"' + ($a -replace '(\\*)"', '$1$1\"' -replace '(\\+)$', '$1$1') + '"' }
        else { $a }
    }
    return ($quoted -join " ")
}

function Test-IsUnder {
    param([string] $Child, [string] $Parent)
    $c = [System.IO.Path]::GetFullPath($Child).TrimEnd("\", "/") + [System.IO.Path]::DirectorySeparatorChar
    $p = [System.IO.Path]::GetFullPath($Parent).TrimEnd("\", "/") + [System.IO.Path]::DirectorySeparatorChar
    return $c.StartsWith($p, [StringComparison]::OrdinalIgnoreCase)
}

# === CORPUS CONTEXT (from the tracked pin list) ===

function Get-MathOpsContext {
    <#
    Read the pin list for a corpus version. The pin list is the reference
    for what the workspace must contain: path, size and Git blob id of every
    pinned file, and the revision.
    #>
    param(
        [Parameter(Mandatory)] [string] $RepoRoot,
        [string] $CorpusId = "mathlib",
        [Parameter(Mandatory)] [string] $CorpusVersion
    )
    $pinsPath = Join-Path $RepoRoot "corpus/manifests/$CorpusId/$CorpusVersion.pins.tsv"
    if (-not (Test-Path -LiteralPath $pinsPath)) {
        throw "Pin list not found: $pinsPath"
    }
    $header = @{}
    $pins = New-Object System.Collections.Generic.List[object]
    $sawColumns = $false
    foreach ($line in [System.IO.File]::ReadAllLines($pinsPath, $script:Utf8)) {
        if ($line.StartsWith("#")) {
            $kv = $line.Substring(1).Trim().Split("=", 2)
            if ($kv.Length -eq 2) { $header[$kv[0]] = $kv[1] }
            continue
        }
        if (-not $sawColumns) { $sawColumns = $true; continue }
        if (-not $line) { continue }
        $f = $line.Split("`t")
        $pins.Add([pscustomobject]@{ Path = $f[0]; Role = $f[1]; Bytes = [long] $f[2]; Blob = $f[3] })
    }
    if (-not $header.ContainsKey("revision")) { throw "Pin list has no revision: $pinsPath" }
    $toolchainPin = $pins | Where-Object { $_.Path -eq "lean-toolchain" } | Select-Object -First 1
    return [pscustomobject]@{
        RepoRoot      = (Resolve-Path -LiteralPath $RepoRoot).Path
        CorpusId      = $CorpusId
        CorpusVersion = $CorpusVersion
        Revision      = $header["revision"]
        PinsPath      = $pinsPath
        PinsSha256    = Get-MathOpsSha256 $pinsPath
        Pins          = $pins
        HasToolchainPin = [bool] $toolchainPin
    }
}

# === WORKSPACE PREFLIGHT (reads files only; runs nothing) ===

function Get-GitHeadRevision {
    <# Resolve HEAD by reading .git files. Returns $null if not resolvable. #>
    param([Parameter(Mandatory)] [string] $Workspace)
    $gitDir = Join-Path $Workspace ".git"
    if (-not (Test-Path -LiteralPath $gitDir -PathType Container)) { return $null }
    $headFile = Join-Path $gitDir "HEAD"
    if (-not (Test-Path -LiteralPath $headFile)) { return $null }
    $head = ([System.IO.File]::ReadAllText($headFile)).Trim()
    if ($head -match '^[0-9a-f]{40}$') { return $head }
    if ($head -match '^ref:\s*(\S+)$') {
        $ref = $Matches[1]
        $loose = Join-Path $gitDir $ref
        if (Test-Path -LiteralPath $loose) { return ([System.IO.File]::ReadAllText($loose)).Trim() }
        $packed = Join-Path $gitDir "packed-refs"
        if (Test-Path -LiteralPath $packed) {
            foreach ($l in [System.IO.File]::ReadAllLines($packed)) {
                if ($l -match "^([0-9a-f]{40}) $([regex]::Escape($ref))$") { return $Matches[1] }
            }
        }
    }
    return $null
}

function Test-MathOpsWorkspace {
    <#
    Check a workspace against the pin list without running anything:
    HEAD is the pinned revision, every pinned file has the pinned size and
    Git blob id, and no unpinned .lean file sits under the library roots.
    #>
    param(
        [Parameter(Mandatory)] $Context,
        [Parameter(Mandatory)] [string] $Workspace,
        [string[]] $LibraryRoots = @("Mathlib", "Archive", "Counterexamples"),
        [switch] $RequireNoBuild
    )
    $problems = New-Object System.Collections.Generic.List[string]
    $notes = New-Object System.Collections.Generic.List[string]
    $result = [ordered]@{
        path = ConvertTo-MathOpsDisplayPath $Workspace
        exists = $false
        head_revision = $null
        revision_matches = $false
        pinned_files = $Context.Pins.Count
        pinned_files_matching = 0
        mismatched = @()
        missing = @()
        unpinned_lean_files = @()
        build_inputs_sha256 = [ordered]@{}
        existing_build_output = $false
        ok = $false
        problems = @()
        notes = @()
    }
    if (-not (Test-Path -LiteralPath $Workspace -PathType Container)) {
        $problems.Add("workspace not found")
        $result.problems = $problems.ToArray()
        return [pscustomobject] $result
    }
    $result.exists = $true
    if (Test-IsUnder $Workspace $Context.RepoRoot) {
        $problems.Add("workspace is inside the Math Ops repository; use a folder outside it")
    }
    $head = Get-GitHeadRevision $Workspace
    $result.head_revision = $head
    if (-not $head) { $problems.Add("no readable .git HEAD (expected a clone checked out at the pinned revision)") }
    elseif ($head -ne $Context.Revision) { $problems.Add("HEAD is $head, pinned revision is $($Context.Revision)") }
    else { $result.revision_matches = $true }

    $mismatched = New-Object System.Collections.Generic.List[string]
    $missing = New-Object System.Collections.Generic.List[string]
    $pinned = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::Ordinal)
    $matching = 0
    foreach ($pin in $Context.Pins) {
        [void] $pinned.Add($pin.Path)
        $file = Join-Path $Workspace $pin.Path
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { $missing.Add($pin.Path); continue }
        $len = (Get-Item -LiteralPath $file).Length
        if ($len -ne $pin.Bytes -or (Get-GitBlobSha1 $file) -ne $pin.Blob) { $mismatched.Add($pin.Path); continue }
        $matching++
    }
    $result.pinned_files_matching = $matching
    $result.mismatched = @($mismatched | Select-Object -First 50)
    $result.missing = @($missing | Select-Object -First 50)
    if ($missing.Count) { $problems.Add("$($missing.Count) pinned files missing") }
    if ($mismatched.Count) {
        $problems.Add("$($mismatched.Count) pinned files differ from the pins")
        $notes.Add("If every .lean file differs, the clone probably converted line endings; clone with: git -c core.autocrlf=false clone ...")
    }

    $extra = New-Object System.Collections.Generic.List[string]
    $root = [System.IO.Path]::GetFullPath($Workspace).TrimEnd("\", "/")
    foreach ($lib in $LibraryRoots) {
        $dir = Join-Path $Workspace $lib
        if (-not (Test-Path -LiteralPath $dir)) { continue }
        foreach ($f in Get-ChildItem -LiteralPath $dir -Recurse -File -Filter "*.lean") {
            $rel = $f.FullName.Substring($root.Length + 1).Replace("\", "/")
            if (-not $pinned.Contains($rel)) { $extra.Add($rel) }
        }
    }
    $result.unpinned_lean_files = @($extra | Select-Object -First 50)
    if ($extra.Count) { $problems.Add("$($extra.Count) unpinned .lean files under the library roots") }

    # WHY: lakefile.lean is outside our pins but enters Mathlib's cache key.
    foreach ($name in @("lakefile.lean", "lean-toolchain", "lake-manifest.json")) {
        $file = Join-Path $Workspace $name
        if (Test-Path -LiteralPath $file) { $result.build_inputs_sha256[$name] = Get-MathOpsSha256 $file }
    }
    $build = Join-Path $Workspace ".lake/build"
    $result.existing_build_output = [bool] (Test-Path -LiteralPath $build)
    if ($RequireNoBuild -and $result.existing_build_output) {
        $problems.Add(".lake/build already exists; a source rebuild needs a clone with no build output")
    }
    $result.problems = $problems.ToArray()
    $result.notes = $notes.ToArray()
    $result.ok = ($problems.Count -eq 0)
    return [pscustomobject] $result
}

# === TOOLS AND HOST ===

function Get-ElanHome {
    if ($env:ELAN_HOME) { return $env:ELAN_HOME }
    return (Join-Path ([Environment]::GetFolderPath("UserProfile")) ".elan")
}

function Get-ToolchainDirectory {
    <# elan's folder for a toolchain such as leanprover/lean4:v4.37.0-rc2. #>
    param([Parameter(Mandatory)] [string] $Toolchain)
    $name = $Toolchain.Replace("/", "--").Replace(":", "---")
    return (Join-Path (Join-Path (Get-ElanHome) "toolchains") $name)
}

function Get-MathOpsTool {
    param([Parameter(Mandatory)] [string] $Name)
    $cmd = Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { return $cmd.Source }
    return $null
}

function Get-MathOpsHost {
    $info = [ordered]@{
        os = [System.Environment]::OSVersion.VersionString
        powershell = $PSVersionTable.PSVersion.ToString()
        logical_processors = [Environment]::ProcessorCount
        memory_bytes = $null
    }
    try {
        if (($PSVersionTable.PSVersion.Major -lt 6) -or $IsWindows) {
            $info.memory_bytes = [long] (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory
        }
        elseif (Test-Path "/proc/meminfo") {
            $kb = (Select-String -Path "/proc/meminfo" -Pattern '^MemTotal:\s+(\d+)').Matches[0].Groups[1].Value
            $info.memory_bytes = [long] $kb * 1024
        }
    }
    catch { $info.memory_bytes = $null }
    return [pscustomobject] $info
}

# === DISK PLANNING ===

function Get-FreeBytes {
    param([Parameter(Mandatory)] [string] $Path)
    $probe = $Path
    while ($probe -and -not (Test-Path -LiteralPath $probe)) { $probe = Split-Path -Parent $probe }
    if (-not $probe) { return $null }
    $full = [System.IO.Path]::GetFullPath($probe)
    $drive = New-Object System.IO.DriveInfo ([System.IO.Path]::GetPathRoot($full))
    return [pscustomobject]@{ Root = $drive.Name; Free = $drive.AvailableFreeSpace }
}

function Get-MathOpsDiskPlan {
    <#
    Sum estimated needs per drive and compare with free space.
    Requirements: objects with Label, Path, GB.
    #>
    param([Parameter(Mandatory)] [object[]] $Requirements, [double] $MarginPercent = 20)
    $byRoot = [ordered]@{}
    foreach ($r in $Requirements) {
        $free = Get-FreeBytes $r.Path
        $rootName = if ($free) { $free.Root } else { "(unknown)" }
        if (-not $byRoot.Contains($rootName)) {
            $byRoot[$rootName] = [ordered]@{ drive = $rootName; needed_gb = 0.0; free_gb = $null; items = @() }
            if ($free) { $byRoot[$rootName].free_gb = [math]::Round($free.Free / 1GB, 1) }
        }
        $byRoot[$rootName].needed_gb += [double] $r.GB
        $byRoot[$rootName].items += ("{0} ({1} GB)" -f $r.Label, $r.GB)
    }
    $rows = foreach ($k in $byRoot.Keys) {
        $row = $byRoot[$k]
        $withMargin = [math]::Round($row.needed_gb * (1 + $MarginPercent / 100), 1)
        $row["needed_with_margin_gb"] = $withMargin
        $row["ok"] = ($null -ne $row.free_gb -and $row.free_gb -ge $withMargin)
        [pscustomobject] $row
    }
    return @($rows)
}

function Get-DirectoryBytes {
    param([string] $Path)
    if (-not $Path -or -not (Test-Path -LiteralPath $Path)) { return 0 }
    $sum = (Get-ChildItem -LiteralPath $Path -Recurse -File -Force -ErrorAction SilentlyContinue |
        Measure-Object -Property Length -Sum).Sum
    if ($null -eq $sum) { return 0 }
    return [long] $sum
}

# === ARTIFACT INVENTORY ===

function Write-MathOpsArtifactInventory {
    <#
    List build artifacts (path, bytes, SHA-256) under .lake/build/lib/lean
    and return a summary with one digest over the sorted listing.
    #>
    param([Parameter(Mandatory)] [string] $Workspace, [Parameter(Mandatory)] [string] $OutFile)
    $lib = Join-Path $Workspace ".lake/build/lib/lean"
    $lines = New-Object System.Collections.Generic.List[string]
    $total = 0L
    if (Test-Path -LiteralPath $lib) {
        $base = [System.IO.Path]::GetFullPath($lib).TrimEnd("\", "/")
        $files = Get-ChildItem -LiteralPath $lib -Recurse -File | Sort-Object FullName
        foreach ($f in $files) {
            $rel = $f.FullName.Substring($base.Length + 1).Replace("\", "/")
            $lines.Add(("{0}`t{1}`t{2}" -f $rel, $f.Length, (Get-MathOpsSha256 $f.FullName)))
            $total += $f.Length
        }
    }
    $sortedLines = @($lines | Sort-Object -CaseSensitive)
    $text = "path`tbytes`tsha256`n" + (($sortedLines -join "`n") + $(if ($sortedLines.Count) { "`n" } else { "" }))
    Write-MathOpsText -Path $OutFile -Text $text
    return [pscustomobject]@{
        files = $sortedLines.Count
        bytes = $total
        olean_files = @($sortedLines | Where-Object { $_ -match '^\S+\.olean\t' }).Count
        listing = (Split-Path -Leaf $OutFile)
        listing_sha256 = Get-MathOpsSha256 $OutFile
    }
}

function Get-MathOpsPackageRevisions {
    <# Compare .lake/packages/<name> HEADs with lake-manifest.json. #>
    param([Parameter(Mandatory)] [string] $Workspace)
    $manifestPath = Join-Path $Workspace "lake-manifest.json"
    if (-not (Test-Path -LiteralPath $manifestPath)) { return @() }
    $manifest = Read-MathOpsJson $manifestPath
    $rows = foreach ($p in $manifest.packages) {
        $dir = Join-Path $Workspace ".lake/packages/$($p.name)"
        $head = Get-GitHeadRevision $dir
        [pscustomobject]@{
            name = $p.name
            manifest_rev = $p.rev
            checked_out = $head
            matches = ($head -eq $p.rev)
        }
    }
    return @($rows)
}

# === STEP EXECUTION ===

function Get-ProcessTreeBytes {
    <# Sum the working sets of a process and its descendants. #>
    param([int] $RootId)
    try {
        if (($PSVersionTable.PSVersion.Major -lt 6) -or $IsWindows) {
            $all = Get-CimInstance Win32_Process -Property ProcessId, ParentProcessId, WorkingSetSize
            $children = @{}
            foreach ($p in $all) {
                $key = [int] $p.ParentProcessId
                if (-not $children.ContainsKey($key)) { $children[$key] = New-Object System.Collections.Generic.List[object] }
                $children[$key].Add($p)
            }
            $sum = 0L
            $self = $all | Where-Object { $_.ProcessId -eq $RootId } | Select-Object -First 1
            if ($self) { $sum += [long] $self.WorkingSetSize }
            $queue = New-Object System.Collections.Generic.Queue[int]
            $queue.Enqueue($RootId)
            while ($queue.Count) {
                $id = $queue.Dequeue()
                if ($children.ContainsKey($id)) {
                    foreach ($c in $children[$id]) { $sum += [long] $c.WorkingSetSize; $queue.Enqueue([int] $c.ProcessId) }
                }
            }
            return $sum
        }
        $sum = 0L
        $procs = Get-Process
        $ids = New-Object 'System.Collections.Generic.HashSet[int]'
        [void] $ids.Add($RootId)
        $changed = $true
        while ($changed) {
            $changed = $false
            foreach ($p in $procs) {
                if ($p.Parent -and $ids.Contains($p.Parent.Id) -and $ids.Add($p.Id)) { $changed = $true }
            }
        }
        foreach ($p in $procs) { if ($ids.Contains($p.Id)) { $sum += $p.WorkingSet64 } }
        return $sum
    }
    catch { return $null }
}

function New-MathOpsStep {
    <#
    Describe one step. Kind is one of:
      setup, download, cached-status, executed-check, kernel-replay,
      source-build, export, independent-kernel, record, extraction.
    A step either runs an executable (Exe, Arguments) or a script block
    (Action) that returns a hashtable of recorded facts. Verify, if given,
    receives the stdout log path after exit code 0 and returns a problem
    message (the step then fails) or nothing.
    #>
    param(
        [Parameter(Mandatory)] [string] $Id,
        [Parameter(Mandatory)] [string] $Tier,
        [Parameter(Mandatory)] [string] $Kind,
        [Parameter(Mandatory)] [string] $Title,
        [string] $Exe,
        [string[]] $Arguments = @(),
        [string] $WorkingDirectory,
        [hashtable] $Environment = @{},
        [scriptblock] $Action,
        [string] $StdoutFile,
        [int[]] $FindingExitCodes = @(),
        [switch] $Blocking,
        [string[]] $MeasureDirectories = @(),
        [scriptblock] $Verify,
        [string[]] $InputFiles = @()
    )
    return [pscustomobject]@{
        Id = $Id; Tier = $Tier; Kind = $Kind; Title = $Title
        Exe = $Exe; Arguments = $Arguments; WorkingDirectory = $WorkingDirectory
        Environment = $Environment; Action = $Action; StdoutFile = $StdoutFile
        FindingExitCodes = $FindingExitCodes; Blocking = [bool] $Blocking
        MeasureDirectories = $MeasureDirectories; Verify = $Verify; InputFiles = $InputFiles
    }
}

function Format-MathOpsCommand {
    param([Parameter(Mandatory)] $Step)
    if ($Step.Action) { return "(recorded by the runner: $($Step.Title))" }
    $line = (@($Step.Exe) + $Step.Arguments) -join " "
    if ($Step.StdoutFile) { $line += " > " + (Split-Path -Leaf $Step.StdoutFile) }
    return $line
}

function Invoke-MathOpsStep {
    <#
    Run one step, or skip it when a previous attempt in this run succeeded
    (resumability). Writes logs and steps/<id>.json; returns the record.
    Status: succeeded, findings (completed, findings recorded), failed.
    #>
    param(
        [Parameter(Mandatory)] $Step,
        [Parameter(Mandatory)] [string] $RunDir,
        [switch] $Force,
        [int] $SampleSeconds = 5
    )
    $stateFile = Join-Path $RunDir "steps/$($Step.Id).json"
    if (-not $Force -and (Test-Path -LiteralPath $stateFile)) {
        $previous = Read-MathOpsJson $stateFile
        if ($previous.status -in @("succeeded", "findings")) {
            Write-Host ("  [{0}] {1}: kept from an earlier attempt in this run ({2})" -f $Step.Tier, $Step.Id, $previous.status)
            $previous | Add-Member -NotePropertyName resumed -NotePropertyValue $true -Force
            return $previous
        }
    }
    Write-Host ("  [{0}] {1}: {2}" -f $Step.Tier, $Step.Id, $Step.Title)
    $logDir = Join-Path $RunDir "logs"
    New-Item -ItemType Directory -Path $logDir -Force | Out-Null
    $stdout = if ($Step.StdoutFile) { $Step.StdoutFile } else { Join-Path $logDir "$($Step.Id).stdout.log" }
    $stderr = Join-Path $logDir "$($Step.Id).stderr.log"
    $before = @{}
    foreach ($d in $Step.MeasureDirectories) { $before[$d] = Get-DirectoryBytes $d }
    $record = [ordered]@{
        id = $Step.Id; tier = $Step.Tier; kind = $Step.Kind; title = $Step.Title
        command = Format-MathOpsCommand $Step
        executable = $null
        working_directory = ConvertTo-MathOpsDisplayPath $Step.WorkingDirectory
        environment = [ordered]@{}
        started = Get-UtcStamp; ended = $null; seconds = $null
        exit_code = $null; status = "failed"; executed = $true; resumed = $false
        peak_memory_bytes = $null; memory_sample_seconds = $SampleSeconds
        stdout = $null; stderr = $null; disk_delta_bytes = [ordered]@{}; facts = $null; error = $null
        inputs_sha256 = [ordered]@{}
    }
    # WHY: record exactly which version of each script this attempt ran.
    foreach ($f in $Step.InputFiles) { $record.inputs_sha256[(Split-Path -Leaf $f)] = Get-MathOpsSha256 $f }
    foreach ($k in $Step.Environment.Keys) { $record.environment[$k] = ConvertTo-MathOpsDisplayPath $Step.Environment[$k] }
    $clock = [System.Diagnostics.Stopwatch]::StartNew()
    $saved = @{}
    try {
        if ($Step.Action) {
            $facts = & $Step.Action
            $record.facts = $facts
            $record.exit_code = 0
            $record.status = "succeeded"
            if ($facts -is [System.Collections.IDictionary] -and $facts.Contains("status")) { $record.status = $facts["status"] }
        }
        else {
            foreach ($k in $Step.Environment.Keys) {
                $saved[$k] = [Environment]::GetEnvironmentVariable($k)
                [Environment]::SetEnvironmentVariable($k, [string] $Step.Environment[$k])
            }
            $argString = ConvertTo-ArgumentString $Step.Arguments
            # WHY: run the exact executable found on PATH and record which one.
            $exe = $Step.Exe
            if ($exe -notmatch '[\\/]') {
                $found = Get-MathOpsTool $exe
                if (-not $found) { throw "$exe not found on PATH" }
                $exe = $found
            }
            $record.executable = ConvertTo-MathOpsDisplayPath $exe
            $cwd = if ($Step.WorkingDirectory) { $Step.WorkingDirectory } else { $RunDir }
            $startArgs = @{
                FilePath = $exe; WorkingDirectory = $cwd
                RedirectStandardOutput = $stdout; RedirectStandardError = $stderr
                PassThru = $true; NoNewWindow = $true
            }
            if ($argString) { $startArgs.ArgumentList = $argString }
            $proc = Start-Process @startArgs
            $null = $proc.Handle  # WHY: keeps ExitCode readable after exit (5.1).
            $peak = 0L
            while (-not $proc.WaitForExit($SampleSeconds * 1000)) {
                $bytes = Get-ProcessTreeBytes $proc.Id
                if ($bytes -gt $peak) { $peak = $bytes }
            }
            $proc.WaitForExit()
            $record.peak_memory_bytes = $(if ($peak -gt 0) { $peak } else { $null })
            $record.exit_code = $proc.ExitCode
            if ($proc.ExitCode -eq 0) { $record.status = "succeeded" }
            elseif ($Step.FindingExitCodes -contains $proc.ExitCode) { $record.status = "findings" }
            else { $record.status = "failed" }
            # WHY: exit code 0 alone is not enough where output must confirm it.
            if ($record.status -eq "succeeded" -and $Step.Verify) {
                $problem = & $Step.Verify $stdout
                if ($problem) { $record.status = "failed"; $record.error = [string] $problem }
            }
        }
    }
    catch {
        $record.status = "failed"
        $record.error = $_.Exception.Message
    }
    finally {
        foreach ($k in $saved.Keys) { [Environment]::SetEnvironmentVariable($k, $saved[$k]) }
        $clock.Stop()
    }
    $record.ended = Get-UtcStamp
    $record.seconds = [math]::Round($clock.Elapsed.TotalSeconds, 1)
    foreach ($pair in @(@("stdout", $stdout), @("stderr", $stderr))) {
        if (Test-Path -LiteralPath $pair[1]) {
            $record[$pair[0]] = [ordered]@{
                file = ConvertTo-MathOpsRelative $pair[1] $RunDir
                bytes = (Get-Item -LiteralPath $pair[1]).Length
                sha256 = Get-MathOpsSha256 $pair[1]
            }
        }
    }
    foreach ($d in $Step.MeasureDirectories) {
        $record.disk_delta_bytes[(ConvertTo-MathOpsDisplayPath $d)] = (Get-DirectoryBytes $d) - $before[$d]
    }
    Write-MathOpsJson -Path $stateFile -Value $record
    Write-Host ("      {0} (exit {1}, {2} s)" -f $record.status, $record.exit_code, $record.seconds)
    return [pscustomobject] $record
}

function ConvertTo-MathOpsRelative {
    param([string] $Path, [string] $Base)
    $full = [System.IO.Path]::GetFullPath($Path)
    $b = [System.IO.Path]::GetFullPath($Base).TrimEnd("\", "/")
    if ($full.StartsWith($b + [System.IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
        return $full.Substring($b.Length + 1).Replace("\", "/")
    }
    return ConvertTo-MathOpsDisplayPath $full
}

function Get-MathOpsFileHashes {
    <# SHA-256 of every evidence file except the manifest itself. #>
    param([Parameter(Mandatory)] [string] $RunDir, [string[]] $Exclude = @())
    $base = [System.IO.Path]::GetFullPath($RunDir).TrimEnd("\", "/")
    $out = [ordered]@{}
    foreach ($f in Get-ChildItem -LiteralPath $RunDir -Recurse -File | Sort-Object FullName) {
        $rel = $f.FullName.Substring($base.Length + 1).Replace("\", "/")
        if ($Exclude -contains $rel) { continue }
        $out[$rel] = Get-MathOpsSha256 $f.FullName
    }
    return $out
}

function Confirm-MathOpsRunFingerprint {
    <#
    Resumability guard: a run directory belongs to one set of inputs.
    Writes run.json on first use; refuses to resume with different inputs.
    #>
    param(
        [Parameter(Mandatory)] [string] $RunDir,
        [Parameter(Mandatory)] $Fingerprint,
        # Keys that may change on resume (for example a corrected script);
        # each change from the latest value is appended to
        # run-amendments.jsonl, and run.json is kept.
        [string[]] $Amendable = @()
    )
    $file = Join-Path $RunDir "run.json"
    $json = ($Fingerprint | ConvertTo-Json -Depth 6)
    if (Test-Path -LiteralPath $file) {
        # WHY: compare parsed values, since 5.1 and 7 format JSON differently.
        $old = Read-MathOpsJson $file
        $new = $json | ConvertFrom-Json
        # WHY: the current value of an amended key is its latest amendment,
        # so the log forms a chain and an unchanged resume adds nothing.
        $current = @{}
        $amendFile = Join-Path $RunDir "run-amendments.jsonl"
        if (Test-Path -LiteralPath $amendFile) {
            foreach ($line in [System.IO.File]::ReadAllLines($amendFile, $script:Utf8)) {
                if ($line.Trim()) { $a = $line | ConvertFrom-Json; $current[$a.key] = $a.to }
            }
        }
        $changes = @()
        foreach ($key in $Amendable) {
            $o = $old.PSObject.Properties[$key]; $n = $new.PSObject.Properties[$key]
            $ov = if ($current.ContainsKey($key)) { $current[$key] } elseif ($o) { $o.Value } else { $null }
            $nv = if ($n) { $n.Value } else { $null }
            if (($ov | ConvertTo-Json -Compress) -ne ($nv | ConvertTo-Json -Compress)) {
                $changes += [ordered]@{ at = Get-UtcStamp; key = $key; from = $ov; to = $nv }
            }
            foreach ($obj in @($old, $new)) { if ($obj.PSObject.Properties[$key]) { $obj.PSObject.Properties.Remove($key) } }
        }
        if (($old | ConvertTo-Json -Depth 6 -Compress) -ne ($new | ConvertTo-Json -Depth 6 -Compress)) {
            throw "Run $RunDir was started with different inputs (see run.json). Use a new -RunId."
        }
        foreach ($c in $changes) {
            [System.IO.File]::AppendAllText((Join-Path $RunDir "run-amendments.jsonl"), (($c | ConvertTo-Json -Compress) + "`n"), $script:Utf8)
            Write-Host ("  amended on resume: {0} {1} -> {2}" -f $c.key, $c.from, $c.to)
        }
        return $true
    }
    Write-MathOpsText -Path $file -Text ($json + "`n")
    return $false
}

Export-ModuleMember -Function *-MathOps*, Get-UtcStamp, Get-GitBlobSha1, Get-GitHeadRevision, `
    Get-ToolchainDirectory, Get-ElanHome, Get-FreeBytes, Get-DirectoryBytes, ConvertTo-ArgumentString, Test-IsUnder
