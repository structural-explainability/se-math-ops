#Requires -Version 5.1

<#
============================================================
Invoke-MathlibDependencies.ps1 (se-math-ops) - Declaration references
============================================================
Updated: 2026-12-07
FOR: Windows PowerShell 5.1 or PowerShell 7. On Linux or macOS run it
     with pwsh, or follow docs/en/verification.md.

WHAT: Extracts, for every declaration of the pinned Mathlib, the constants
      its elaborated type and value refer to (MathOpsDependencies.lean).
      Independent of verification: it needs only a workspace with build
      artifacts, and records where those artifacts came from. It does not
      verify anything.

SAFE BY DEFAULT: Without -Execute it only reads files and prints the plan.
      With -Execute it runs Lake and Lean; with -FetchCache it also runs
      `lake exe cache get` (downloads) when the workspace has no artifacts.

HOW:  .\lean\Invoke-MathlibDependencies.ps1 -Workspace C:\lean\mathlib-6ab08a03
      .\lean\Invoke-MathlibDependencies.ps1 -Workspace C:\lean\mathlib-6ab08a03 -Execute

OUT:  corpus/derived/mathlib/<version>/dependencies/<run-id>/
        dependencies-run.json  manifest: inputs, provenance, steps, checksums
        references/            dependencies.jsonl, summary.json
        artifacts-workspace.tsv, steps/, logs/
============================================================
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $Workspace,
    [string] $CorpusVersion = "2026-12-07-6ab08a03",
    [string] $RunId,
    [string] $EvidenceRoot,
    [string] $CacheDir,
    [string[]] $Roots = @("Mathlib", "Archive", "Counterexamples"),
    # Name the verification run whose artifacts these are, if any (recorded, not checked).
    [string] $VerificationRunId,
    [switch] $FetchCache,
    [double] $DiskMarginPercent = 20,
    [switch] $AllowLowDisk,
    [switch] $Execute,
    [switch] $Force
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 3.0
$repoRoot = Split-Path -Parent $PSScriptRoot
Import-Module (Join-Path $PSScriptRoot "MathOpsLean.psm1") -Force

