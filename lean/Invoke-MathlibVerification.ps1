#Requires -Version 5.1

<#
============================================================
Invoke-MathlibVerification.ps1 (se-math-ops) - Verify the pinned Mathlib
============================================================
Updated: 2026-12-07
FOR: Windows PowerShell 5.1 or PowerShell 7. On Linux or macOS run it
     with pwsh, or follow the equivalent commands in
     docs/en/verification.md.

WHAT: Runs Mathlib's own build and verification tooling on a clone of
      the pinned revision, by tier, and records the evidence.

      Tier A  artifact check       Mathlib's cached build artifacts,
                                   Lake status, mk_all, linters, axiom audit
      Tier B  kernel replay        leanchecker --fresh on the artifacts
      Tier C  source rebuild       lake build in a separate clone, no cache
      Tier D  independent kernel   lean4export + nanoda

      Default: -Tiers A,B. Each tier is selected on its own and named in
      every log line, step record and the evidence manifest.

SAFE BY DEFAULT: Without -Execute the script only reads files: it checks
      the workspace against the tracked pin list, estimates disk space,
      and prints the plan. It installs nothing, downloads nothing and runs
      no Lean, Lake or Git command.

      With -Execute, the steps download (elan toolchain on first use,
      Lake dependencies, Mathlib cache) and run Lean. Only use -Execute
      when the run has been authorized.

BEFORE (done by a person, not by this script):
      1. Install elan: https://github.com/leanprover/elan
      2. Clone outside the Math Ops repository, at the pinned revision,
         without line-ending conversion:

         git -c core.autocrlf=false clone https://github.com/leanprover-community/mathlib4 C:\lean\mathlib-6ab08a03
         git -C C:\lean\mathlib-6ab08a03 checkout --detach 6ab08a033f29692d52a38863426c26b85ddbd89e

HOW:  .\lean\Invoke-MathlibVerification.ps1 -Workspace C:\lean\mathlib-6ab08a03
      .\lean\Invoke-MathlibVerification.ps1 -Workspace C:\lean\mathlib-6ab08a03 -Execute
      .\lean\Invoke-MathlibVerification.ps1 -Workspace C:\lean\mathlib-6ab08a03 -Tiers A
      Resume an interrupted run:   add -RunId <id> (steps that succeeded are kept)

OUT:  corpus/derived/mathlib/<version>/verification/<run-id>/
        verification.json   manifest: tiers, statement, steps, checksums
        run.json            inputs this run is bound to (resume guard)
        run-amendments.jsonl  script corrections accepted on resume, if any
        preflight.json      workspace and disk checks
        steps/<id>.json     one record per step
        logs/               stdout and stderr of every step
        artifacts-*.tsv     build artifacts (path, bytes, SHA-256)
        axioms-*/           axiom audit output
EXIT: 0 every selected tier succeeded; 3 completed with findings (for
      example unexpected axioms); 1 a step failed or the run stopped;
      2 arguments or preflight refused.
============================================================
#>