$SCHEMA = "se-math-ops/lean-dependencies-run/0.1.0"
$context = Get-MathOpsContext -RepoRoot $repoRoot -CorpusVersion $CorpusVersion
if (-not $EvidenceRoot) {
    $EvidenceRoot = Join-Path $repoRoot "corpus/derived/$($context.CorpusId)/$CorpusVersion/dependencies"
}
if (-not $RunId) { $RunId = New-MathOpsRunId }
$runDir = Join-Path $EvidenceRoot $RunId
if (-not $CacheDir) { $CacheDir = ([System.IO.Path]::GetFullPath($Workspace).TrimEnd("\", "/")) + "-mathlib-cache" }
$envVars = @{ MATHLIB_CACHE_DIR = $CacheDir }
$script_ = Join-Path $PSScriptRoot "MathOpsDependencies.lean"

Write-Host ""
Write-Host "Mathlib dependency extraction ($(if ($Execute) { 'EXECUTE' } else { 'plan only, nothing runs' }))"
Write-Host "  revision : $($context.Revision)"
Write-Host "  run      : $RunId"

$problems = New-Object System.Collections.Generic.List[string]
$check = Test-MathOpsWorkspace -Context $context -Workspace $Workspace -LibraryRoots $Roots
Write-Host ("  workspace: {0}: {1}/{2} pinned files match" -f $check.path, $check.pinned_files_matching, $check.pinned_files)
foreach ($p in $check.problems) { Write-Host "    - $p"; $problems.Add($p) }
foreach ($n in $check.notes) { Write-Host "    note: $n" }
$hasArtifacts = Test-Path -LiteralPath (Join-Path $Workspace ".lake/build/lib/lean")
if ($check.exists -and -not $hasArtifacts -and -not $FetchCache) {
    $problems.Add("no build artifacts in the workspace; run verification first, or add -FetchCache")
}
foreach ($t in @("elan", "lake")) { if (-not (Get-MathOpsTool $t)) { $problems.Add("$t not found on PATH") } }

$est = Get-MathOpsEstimates
$needs = @([pscustomobject]@{ Label = "references output"; Path = $runDir; GB = $est.Dependencies })
if (-not $hasArtifacts) { $needs += [pscustomobject]@{ Label = "Mathlib cache and artifacts"; Path = $Workspace; GB = $est.CachedArtifacts } }
$disk = Get-MathOpsDiskPlan -Requirements $needs -MarginPercent $DiskMarginPercent
foreach ($d in $disk) {
    Write-Host ("  disk {0} need ~{1} GB (ESTIMATE), free {2} GB: {3}" -f $d.drive, $d.needed_with_margin_gb, $d.free_gb, $(if ($d.ok) { "ok" } else { "NOT ENOUGH" }))
    if (-not $d.ok -and -not $AllowLowDisk) { $problems.Add("not enough free space on $($d.drive)") }
}

$provenance = if ($hasArtifacts) {
    if ($VerificationRunId) { "build output already in the workspace; stated to come from verification run $VerificationRunId (not checked)" }
    else { "build output already in the workspace; origin not established by this run" }
} else { "Mathlib cache, fetched in this run" }

$steps = New-Object System.Collections.Generic.List[object]
$steps.Add((New-MathOpsStep -Id "setup.lean" -Tier "setup" -Kind "setup" -Blocking -Title "record Lean version through Lake" `
    -Exe "lake" -Arguments @("env", "lean", "--version") -WorkingDirectory $Workspace -Environment $envVars))
if (-not $hasArtifacts) {
    $steps.Add((New-MathOpsStep -Id "cache-get" -Tier "dependencies" -Kind "download" -Blocking -Title "lake exe cache get" `
        -Exe "lake" -Arguments (@("exe", "cache", "get") + @($Roots)) -WorkingDirectory $Workspace -Environment $envVars `
        -MeasureDirectories @($CacheDir, (Join-Path $Workspace ".lake"))))
}
$ws = $Workspace; $rd = $runDir
$steps.Add((New-MathOpsStep -Id "artifacts" -Tier "dependencies" -Kind "record" -Title "list build artifacts with SHA-256" -Action ({
    $inv = Write-MathOpsArtifactInventory -Workspace $ws -OutFile (Join-Path $rd "artifacts-workspace.tsv")
    @{ inventory = $inv; status = $(if ($inv.olean_files -gt 0) { "succeeded" } else { "failed" }) }
}.GetNewClosure())))
$steps.Add((New-MathOpsStep -Id "extract" -Tier "dependencies" -Kind "extraction" `
    -Title "declaration references (MathOpsDependencies.lean)" -Exe "lake" `
    -Arguments (@("env", "lean", "--run", $script_, (Join-Path $runDir "references")) + @($Roots)) `
    -WorkingDirectory $Workspace -Environment $envVars -MeasureDirectories @((Join-Path $runDir "references")) `
    -InputFiles @($script_)))

Write-Host ""
Write-Host "Steps:"
foreach ($s in $steps) { Write-Host ("  {0,-12} {1}" -f $s.Kind, (Format-MathOpsCommand $s)) }

if (-not $Execute) {
    Write-Host ""
    if ($problems.Count) { Write-Host "Not ready to execute:" -ForegroundColor Yellow; foreach ($p in $problems) { Write-Host "  - $p" } }
    else { Write-Host "Ready to execute." }
    Write-Host "Nothing was run or written. Add -Execute (when authorized) to run these steps."
    exit 0
}
if ($problems.Count) {
    foreach ($p in $problems) { Write-Host "  - $p" }
    Write-Host "ERROR: Preflight failed; nothing was run." -ForegroundColor Red
    exit 2
}

New-Item -ItemType Directory -Path $runDir -Force | Out-Null
$fingerprint = [ordered]@{
    schema = $SCHEMA; corpus_version = $CorpusVersion; revision = $context.Revision
    pins_sha256 = $context.PinsSha256; roots = @($Roots)
    workspace = ConvertTo-MathOpsDisplayPath $Workspace
    script_sha256 = Get-MathOpsSha256 $script_
}
[void] (Confirm-MathOpsRunFingerprint -RunDir $runDir -Fingerprint $fingerprint -Amendable @("script_sha256"))

$records = New-Object System.Collections.Generic.List[object]
foreach ($s in $steps) {
    $r = Invoke-MathOpsStep -Step $s -RunDir $runDir -Force:$Force
    $records.Add($r)
    if ($r.status -eq "failed" -and $s.Blocking) { break }
}
$failed = @($records.ToArray() | Where-Object { $_.status -eq "failed" }).Count -gt 0
$complete = (-not $failed) -and ($records.Count -eq $steps.Count)
$manifest = [ordered]@{
    schema = $SCHEMA
    run_id = $RunId
    updated = Get-UtcStamp
    status = $(if ($complete) { "succeeded" } elseif ($failed) { "failed" } else { "incomplete" })
    corpus = [ordered]@{ id = $context.CorpusId; version = $CorpusVersion; revision = $context.Revision; pins_sha256 = $context.PinsSha256 }
    workspace = $check
    artifact_provenance = $provenance
    verification_run_id = $VerificationRunId
    note = "References are read from elaborated kernel terms. They include automation-generated constants and are not a judgment of mathematical reliance. This run verifies nothing."
    host = Get-MathOpsHost
    steps = $records.ToArray()
    files_sha256 = Get-MathOpsFileHashes -RunDir $runDir -Exclude @("dependencies-run.json")
}
Write-MathOpsJson -Path (Join-Path $runDir "dependencies-run.json") -Value $manifest
Write-Host "Status: $($manifest.status). Evidence: $(ConvertTo-MathOpsDisplayPath $runDir)"
if ($complete) { exit 0 } else { exit 1 }