[CmdletBinding()]
param(
    # Clone used with Mathlib's cache (Tier A); also replayed by B and exported by D.
    [string] $Workspace,
    # Separate clone with no build output (Tier C).
    [string] $SourceWorkspace,
    # A, B, C, D in any combination; "A,B" (one string) is accepted too.
    [string[]] $Tiers = @("A", "B"),
    [string] $CorpusVersion = "2026-12-07-6ab08a03",
    [string] $RunId,
    [string] $EvidenceRoot,
    # Mathlib cache folder for Tier A (default: next to the workspace).
    [string] $CacheDir,
    [string[]] $ExpectedAxioms = @("propext", "Classical.choice", "Quot.sound"),
    [string[]] $Roots = @("Mathlib", "Archive", "Counterexamples"),
    # Tier D: executables built by a person beforehand.
    [string] $Lean4ExportExe,
    [string] $NanodaExe,
    [double] $DiskMarginPercent = 20,
    [switch] $AllowLowDisk,
    [switch] $Execute,
    [switch] $Force
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 3.0
$repoRoot = Split-Path -Parent $PSScriptRoot
Import-Module (Join-Path $PSScriptRoot "MathOpsLean.psm1") -Force

$SCHEMA = "se-math-ops/lean-verification/0.1.0"
$TierDefinitions = [ordered]@{
    A = [ordered]@{
        name = "artifact-check"
        establishes = "Mathlib's cached build artifacts for this source tree were fetched; Lake reported the targets up to date with no warnings (from stored build logs); mk_all and the library linters ran; the axiom audit loaded every declaration and listed its axioms."
        does_not_establish = "Proofs were not re-checked by the kernel. The artifacts were built by Mathlib CI and are trusted as built."
    }
    B = [ordered]@{
        name = "kernel-replay"
        establishes = "Every declaration loaded from the artifacts was replayed through Lean's kernel in a fresh environment (leanchecker --fresh)."
        does_not_establish = "Not an independent verifier: it trusts Lean's own kernel and .olean loading (leanchecker's documentation says so)."
    }
    C = [ordered]@{
        name = "source-rebuild"
        establishes = "The library was rebuilt from source in a separate clone without downloaded artifacts, then checked as in Tier A."
        does_not_establish = "Trusts the toolchain and this machine. Byte differences from the cached artifacts are recorded, not interpreted."
    }
    D = [ordered]@{
        name = "independent-kernel"
        establishes = "The environment was exported (lean4export) and checked by a separately written kernel (nanoda)."
        does_not_establish = "Trusts the exporter and nanoda; covers the Mathlib root only, as in Mathlib CI."
    }
}

function Stop-WithMessage([string] $Message) {
    Write-Host "ERROR: $Message" -ForegroundColor Red
    exit 2
}

# === ARGUMENTS ===

$Tiers = @($Tiers | ForEach-Object { $_ -split "[,\s]+" } | Where-Object { $_ } |
    ForEach-Object { $_.ToUpperInvariant() } | Select-Object -Unique | Sort-Object)
$unknown = @($Tiers | Where-Object { $_ -notin @("A", "B", "C", "D") })
if ($unknown.Count -or -not $Tiers.Count) { Write-Host "ERROR: -Tiers takes A, B, C, D (got: $($unknown -join ', '))." -ForegroundColor Red; exit 2 }
if (($Tiers -contains "A") -and -not $Workspace) { Stop-WithMessage "Tier A needs -Workspace." }
if (($Tiers -contains "C") -and -not $SourceWorkspace) { Stop-WithMessage "Tier C needs -SourceWorkspace (a separate clone)." }
if ((($Tiers -contains "B") -or ($Tiers -contains "D")) -and -not ($Workspace -or $SourceWorkspace)) {
    Stop-WithMessage "Tiers B and D need -Workspace or -SourceWorkspace."
}
if ($Workspace -and $SourceWorkspace -and ([System.IO.Path]::GetFullPath($Workspace) -eq [System.IO.Path]::GetFullPath($SourceWorkspace))) {
    Stop-WithMessage "-Workspace and -SourceWorkspace must be different clones."
}
if ($Tiers -contains "D") {
    foreach ($pair in @(@("-Lean4ExportExe", $Lean4ExportExe), @("-NanodaExe", $NanodaExe))) {
        if (-not $pair[1]) { Stop-WithMessage "Tier D needs $($pair[0])." }
    }
}

$context = Get-MathOpsContext -RepoRoot $repoRoot -CorpusVersion $CorpusVersion
if (-not $context.HasToolchainPin) { Stop-WithMessage "The pin list has no lean-toolchain entry." }
if (-not $EvidenceRoot) {
    $EvidenceRoot = Join-Path $repoRoot "corpus/derived/$($context.CorpusId)/$CorpusVersion/verification"
}
$newRun = -not $RunId
if ($newRun) { $RunId = New-MathOpsRunId }
$runDir = Join-Path $EvidenceRoot $RunId
# WHY: a resumed Tier C run already has build output; that is expected.
$resumingRun = Test-Path -LiteralPath (Join-Path $runDir "run.json")

# Artifact workspaces: label, path, how their artifacts arise.
$artifactSpaces = @()
if ($Workspace) {
    if (-not $CacheDir) { $CacheDir = ([System.IO.Path]::GetFullPath($Workspace).TrimEnd("\", "/")) + "-mathlib-cache" }
    $artifactSpaces += [pscustomobject]@{
        Label = "cached"; Path = $Workspace; Tier = $(if ($Tiers -contains "A") { "A" } else { $null })
        Provenance = $(if ($Tiers -contains "A") { "Mathlib cache, fetched in this run (Tier A)" } else { "build output already in the workspace; not established in this run" })
        Environment = @{ MATHLIB_CACHE_DIR = $CacheDir }
    }
}
if ($SourceWorkspace) {
    # WHY: an empty, dedicated cache folder, so nothing prebuilt can be picked up.
    $sourceCache = ([System.IO.Path]::GetFullPath($SourceWorkspace).TrimEnd("\", "/")) + "-empty-cache"
    $artifactSpaces += [pscustomobject]@{
        Label = "source"; Path = $SourceWorkspace; Tier = $(if ($Tiers -contains "C") { "C" } else { $null })
        Provenance = $(if ($Tiers -contains "C") { "built from source in this run (Tier C)" } else { "build output already in the workspace; not established in this run" })
        Environment = @{ MATHLIB_CACHE_DIR = $sourceCache }
    }
}

# === PREFLIGHT (reads files only) ===

Write-Host ""
Write-Host "Mathlib verification ($(if ($Execute) { 'EXECUTE' } else { 'plan only, nothing runs' }))"
Write-Host "  corpus version : $CorpusVersion"
Write-Host "  revision       : $($context.Revision)"
Write-Host ("  tiers          : " + (($Tiers | ForEach-Object { "$_ ($($TierDefinitions[$_].name))" }) -join ", "))
Write-Host "  run            : $RunId"
Write-Host ""
Write-Host "Preflight: checking workspaces against $($context.Pins.Count) pinned files..."

$preflight = [ordered]@{ checked_at = Get-UtcStamp; workspaces = [ordered]@{}; tools = [ordered]@{}; disk = @(); problems = @() }
$problems = New-Object System.Collections.Generic.List[string]
foreach ($space in $artifactSpaces) {
    $check = Test-MathOpsWorkspace -Context $context -Workspace $space.Path -LibraryRoots $Roots `
        -RequireNoBuild:($space.Label -eq "source" -and ($Tiers -contains "C") -and -not $resumingRun)
    $preflight.workspaces[$space.Label] = $check
    $state = if ($check.ok) { "ok" } else { "NOT READY" }
    Write-Host ("  {0,-7} {1}: {2}/{3} pinned files match; {4}" -f $space.Label, $check.path, $check.pinned_files_matching, $check.pinned_files, $state)
    foreach ($p in $check.problems) { Write-Host "          - $p"; $problems.Add("$($space.Label): $p") }
    foreach ($n in $check.notes) { Write-Host "          note: $n" }
    if (-not $space.Tier -and -not $check.existing_build_output -and $check.exists) {
        $problems.Add("$($space.Label): no build output to replay; select Tier $(if ($space.Label -eq 'cached') { 'A' } else { 'C' }) too")
    }
}

$toolchainId = $null
foreach ($space in $artifactSpaces) {
    $tcFile = Join-Path $space.Path "lean-toolchain"
    if (Test-Path -LiteralPath $tcFile) { $toolchainId = ([System.IO.File]::ReadAllText($tcFile)).Trim(); break }
}
if (-not $toolchainId) {
    # WHY: before a clone exists, name the toolchain from our acquired snapshot.
    $rawToolchain = Join-Path $repoRoot "corpus/raw/$($context.CorpusId)/$CorpusVersion/lean-toolchain"
    if (Test-Path -LiteralPath $rawToolchain) { $toolchainId = ([System.IO.File]::ReadAllText($rawToolchain)).Trim() }
}
$toolchainDir = if ($toolchainId) { Get-ToolchainDirectory $toolchainId } else { $null }
$preflight.tools = [ordered]@{
    toolchain = $toolchainId
    toolchain_installed = [bool] ($toolchainDir -and (Test-Path -LiteralPath $toolchainDir))
    elan = ConvertTo-MathOpsDisplayPath (Get-MathOpsTool "elan")
    lake = ConvertTo-MathOpsDisplayPath (Get-MathOpsTool "lake")
}
Write-Host ""
Write-Host "Tools:"
Write-Host ("  toolchain {0}: {1}" -f $toolchainId, $(if ($preflight.tools.toolchain_installed) { "installed" } else { "not installed (elan installs it on first use, about 0.7 GB download)" }))
foreach ($t in @("elan", "lake")) {
    $found = $preflight.tools[$t]
    Write-Host ("  {0,-5}: {1}" -f $t, $(if ($found) { $found } else { "not found on PATH" }))
    if (-not $found) { $problems.Add("$t not found on PATH (install elan first)") }
}
if ($Tiers -contains "D") {
    foreach ($exe in @($Lean4ExportExe, $NanodaExe)) {
        if (-not (Test-Path -LiteralPath $exe)) { $problems.Add("Tier D executable not found: $exe") }
    }
}

# Disk estimates per drive.
$est = Get-MathOpsEstimates
$needs = @()
if (-not $preflight.tools.toolchain_installed) { $needs += [pscustomobject]@{ Label = "toolchain"; Path = (Get-ElanHome); GB = $est.Toolchain } }
if ($Tiers -contains "A") { $needs += [pscustomobject]@{ Label = "Tier A cache and artifacts"; Path = $Workspace; GB = $est.CachedArtifacts } }
if ($Tiers -contains "C") { $needs += [pscustomobject]@{ Label = "Tier C source build"; Path = $SourceWorkspace; GB = $est.SourceBuild } }
if ($Tiers -contains "D") { $needs += [pscustomobject]@{ Label = "Tier D export"; Path = $runDir; GB = $est.Export } }
$needs += [pscustomobject]@{ Label = "evidence"; Path = $runDir; GB = $est.Evidence }
$disk = Get-MathOpsDiskPlan -Requirements $needs -MarginPercent $DiskMarginPercent
$preflight.disk = $disk
Write-Host ""
Write-Host "Disk (ESTIMATES, plus $DiskMarginPercent% margin):"
foreach ($d in $disk) {
    Write-Host ("  {0,-6} need ~{1} GB, free {2} GB: {3}" -f $d.drive, $d.needed_with_margin_gb, $d.free_gb, $(if ($d.ok) { "ok" } else { "NOT ENOUGH" }))
    Write-Host ("         " + ($d.items -join "; "))
    if (-not $d.ok -and -not $AllowLowDisk) { $problems.Add("not enough free space on $($d.drive)") }
}
$preflight.problems = $problems.ToArray()

# === STEPS ===

$auditScript = Join-Path $PSScriptRoot "MathOpsAxiomAudit.lean"
$rootsList = @($Roots)
$expectedCsv = ($ExpectedAxioms -join ",")
$steps = New-Object System.Collections.Generic.List[object]
$pinnedLeanVersion = if ($toolchainId -match ':v?(.+)$') { $Matches[1] } else { "" }
$versionCheck = {
    param($stdoutPath)
    $text = [System.IO.File]::ReadAllText($stdoutPath)
    if ($pinnedLeanVersion -and $text -notmatch [regex]::Escape("version $pinnedLeanVersion")) {
        return "lean reported a version other than $pinnedLeanVersion"
    }
}.GetNewClosure()
$replayCheck = {
    param($stdoutPath)
    $text = [System.IO.File]::ReadAllText($stdoutPath)
    if ($text -notmatch "with --fresh") { return "leanchecker output does not confirm a --fresh replay" }
}

$audited = @{}
function Add-ArtifactRecordSteps($space, [string] $tier) {
    # WHY: closures copy only local variables, so bind what they use here.
    $ws = $space.Path; $label = $space.Label; $rd = $runDir
    $steps.Add((New-MathOpsStep -Id "$tier.$label.packages" -Tier $tier -Kind "record" `
        -Title "check Lake dependency checkouts against lake-manifest.json" -Action ({
            $rows = Get-MathOpsPackageRevisions -Workspace $ws
            $bad = @($rows | Where-Object { -not $_.matches })
            @{ packages = $rows; status = $(if ($bad.Count) { "failed" } else { "succeeded" }) }
        }.GetNewClosure())))
    $steps.Add((New-MathOpsStep -Id "$tier.$label.artifacts" -Tier $tier -Kind "record" `
        -Title "list build artifacts with SHA-256" -Action ({
            $inv = Write-MathOpsArtifactInventory -Workspace $ws -OutFile (Join-Path $rd "artifacts-$label.tsv")
            @{ inventory = $inv; status = $(if ($inv.olean_files -gt 0) { "succeeded" } else { "failed" }) }
        }.GetNewClosure())))
}
function Add-AxiomAuditStep($space, [string] $tier) {
    if ($audited.ContainsKey($space.Label)) { return }
    $audited[$space.Label] = $tier
    $steps.Add((New-MathOpsStep -Id "$tier.$($space.Label).axioms" -Tier $tier -Kind "executed-check" `
        -Title "axiom audit of every declaration (MathOpsAxiomAudit.lean)" -Exe "lake" `
        -Arguments (@("env", "lean", "--run", $auditScript, (Join-Path $runDir "axioms-$($space.Label)"), $expectedCsv) + $rootsList) `
        -WorkingDirectory $space.Path -Environment $space.Environment -FindingExitCodes @(3) -InputFiles @($auditScript)))
}
function Add-StatusSteps($space, [string] $tier) {
    foreach ($lib in @("Archive", "Counterexamples")) {
        if ($rootsList -notcontains $lib) { continue }
        $steps.Add((New-MathOpsStep -Id "$tier.$($space.Label).status-$($lib.ToLowerInvariant())" -Tier $tier -Kind "cached-status" `
            -Title "Lake: $lib up to date, no warnings (stored build logs)" -Exe "lake" `
            -Arguments @("build", "--no-build", "--wfail", $lib) -WorkingDirectory $space.Path -Environment $space.Environment))
    }
    $steps.Add((New-MathOpsStep -Id "$tier.$($space.Label).status-libraries" -Tier $tier -Kind "cached-status" `
        -Title "Lake: libraries up to date, no I/O errors" -Exe "lake" `
        -Arguments (@("build", "--no-build", "-q", "--iofail") + $rootsList) -WorkingDirectory $space.Path -Environment $space.Environment))
    $steps.Add((New-MathOpsStep -Id "$tier.$($space.Label).mk-all" -Tier $tier -Kind "executed-check" `
        -Title "mk_all --check: import-all files list every module" -Exe "lake" `
        -Arguments @("exe", "mk_all", "--check") -WorkingDirectory $space.Path -Environment $space.Environment))
}

# Setup: toolchain identity, per workspace.
$steps.Add((New-MathOpsStep -Id "setup.elan" -Tier "setup" -Kind "setup" -Title "record elan version" -Exe "elan" -Arguments @("--version")))
foreach ($space in $artifactSpaces) {
    $steps.Add((New-MathOpsStep -Id "setup.$($space.Label).lake" -Tier "setup" -Kind "setup" -Blocking `
        -Title "record Lake version (elan installs the pinned toolchain if missing)" -Exe "lake" -Arguments @("--version") `
        -WorkingDirectory $space.Path -Environment $space.Environment -MeasureDirectories @((Join-Path (Get-ElanHome) "toolchains"))))
    $steps.Add((New-MathOpsStep -Id "setup.$($space.Label).lean" -Tier "setup" -Kind "setup" -Blocking `
        -Title "record Lean version through Lake (fetches Lake dependencies if missing)" -Exe "lake" -Arguments @("env", "lean", "--version") `
        -WorkingDirectory $space.Path -Environment $space.Environment -Verify $versionCheck `
        -MeasureDirectories @((Join-Path $space.Path ".lake/packages"))))
}

$cached = $artifactSpaces | Where-Object { $_.Label -eq "cached" } | Select-Object -First 1
$source = $artifactSpaces | Where-Object { $_.Label -eq "source" } | Select-Object -First 1

if ($Tiers -contains "A") {
    $steps.Add((New-MathOpsStep -Id "A.cached.cache-get" -Tier "A" -Kind "download" -Blocking `
        -Title "lake exe cache get <roots>: fetch prebuilt artifacts for every root" -Exe "lake" `
        -Arguments (@("exe", "cache", "get") + $rootsList) `
        -WorkingDirectory $cached.Path -Environment $cached.Environment `
        -MeasureDirectories @($CacheDir, (Join-Path $cached.Path ".lake"))))
    $cacheDirForClosure = $CacheDir
    $steps.Add((New-MathOpsStep -Id "A.cached.cache-files" -Tier "A" -Kind "record" `
        -Title "list downloaded cache files with SHA-256" -Action ({
            $out = Join-Path $runDir "cache-files.tsv"
            $lines = @("file`tbytes`tsha256")
            if (Test-Path -LiteralPath $cacheDirForClosure) {
                foreach ($f in Get-ChildItem -LiteralPath $cacheDirForClosure -Recurse -File | Sort-Object Name) {
                    $lines += ("{0}`t{1}`t{2}" -f $f.Name, $f.Length, (Get-MathOpsSha256 $f.FullName))
                }
            }
            [System.IO.File]::WriteAllText($out, (($lines -join "`n") + "`n"), (New-Object System.Text.UTF8Encoding $false))
            @{ files = $lines.Count - 1; listing = "cache-files.tsv"; status = $(if ($lines.Count -gt 1) { "succeeded" } else { "failed" }) }
        }.GetNewClosure())))
    Add-ArtifactRecordSteps $cached "A"
    Add-StatusSteps $cached "A"
    $steps.Add((New-MathOpsStep -Id "A.cached.lint" -Tier "A" -Kind "executed-check" `
        -Title "lake lint: Mathlib's library linters (as in Mathlib CI)" -Exe "lake" -Arguments @("lint", "--", "--trace") `
        -WorkingDirectory $cached.Path -Environment ($cached.Environment + @{ LEAN_ABORT_ON_PANIC = "1" })))
    Add-AxiomAuditStep $cached "A"
}

if ($Tiers -contains "C") {
    $steps.Add((New-MathOpsStep -Id "C.source.build" -Tier "C" -Kind "source-build" -Blocking `
        -Title "lake build from source (no cache)" -Exe "lake" -Arguments (@("build", "-q", "--iofail") + $rootsList) `
        -WorkingDirectory $source.Path -Environment $source.Environment `
        -MeasureDirectories @((Join-Path $source.Path ".lake"))))
    Add-ArtifactRecordSteps $source "C"
    Add-StatusSteps $source "C"
    Add-AxiomAuditStep $source "C"
    if ($cached -and ($Tiers -contains "A")) {
        $steps.Add((New-MathOpsStep -Id "C.compare-artifacts" -Tier "C" -Kind "record" `
            -Title "compare source-built and cached artifacts by SHA-256 (observation)" -Action ({
                $read = {
                    param($file)
                    $map = @{}
                    foreach ($l in ([System.IO.File]::ReadAllLines($file) | Select-Object -Skip 1)) {
                        if ($l) { $f = $l.Split("`t"); $map[$f[0]] = $f[2] }
                    }
                    $map
                }
                $a = & $read (Join-Path $runDir "artifacts-cached.tsv")
                $b = & $read (Join-Path $runDir "artifacts-source.tsv")
                $same = 0; $diff = 0
                foreach ($k in $a.Keys) { if ($b.ContainsKey($k)) { if ($a[$k] -eq $b[$k]) { $same++ } else { $diff++ } } }
                @{
                    identical = $same; different = $diff
                    only_cached = @($a.Keys | Where-Object { -not $b.ContainsKey($_) }).Count
                    only_source = @($b.Keys | Where-Object { -not $a.ContainsKey($_) }).Count
                    note = "Observation only. Differences need investigation before any interpretation."
                }
            }.GetNewClosure())))
    }
}

if ($Tiers -contains "B") {
    foreach ($space in $artifactSpaces) {
        if (-not $space.Tier) {
            Add-ArtifactRecordSteps $space "B"
            Add-AxiomAuditStep $space "B"
        }
        foreach ($root in $rootsList) {
            $steps.Add((New-MathOpsStep -Id "B.$($space.Label).replay-$($root.ToLowerInvariant())" -Tier "B" -Kind "kernel-replay" `
                -Title "leanchecker --fresh $root" -Exe "lake" -Arguments @("env", "leanchecker", "-v", "--fresh", $root) `
                -WorkingDirectory $space.Path -Environment $space.Environment -Verify $replayCheck))
        }
    }
}

if ($Tiers -contains "D") {
    $space = if ($cached) { $cached } else { $source }
    if (-not $space.Tier -and -not ($Tiers -contains "B")) {
        Add-ArtifactRecordSteps $space "D"
        Add-AxiomAuditStep $space "D"
    }
    $exportDir = Join-Path $runDir "export"
    $exportFile = Join-Path $exportDir "mathlib_export.txt"
    $configFile = Join-Path $exportDir "nanoda_config.json"
    $steps.Add((New-MathOpsStep -Id "D.$($space.Label).export" -Tier "D" -Kind "export" -Blocking `
        -Title "export the Mathlib environment (lean4export)" -Exe "lake" -Arguments @("env", $Lean4ExportExe, "Mathlib") `
        -WorkingDirectory $space.Path -Environment $space.Environment -StdoutFile $exportFile -MeasureDirectories @($exportDir)))
    $permitted = @($ExpectedAxioms)
    $steps.Add((New-MathOpsStep -Id "D.$($space.Label).nanoda-config" -Tier "D" -Kind "record" `
        -Title "write nanoda configuration (as in Mathlib CI, expected axioms only)" -Action ({
            $config = [ordered]@{
                export_file_path = "mathlib_export.txt"
                permitted_axioms = $permitted
                unpermitted_axiom_hard_error = $false
                nat_extension = $true
                string_extension = $true
                print_success_message = $true
            }
            [System.IO.File]::WriteAllText($configFile, (($config | ConvertTo-Json) + "`n"), (New-Object System.Text.UTF8Encoding $false))
            @{ config = "export/nanoda_config.json"; export_sha256 = (Get-MathOpsSha256 $exportFile); export_bytes = (Get-Item -LiteralPath $exportFile).Length }
        }.GetNewClosure())))
    $steps.Add((New-MathOpsStep -Id "D.$($space.Label).nanoda" -Tier "D" -Kind "independent-kernel" `
        -Title "check the export with nanoda" -Exe $NanodaExe -Arguments @("nanoda_config.json") -WorkingDirectory $exportDir))
}

Write-Host ""
Write-Host "Steps ($($steps.Count)):"
foreach ($s in $steps) {
    Write-Host ("  {0,-5} {1,-18} {2}" -f $s.Tier, $s.Kind, $s.Id)
    Write-Host ("        {0}" -f (Format-MathOpsCommand $s))
}

if (-not $Execute) {
    Write-Host ""
    if ($problems.Count) {
        Write-Host "Not ready to execute:" -ForegroundColor Yellow
        foreach ($p in $problems) { Write-Host "  - $p" }
    }
    else { Write-Host "Ready to execute." }
    Write-Host "Nothing was run or written. Add -Execute (when authorized) to run these steps."
    exit 0
}

# === EXECUTE ===

if ($problems.Count) {
    Write-Host ""
    foreach ($p in $problems) { Write-Host "  - $p" }
    Stop-WithMessage "Preflight failed; nothing was run."
}

New-Item -ItemType Directory -Path $runDir -Force | Out-Null
$fingerprint = [ordered]@{
    schema = $SCHEMA
    corpus_id = $context.CorpusId; corpus_version = $CorpusVersion; revision = $context.Revision
    pins_sha256 = $context.PinsSha256
    tiers = $Tiers; roots = $rootsList; expected_axioms = @($ExpectedAxioms)
    workspaces = [ordered]@{}
    audit_script_sha256 = Get-MathOpsSha256 $auditScript
}
foreach ($space in $artifactSpaces) {
    $fingerprint.workspaces[$space.Label] = [ordered]@{
        path = ConvertTo-MathOpsDisplayPath $space.Path
        build_inputs_sha256 = $preflight.workspaces[$space.Label].build_inputs_sha256
    }
}
$resuming = Confirm-MathOpsRunFingerprint -RunDir $runDir -Fingerprint $fingerprint -Amendable @("audit_script_sha256")
Write-MathOpsJson -Path (Join-Path $runDir "preflight.json") -Value $preflight
Write-Host ""
Write-Host $(if ($resuming) { "Resuming run $RunId" } else { "Starting run $RunId" })

function Write-Manifest([object[]] $records, [string] $state) {
    $tierRows = foreach ($id in $TierDefinitions.Keys) {
        $def = $TierDefinitions[$id]
        $selected = $Tiers -contains $id
        $mine = @($records | Where-Object { $_.tier -eq $id })
        $planned = @($steps | Where-Object { $_.Tier -eq $id })
        $status = if (-not $selected) { "not-selected" }
            elseif (@($mine | Where-Object { $_.status -eq "failed" }).Count) { "failed" }
            elseif ($mine.Count -lt $planned.Count) { "incomplete" }
            elseif (@($mine | Where-Object { $_.status -eq "findings" }).Count) { "completed-with-findings" }
            else { "succeeded" }
        [ordered]@{
            id = $id; name = $def.name; selected = $selected; status = $status
            establishes = $def.establishes; does_not_establish = $def.does_not_establish
            steps = @($planned | ForEach-Object { $_.Id })
        }
    }
    $byId = @{}; foreach ($t in $tierRows) { $byId[$t.id] = $t }
    $kernelReplayed = ($byId["B"].status -eq "succeeded")
    $independent = ($byId["D"].status -eq "succeeded")
    $lines = @(foreach ($t in $tierRows | Where-Object { $_.selected }) { "Tier $($t.id) ($($t.name)): $($t.status)." })
    $setup = @($records | Where-Object { $_.tier -eq "setup" })
    $setupStatus = if (@($setup | Where-Object { $_.status -eq "failed" }).Count) { "failed" } else { "succeeded" }
    if ($setupStatus -eq "failed") { $lines += "Setup: a setup step failed (see steps)." }
    $lines += $(if ($kernelReplayed) { "Kernel replay (Tier B): performed and passed." } else { "Kernel replay (Tier B): not performed or not passed; no result of this run is kernel-checked." })
    $axioms = [ordered]@{}
    foreach ($space in $artifactSpaces) {
        $summaryFile = Join-Path $runDir "axioms-$($space.Label)/summary.json"
        if (Test-Path -LiteralPath $summaryFile) {
            $s = Read-MathOpsJson $summaryFile
            $axioms[$space.Label] = [ordered]@{
                summary = "axioms-$($space.Label)/summary.json"
                declarations_audited = $s.declarations_audited
                expected_axioms = $s.expected_axioms
                axiom_usage = $s.axiom_usage
                unexpected_axiom_count = $s.unexpected_axiom_count
                unexpected_axioms = $s.unexpected_axioms
                recorded_recomputed_difference_count = $s.recorded_recomputed_difference_count
                lean_api_checked = $s.lean_api_checked
                method = $s.method
                axioms_declared_in_scope = $s.axioms_declared_in_scope
            }
        }
    }
    foreach ($label in $axioms.Keys) {
        $a = $axioms[$label]
        # WHY: from audit schema 0.2.0 Lean's function checks a sample plus
        # every flagged declaration, so differences are counted over those.
        $scope = if ($null -ne $a.lean_api_checked) { "in {0} declarations checked with Lean.collectAxioms" -f $a.lean_api_checked } else { "between recorded and recomputed axioms" }
        $lines += ("Axiom audit ({0}): {1} declarations, {2} with axioms outside the expected list, {3} differences {4}." -f `
            $label, $a.declarations_audited, $a.unexpected_axiom_count, $a.recorded_recomputed_difference_count, $scope)
    }
    $manifest = [ordered]@{
        schema = $SCHEMA
        run_id = $RunId
        state = $state
        updated = Get-UtcStamp
        corpus = [ordered]@{
            id = $context.CorpusId; version = $CorpusVersion; revision = $context.Revision
            pins = ConvertTo-MathOpsDisplayPath $context.PinsPath; pins_sha256 = $context.PinsSha256
        }
        setup_status = $setupStatus
        tiers_selected = $Tiers
        tiers = @($tierRows)
        kernel_replayed = $kernelReplayed
        independent_kernel_checked = $independent
        statement = ($lines -join " ")
        toolchain = [ordered]@{ pinned = $toolchainId; elan_home = ConvertTo-MathOpsDisplayPath (Get-ElanHome) }
        workspaces = @($artifactSpaces | ForEach-Object {
            [ordered]@{ label = $_.Label; path = ConvertTo-MathOpsDisplayPath $_.Path; artifact_provenance = $_.Provenance; mathlib_cache_dir = ConvertTo-MathOpsDisplayPath $_.Environment.MATHLIB_CACHE_DIR }
        })
        host = Get-MathOpsHost
        estimates_gb = Get-MathOpsEstimates
        axioms = $axioms
        steps = @($records)
        files_sha256 = Get-MathOpsFileHashes -RunDir $runDir -Exclude @("verification.json")
    }
    Write-MathOpsJson -Path (Join-Path $runDir "verification.json") -Value $manifest
    return $manifest
}

$records = New-Object System.Collections.Generic.List[object]
$stopped = $false
foreach ($s in $steps) {
    $r = Invoke-MathOpsStep -Step $s -RunDir $runDir -Force:$Force
    $records.Add($r)
    [void] (Write-Manifest $records.ToArray() "running")
    if ($r.status -eq "failed" -and $s.Blocking) {
        Write-Host "Blocking step $($s.Id) failed; stopping. Fix the cause and rerun with -RunId $RunId to resume." -ForegroundColor Yellow
        $stopped = $true
        break
    }
}
$final = Write-Manifest $records.ToArray() $(if ($stopped) { "stopped" } else { "finished" })
Write-Host ""
Write-Host $final.statement
Write-Host "Evidence: $(ConvertTo-MathOpsDisplayPath $runDir)"
# Exit: 0 all selected tiers succeeded, 3 completed with findings, 1 failed or stopped.
if ($stopped -or @($final.tiers | Where-Object { $_.selected -and $_.status -in @("failed", "incomplete") }).Count) { exit 1 }
if (@($final.tiers | Where-Object { $_.selected -and $_.status -eq "completed-with-findings" }).Count) { exit 3 }
exit 0
